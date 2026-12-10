"""Deterministic Lean invocation with a hard wall-clock timeout.

One function matters here: :func:`compile_file`. It runs the Lean binary that
the provider project pins, against a LEAN_PATH that borrows the provider's
prebuilt Mathlib, on a file inside this repository. It never writes to the
provider project.

Three properties the rest of Step 7a depends on:

* **The timeout is real.** It is a wall-clock kill in Python, not a Lean
  option. ``maxHeartbeats`` bounds elaboration work, which is not the same
  thing as bounding time, and a file can also hang before elaboration starts.
* **The process tree dies.** On Windows the child is placed in a Job Object
  created with JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE, so terminating the job
  takes every descendant with it and leaves no orphaned ``lean.exe`` holding
  a gigabyte of Mathlib in memory.
* **Success is never inferred from the exit code.** Lean exits 0 on a file
  whose theorems are proved by ``sorry``: the warning is a warning. The
  diagnostics are parsed from ``--json`` and the verdict comes from them,
  with the axiom audit as the independent check.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from econlean_env import EnvironmentUnavailable, build_lean_path, probe_environment, _win_path

# Error classes, in the order the classifier prefers them. Each maps to a
# different repair strategy; see prompts/07a-formal-verification.md section 5.3.
ERROR_CLASSES = [
    "ENVIRONMENT_FAILURE",
    "TIMEOUT",
    "PROOF_GAP",            # sorry / admit present: not a failure to compile
    "SYNTAX_ERROR",
    "UNKNOWN_IDENTIFIER",
    "TYPE_MISMATCH",
    "UNSOLVED_GOALS",
    "TACTIC_FAILED",
    "MAX_HEARTBEATS",
    "MAX_RECURSION",
    "OTHER_ERROR",
]

_WINDOWS = os.name == "nt"

# Lean output and Lean source both contain mathematical Unicode. On a Windows
# console whose code page is GBK (or any non-UTF-8 locale) printing it raises
# UnicodeEncodeError, so the streams are reconfigured before anything is written.
def _force_utf8_streams():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


_force_utf8_streams()


# --------------------------------------------------------------------------
# Windows Job Object: kill the whole tree, reliably.
# --------------------------------------------------------------------------

class _JobObject:
    """A Windows Job Object that kills every assigned process when closed."""

    def __init__(self):
        self.handle = None
        if not _WINDOWS:
            return
        import ctypes
        from ctypes import wintypes

        self._ctypes = ctypes
        self._k32 = ctypes.WinDLL("kernel32", use_last_error=True)

        self._k32.CreateJobObjectW.restype = wintypes.HANDLE
        self._k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        self._k32.AssignProcessToJobObject.restype = wintypes.BOOL
        self._k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        self._k32.TerminateJobObject.restype = wintypes.BOOL
        self._k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
        self._k32.OpenProcess.restype = wintypes.HANDLE
        self._k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        self._k32.CloseHandle.argtypes = [wintypes.HANDLE]

        class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_longlong),
                ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
            ]

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("ReadOperationCount", ctypes.c_ulonglong),
                ("WriteOperationCount", ctypes.c_ulonglong),
                ("OtherOperationCount", ctypes.c_ulonglong),
                ("ReadTransferCount", ctypes.c_ulonglong),
                ("WriteTransferCount", ctypes.c_ulonglong),
                ("OtherTransferCount", ctypes.c_ulonglong),
            ]

        class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        self.handle = self._k32.CreateJobObjectW(None, None)
        if not self.handle:
            return
        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = 0x00002000  # KILL_ON_JOB_CLOSE
        self._k32.SetInformationJobObject(
            self.handle,
            9,  # JobObjectExtendedLimitInformation
            ctypes.byref(info),
            ctypes.sizeof(info),
        )

    def assign(self, pid: int) -> bool:
        if not _WINDOWS or not self.handle:
            return False
        PROCESS_SET_QUOTA, PROCESS_TERMINATE = 0x0100, 0x0001
        hproc = self._k32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_TERMINATE, False, pid)
        if not hproc:
            return False
        try:
            return bool(self._k32.AssignProcessToJobObject(self.handle, hproc))
        finally:
            self._k32.CloseHandle(hproc)

    def terminate(self) -> None:
        if _WINDOWS and self.handle:
            self._k32.TerminateJobObject(self.handle, 1)

    def close(self) -> None:
        if _WINDOWS and self.handle:
            self._k32.CloseHandle(self.handle)
            self.handle = None


def _kill_tree(proc: subprocess.Popen, job: Optional[_JobObject]) -> None:
    """Terminate the child and every descendant it may have spawned."""
    if job is not None:
        job.terminate()
    try:
        proc.kill()
    except OSError:
        pass
    if _WINDOWS:
        # Belt and braces: taskkill /T walks the tree Windows records even if
        # the Job Object assignment lost a race with a fast-forking child.
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=20,
            )
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        pass


# --------------------------------------------------------------------------
# Diagnostics
# --------------------------------------------------------------------------

def parse_diagnostics(raw: str) -> List[Dict[str, object]]:
    """Parse ``lean --json`` output; keep non-JSON lines as plain text."""
    out: List[Dict[str, object]] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
                continue
            except ValueError:
                pass
        out.append({"severity": "error", "data": line, "kind": "unparsed", "pos": None})
    return out


def classify(diagnostics: List[Dict[str, object]], timed_out: bool) -> Tuple[str, List[str]]:
    """Reduce diagnostics to one error class plus the messages that justify it.

    The class drives the repair strategy, so a wrong class wastes attempts.
    Order matters: a file that both has a syntax error and leaves goals unsolved
    is a syntax problem first.
    """
    if timed_out:
        return "TIMEOUT", ["lean exceeded its wall-clock budget"]

    errors = [d for d in diagnostics if str(d.get("severity")) == "error"]
    warnings = [d for d in diagnostics if str(d.get("severity")) == "warning"]

    def texts(items):
        return [str(i.get("data", ""))[:2000] for i in items]

    sorry_warnings = [w for w in warnings if str(w.get("kind")) == "hasSorry"]
    if not errors and sorry_warnings:
        # Compiles, exit code 0, and proves nothing. This is the hidden-gap case.
        return "PROOF_GAP", texts(sorry_warnings)

    if not errors:
        return "", []

    kinds = [str(e.get("kind", "")) for e in errors]
    blob = " ".join(texts(errors)).lower()

    if any("unexpected token" in t.lower() or "expected" == t.lower()[:8] for t in texts(errors)):
        return "SYNTAX_ERROR", texts(errors)
    if any(k.startswith("lean.unknownIdentifier") for k in kinds) or "unknown constant" in blob:
        return "UNKNOWN_IDENTIFIER", texts(errors)
    if "maximum recursion depth" in blob:
        return "MAX_RECURSION", texts(errors)
    if "maximum number of heartbeats" in blob or "deterministic timeout" in blob:
        return "MAX_HEARTBEATS", texts(errors)
    if any(k.startswith("lean.synthInstanceFailed") for k in kinds) or "type mismatch" in blob:
        return "TYPE_MISMATCH", texts(errors)
    if any(k == "Tactic.unsolvedGoals" for k in kinds) or "unsolved goals" in blob:
        return "UNSOLVED_GOALS", texts(errors)
    if "linarith failed" in blob or "simp made no progress" in blob or "tactic" in blob:
        return "TACTIC_FAILED", texts(errors)
    return "OTHER_ERROR", texts(errors)


def extract_goals(diagnostics: List[Dict[str, object]]) -> List[str]:
    """Pull the unsolved goal states out of the diagnostics, for the search log."""
    goals = []
    for d in diagnostics:
        if str(d.get("kind")) == "Tactic.unsolvedGoals":
            goals.append(str(d.get("data", "")))
        elif "unsolved goals" in str(d.get("data", "")).lower():
            goals.append(str(d.get("data", "")))
    return goals


def extract_axiom_lines(diagnostics: List[Dict[str, object]]) -> List[str]:
    """Collect the output of ``#print axioms`` commands."""
    lines = []
    for d in diagnostics:
        text = str(d.get("data", ""))
        if "depends on axioms:" in text or "does not depend on any axioms" in text:
            lines.append(text.strip())
    return lines


# --------------------------------------------------------------------------
# The one entry point
# --------------------------------------------------------------------------

def compile_file(
    lean_file: Path,
    source_root: Path,
    build_dir: Optional[Path],
    timeout_seconds: float,
    olean_out: Optional[Path] = None,
    env_info: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """Elaborate one Lean file. Returns a structured result; never raises on
    a Lean failure, only on an environment failure.

    ``source_root`` is the directory that holds the module hierarchy (so that
    ``import EconLean.Foo`` resolves); ``build_dir`` is where this workspace's
    own oleans live and is prepended to LEAN_PATH.
    """
    if env_info is None:
        env_info = probe_environment()

    lean_file = Path(lean_file).resolve()
    source_root = Path(source_root).resolve()
    if not lean_file.is_file():
        return {
            "ok": False,
            "error_class": "ENVIRONMENT_FAILURE",
            "messages": ["no such file: {}".format(lean_file)],
            "timed_out": False,
            "exit_code": None,
            "lean_seconds": 0.0,
            "diagnostics": [],
            "goals": [],
            "axiom_lines": [],
            "stdout_raw": "",
        }

    extra = []
    if build_dir is not None:
        Path(build_dir).mkdir(parents=True, exist_ok=True)
        extra.append(Path(build_dir))
    extra.append(source_root)

    env = dict(os.environ)
    env["LEAN_PATH"] = build_lean_path(env_info, extra)
    # Keep Lean's own output deterministic and machine-readable.
    env.pop("LEAN_NUM_THREADS", None)

    cmd = [str(env_info["lean_binary"]), "--json"]
    # Force the strict options regardless of what the file declares. autoImplicit
    # is the dangerous one: with it on, a typo in a type name becomes a silently
    # universally-quantified variable and the theorem proved is not the theorem
    # intended. It defaults to on for a file compiled outside a Lake library.
    cmd += ["-D", "autoImplicit=false", "-D", "relaxedAutoImplicit=false"]
    if olean_out is not None:
        Path(olean_out).parent.mkdir(parents=True, exist_ok=True)
        cmd += ["-o", _win_path(olean_out)]
    cmd.append(_win_path(lean_file))

    job = _JobObject()
    creationflags = 0
    if _WINDOWS:
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)

    started = time.time()
    timed_out = False
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(source_root),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            # Lean writes UTF-8 whatever the host locale is. Decoding with the
            # locale codec raises UnicodeDecodeError on any non-ASCII character
            # in a goal state, which on a GBK-locale Windows is most of them.
            encoding="utf-8",
            errors="replace",
            creationflags=creationflags,
        )
    except OSError as exc:
        job.close()
        return {
            "ok": False,
            "error_class": "ENVIRONMENT_FAILURE",
            "messages": ["could not start lean: {}".format(exc)],
            "timed_out": False,
            "exit_code": None,
            "lean_seconds": 0.0,
            "diagnostics": [],
            "goals": [],
            "axiom_lines": [],
            "stdout_raw": "",
        }

    job.assign(proc.pid)
    try:
        raw = proc.communicate(timeout=timeout_seconds)[0] or ""
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_tree(proc, job)
        raw = ""
        exit_code = None
    finally:
        job.close()

    lean_seconds = time.time() - started
    diagnostics = parse_diagnostics(raw)
    error_class, messages = classify(diagnostics, timed_out)

    has_error = any(str(d.get("severity")) == "error" for d in diagnostics)
    has_sorry = any(str(d.get("kind")) == "hasSorry" for d in diagnostics)
    # "ok" means: elaborated, no errors, no sorry, and the process really exited 0.
    ok = (not timed_out) and (exit_code == 0) and (not has_error) and (not has_sorry)

    return {
        "ok": ok,
        "error_class": error_class,
        "messages": messages,
        "timed_out": timed_out,
        "exit_code": exit_code,
        "lean_seconds": round(lean_seconds, 3),
        "has_error": has_error,
        "has_sorry": has_sorry,
        "diagnostics": diagnostics,
        "goals": extract_goals(diagnostics),
        "axiom_lines": extract_axiom_lines(diagnostics),
        "stdout_raw": raw[:20000],
        "command": " ".join(cmd),
    }


def main(argv: List[str]) -> int:
    """Debug entry point. The pipeline calls lean_verify.py, not this."""
    if len(argv) < 2:
        print("usage: econlean_runner.py <source_root> <lean_file> [timeout]")
        return 2
    try:
        env = probe_environment()
    except EnvironmentUnavailable as exc:
        print(json.dumps(exc.to_dict(), indent=2))
        return 3
    timeout = float(argv[2]) if len(argv) > 2 else 120.0
    result = compile_file(
        Path(argv[1]), Path(argv[0]), Path(argv[0]) / "build", timeout, env_info=env
    )
    result.pop("diagnostics", None)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Lean environment discovery for Step 7a.

Separates environment initialization from proof search. This module answers one
question -- "can this machine run Lean against a built Mathlib, and how" -- and
answers it once, deterministically, writing the result to a cache. Proof search
never re-probes the environment; an environment failure is reported as
ENVIRONMENT_UNAVAILABLE and the proof loop does not start.

Discovery order (first hit wins), so that no personal path is required:

  1. ``PAI_ECON_LEAN_PROJECT`` environment variable.
  2. ``lean_verification/lean_env.json`` in the repository (git-ignored).
  3. Candidate scan of common locations for a Lake project with a built Mathlib.

A "provider project" is any existing Lake project that already has Mathlib
downloaded and compiled. We read its ``LEAN_PATH`` and its toolchain, and we
never write to it.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Directory layout: this file lives in <repo>/lean_verification/runner/
RUNNER_DIR = Path(__file__).resolve().parent
LEAN_VERIFICATION_DIR = RUNNER_DIR.parent
REPO_ROOT = LEAN_VERIFICATION_DIR.parent

CONFIG_FILENAME = "lean_env.json"
CACHE_FILENAME = "lean_env_cache.json"

PROBE_TIMEOUT_SECONDS = 180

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


class EnvironmentUnavailable(Exception):
    """Raised when no usable Lean + Mathlib environment can be found."""

    def __init__(self, reason: str, detail: str = "", remedy: str = ""):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail
        self.remedy = remedy

    def to_dict(self) -> Dict[str, object]:
        return {
            "status": "ENVIRONMENT_UNAVAILABLE",
            "reason": self.reason,
            "detail": self.detail,
            "remedy": self.remedy,
        }


def _win_path(p) -> str:
    """Render a path the way the Lean executable expects it.

    Lean on Windows does not understand the MSYS/Git-Bash ``/c/Users/...``
    form. Everything handed to Lean -- LEAN_PATH entries, file arguments --
    goes through here.
    """
    return str(Path(p).resolve()).replace("\\", "/")


def _candidate_provider_projects() -> List[Path]:
    """Locations that plausibly hold a Lake project with a built Mathlib."""
    home = Path.home()
    names = [
        "econ_proofs",
        "lean_proofs",
        "mathlib_project",
        "lean",
        "LeanProject",
        "econlean",
    ]
    roots = [home, home / "Documents", home / "projects", home / "src", Path.cwd()]
    candidates: List[Path] = []
    for root in roots:
        for name in names:
            candidates.append(root / name)
    # A provider bundled inside the repository itself takes precedence.
    candidates.insert(0, REPO_ROOT / "lean_verification" / "provider")
    seen = set()
    unique: List[Path] = []
    for c in candidates:
        key = str(c).lower()
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


def _looks_like_built_provider(path: Path) -> bool:
    """True when `path` is a Lake project whose Mathlib is already compiled."""
    if not (path / "lean-toolchain").is_file():
        return False
    mathlib_lib = path / ".lake" / "packages" / "mathlib" / ".lake" / "build" / "lib" / "lean"
    if not mathlib_lib.is_dir():
        return False
    # A single sentinel olean is enough; counting 8000+ files is slow.
    return (mathlib_lib / "Mathlib" / "Tactic" / "Linarith.olean").is_file() or any(
        mathlib_lib.glob("Mathlib/*.olean")
    )


def _read_config() -> Optional[Dict[str, object]]:
    cfg_path = LEAN_VERIFICATION_DIR / CONFIG_FILENAME
    if not cfg_path.is_file():
        return None
    try:
        with cfg_path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise EnvironmentUnavailable(
            "lean_env.json is present but could not be parsed",
            detail=str(exc),
            remedy="Fix the JSON, or delete the file to fall back to auto-discovery.",
        )


def discover_provider_project() -> Path:
    """Locate the Lake project whose Mathlib build we borrow."""
    env_value = os.environ.get("PAI_ECON_LEAN_PROJECT")
    if env_value:
        candidate = Path(env_value).expanduser()
        if not _looks_like_built_provider(candidate):
            raise EnvironmentUnavailable(
                "PAI_ECON_LEAN_PROJECT does not point at a Lake project with a built Mathlib",
                detail="Checked: {}".format(candidate),
                remedy=(
                    "Point it at a directory containing lean-toolchain and "
                    ".lake/packages/mathlib/.lake/build/lib/lean, or unset it to "
                    "use lean_verification/lean_env.json."
                ),
            )
        return candidate.resolve()

    cfg = _read_config()
    if cfg:
        raw = cfg.get("provider_project")
        if raw:
            candidate = Path(str(raw)).expanduser()
            if not _looks_like_built_provider(candidate):
                raise EnvironmentUnavailable(
                    "lean_env.json -> provider_project has no built Mathlib",
                    detail="Checked: {}".format(candidate),
                    remedy="Correct the path, or run `lake exe cache get` in that project.",
                )
            return candidate.resolve()

    for candidate in _candidate_provider_projects():
        if _looks_like_built_provider(candidate):
            return candidate.resolve()

    raise EnvironmentUnavailable(
        "no Lake project with a built Mathlib was found",
        detail="Searched PAI_ECON_LEAN_PROJECT, lean_verification/lean_env.json, and common locations.",
        remedy=(
            "Create lean_verification/lean_env.json from lean_env.example.json and set "
            "provider_project to a Lake project where `lake exe cache get` has completed."
        ),
    )


def _run(cmd: List[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        encoding="utf-8",
        errors="replace",
    )


def _toolchain_lean_binary(provider: Path, toolchain: str) -> Optional[Path]:
    """Resolve the lean executable for `toolchain` without consulting PATH.

    The repository's default toolchain is frequently a different Lean release
    from the one the provider's Mathlib was compiled with. Calling a bare
    ``lean`` would load oleans built by another compiler and fail with an
    unhelpful version error, so we always resolve the exact binary.
    """
    elan_home = os.environ.get("ELAN_HOME")
    roots = []
    if elan_home:
        roots.append(Path(elan_home) / "toolchains")
    roots.append(Path.home() / ".elan" / "toolchains")

    mangled = toolchain.replace(":", "---").replace("/", "--")
    exe = "lean.exe" if os.name == "nt" else "lean"
    for root in roots:
        direct = root / mangled / "bin" / exe
        if direct.is_file():
            return direct
        if root.is_dir():
            for child in sorted(root.iterdir()):
                if child.is_dir() and (child / "bin" / exe).is_file():
                    # Fall back to a prefix match on the mangled name.
                    if child.name.startswith(mangled.split("---")[0]):
                        return child / "bin" / exe
    return None


def probe_environment(force: bool = False) -> Dict[str, object]:
    """Resolve and validate the Lean environment; cache the result.

    Returns a dict with ``lean_path``, ``lean_binary``, ``toolchain``,
    ``mathlib_rev`` and ``provider_project``. Raises EnvironmentUnavailable
    with a remedy on any failure.
    """
    cache_path = LEAN_VERIFICATION_DIR / CACHE_FILENAME
    if not force and cache_path.is_file():
        try:
            with cache_path.open("r", encoding="utf-8") as fh:
                cached = json.load(fh)
            lean_bin = Path(cached["lean_binary"])
            # A cache entry is only valid while it still describes the provider
            # the caller is asking for. If PAI_ECON_LEAN_PROJECT now names a
            # different project, honour the variable and re-probe rather than
            # silently verifying against the previous machine's Mathlib.
            override = os.environ.get("PAI_ECON_LEAN_PROJECT")
            stale = False
            if override:
                try:
                    stale = _win_path(Path(override).expanduser()) != cached.get(
                        "provider_project"
                    )
                except OSError:
                    stale = True
            if lean_bin.is_file() and not stale:
                return cached
        except (OSError, ValueError, KeyError):
            pass  # Fall through to a fresh probe.

    provider = discover_provider_project()

    toolchain_file = provider / "lean-toolchain"
    try:
        toolchain = toolchain_file.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise EnvironmentUnavailable(
            "could not read the provider project's lean-toolchain",
            detail=str(exc),
            remedy="Check read permissions on {}".format(toolchain_file),
        )

    lake_exe = "lake.exe" if os.name == "nt" else "lake"
    try:
        proc = _run([lake_exe, "env", "printenv", "LEAN_PATH"], provider, PROBE_TIMEOUT_SECONDS)
    except FileNotFoundError:
        raise EnvironmentUnavailable(
            "the `lake` executable is not on PATH",
            detail="Lean is installed through elan, which places lake on PATH.",
            remedy="Install elan (https://github.com/leanprover/elan) and reopen the shell.",
        )
    except subprocess.TimeoutExpired:
        raise EnvironmentUnavailable(
            "`lake env printenv LEAN_PATH` timed out in the provider project",
            detail="Timeout was {}s.".format(PROBE_TIMEOUT_SECONDS),
            remedy="Run it by hand in {} to see what it is waiting on.".format(provider),
        )

    if proc.returncode != 0 or not proc.stdout.strip():
        raise EnvironmentUnavailable(
            "could not read LEAN_PATH from the provider project",
            detail=(proc.stderr or proc.stdout or "").strip()[:800],
            remedy="Run `lake env printenv LEAN_PATH` in {} and fix what it reports.".format(provider),
        )

    lean_path_raw = proc.stdout.strip()
    separator = ";" if os.name == "nt" else ":"
    entries = [e for e in lean_path_raw.split(separator) if e.strip()]
    if not any("mathlib" in e.lower() for e in entries):
        raise EnvironmentUnavailable(
            "the provider project's LEAN_PATH contains no Mathlib entry",
            detail="LEAN_PATH was: {}".format(lean_path_raw[:500]),
            remedy="Add Mathlib to that project's lakefile and run `lake exe cache get`.",
        )

    lean_binary = _toolchain_lean_binary(provider, toolchain)
    if lean_binary is None:
        raise EnvironmentUnavailable(
            "no lean executable found for toolchain {}".format(toolchain),
            detail="Looked under ELAN_HOME/toolchains and ~/.elan/toolchains.",
            remedy="Run `elan toolchain install {}`.".format(toolchain),
        )

    mathlib_rev = None
    manifest = provider / "lake-manifest.json"
    if manifest.is_file():
        try:
            with manifest.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            for pkg in data.get("packages", []):
                if pkg.get("name") == "mathlib":
                    mathlib_rev = pkg.get("rev")
                    break
        except (OSError, ValueError):
            mathlib_rev = None

    result = {
        "status": "AVAILABLE",
        "provider_project": _win_path(provider),
        "toolchain": toolchain,
        "lean_binary": _win_path(lean_binary),
        "lean_path": lean_path_raw,
        "lean_path_separator": separator,
        "mathlib_rev": mathlib_rev,
    }

    # Confirm the resolved binary actually runs and reports the expected version.
    try:
        ver = _run([str(lean_binary), "--version"], provider, 60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise EnvironmentUnavailable(
            "the resolved lean executable could not be run",
            detail="{}: {}".format(type(exc).__name__, exc),
            remedy="Check that {} is executable.".format(lean_binary),
        )
    if ver.returncode != 0:
        raise EnvironmentUnavailable(
            "`lean --version` failed",
            detail=(ver.stderr or ver.stdout or "").strip()[:500],
            remedy="Reinstall the toolchain with `elan toolchain install {}`.".format(toolchain),
        )
    result["lean_version"] = ver.stdout.strip().splitlines()[0] if ver.stdout else "unknown"

    match = re.search(r"version (\d+\.\d+\.\d+[^,\s]*)", result["lean_version"])
    reported = match.group(1) if match else None
    expected = toolchain.split(":")[-1].lstrip("v")
    if reported and expected and not reported.startswith(expected.split("-")[0]):
        result["toolchain_warning"] = (
            "lean --version reports {} while the provider pins {}".format(reported, toolchain)
        )

    try:
        with cache_path.open("w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
            fh.write("\n")
    except OSError:
        pass  # A cache that cannot be written is not a failure.

    return result


def build_lean_path(env: Dict[str, object], extra_dirs: List[Path]) -> str:
    """Prepend workspace build directories to the provider's LEAN_PATH."""
    separator = str(env.get("lean_path_separator", ";" if os.name == "nt" else ":"))
    parts = [_win_path(d) for d in extra_dirs]
    parts.append(str(env["lean_path"]))
    return separator.join(parts)


def main(argv: List[str]) -> int:
    force = "--force" in argv
    try:
        env = probe_environment(force=force)
    except EnvironmentUnavailable as exc:
        print(json.dumps(exc.to_dict(), indent=2))
        return 3
    print(json.dumps(env, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

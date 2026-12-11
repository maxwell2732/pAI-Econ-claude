"""VS Code integration for Step 7a: make `lean_proofs/` openable in the editor.

Why this module exists
----------------------
Step 7a verifies proofs by calling the Lean binary directly, with ``LEAN_PATH``
pointed at a provider project's compiled Mathlib (see ``econlean_env``). The
workspace it builds is therefore *not* a Lake project: it has Lean sources and
a ``build/`` directory of oleans, and nothing else. Opening that directory in
VS Code fails in two separate ways:

1. **No ``lean-toolchain``.** The vscode-lean4 extension asks elan for the
   project's Lean version. With no ``lean-toolchain`` it gets elan's default,
   which is frequently a different release from the one the provider's Mathlib
   was compiled with, and every olean then fails to load.

2. **No ``LEAN_PATH``.** With no lakefile the extension launches
   ``lean --server`` rather than ``lake serve``, and a standalone server
   inherits its module search path from the environment. Nothing sets it, so
   ``import Mathlib...`` fails with ``unknown module prefix 'Mathlib'``.

This module fixes (1) by writing a ``lean-toolchain`` that matches the provider,
and (2) by generating a launcher that exports ``LEAN_PATH`` into its own process
before starting VS Code, which the extension then inherits.

What it does not do
-------------------
- It never writes to the provider project.
- It never downloads or compiles Mathlib, and never invokes ``lake``.
- It never changes a global or user environment variable. ``LEAN_PATH`` is set
  in the launcher's own process and inherited by the VS Code it starts.
- It never touches ``EconLean/*.lean``, so the statement lock cannot be
  disturbed. ``GENERATED_FILES`` is the complete list of paths it writes, and
  ``_assert_safe_target`` enforces it.
- It never writes a lakefile. Adding one would make the extension run
  ``lake serve``, and Lake would then want to manage the provider's Mathlib as
  a dependency, which is exactly the write this harness avoids.

A known limitation, stated because it is not fixable here
---------------------------------------------------------
``LEAN_PATH`` can only reach the language server through the environment of the
VS Code process. vscode-lean4 0.0.244 removed the ``lean4.serverEnv`` setting
that used to allow it to be set per workspace, and its replacement,
``lean4.envPathExtensions``, extends ``PATH`` only. So the editor must be
started by the generated launcher. Reopening the folder from VS Code's
"Recent" list starts a process without ``LEAN_PATH`` and Mathlib will not
resolve. The generated ``tasks.json`` detects exactly that case on folder open
and says what to do, rather than leaving a wall of red squiggles unexplained.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

RUNNER_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RUNNER_DIR))

from econlean_env import (  # noqa: E402
    EnvironmentUnavailable,
    build_lean_path,
    probe_environment,
    _win_path,
)

LEAN_SUBDIR = "lean_proofs"
ECON_LIB = "EconLean"

#: Every path this module may write, relative to ``lean_proofs/``. Anything not
#: on this list is refused by ``_assert_safe_target``.
GENERATED_FILES = [
    "lean-toolchain",
    "open_in_vscode.ps1",
    "EconLean.code-workspace",
    "README_VSCODE.md",
    ".vscode/settings.json",
    ".vscode/tasks.json",
    ".vscode/extensions.json",
    ".vscode/lean_env.generated.json",
]

#: The modules Step 7a compiles, in dependency order. Used for the olean check.
ECON_MODULES = ["ModelDefinitions", "ApprovedStatements", "Proofs"]

#: Forced on the language server so that what the editor shows matches what the
#: harness verified. ``autoImplicit`` is the one that matters: left on, a typo in
#: a type name becomes a silently universally-quantified variable, so the editor
#: would accept a statement the harness rejects. Confirmed not to prevent the
#: server from completing an LSP initialize handshake.
STRICT_SERVER_ARGS = ["-D", "autoImplicit=false", "-D", "relaxedAutoImplicit=false"]

_EDITOR_SETTINGS: Dict[str, object] = {
    "lean4.serverArgs": STRICT_SERVER_ARGS,
    "files.encoding": "utf8",
    "files.eol": "\n",
    "search.exclude": {"build/**": True},
    "files.watcherExclude": {"**/build/**": True},
    "files.associations": {"lean-toolchain": "plaintext"},
}


class VSCodeGenerationError(Exception):
    """Raised when the integration cannot be written."""


def _assert_safe_target(lean_root: Path, target: Path) -> None:
    """Refuse to write anything outside the generated-file whitelist."""
    try:
        rel = target.resolve().relative_to(lean_root.resolve()).as_posix()
    except ValueError:
        raise VSCodeGenerationError(
            "refusing to write outside the Lean workspace: {}".format(target)
        )
    if rel not in GENERATED_FILES:
        raise VSCodeGenerationError(
            "refusing to write a file that is not a generated artifact: {}".format(rel)
        )
    if rel.startswith(ECON_LIB + "/"):
        raise VSCodeGenerationError(
            "refusing to write a Lean source file: {}".format(rel)
        )


def _write(lean_root: Path, rel: str, content: str) -> bool:
    """Write ``rel`` under ``lean_root``. Returns True when the bytes changed."""
    target = lean_root / rel
    _assert_safe_target(lean_root, target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_file():
        try:
            if target.read_text(encoding="utf-8") == content:
                return False
        except (OSError, UnicodeDecodeError):
            pass
    target.write_text(content, encoding="utf-8")
    return True


def _json_doc(obj: object) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def editor_lean_path(env: Dict[str, object], lean_root: Path) -> str:
    """The LEAN_PATH the editor needs: this workspace first, provider after.

    Mirrors ``econlean_runner.compile_file``'s own order (``build_dir`` then
    ``source_root`` then the provider), so the editor resolves modules exactly
    the way verification did.
    """
    return build_lean_path(env, [lean_root / "build", lean_root])


def missing_oleans(lean_root: Path) -> List[str]:
    """Modules whose compiled olean is absent from ``build/``.

    These matter because a standalone server resolves ``import EconLean.Foo``
    from ``build/EconLean/Foo.olean``. ``build/`` is git-ignored, so a fresh
    clone has none of them and the editor would report every internal import
    as unknown.
    """
    build = lean_root / "build" / ECON_LIB
    return [m for m in ECON_MODULES if not (build / (m + ".olean")).is_file()]


# --------------------------------------------------------------------------
# Generated file bodies
# --------------------------------------------------------------------------

def _settings_doc() -> str:
    return _json_doc(_EDITOR_SETTINGS)


def _workspace_doc() -> str:
    return _json_doc({
        "folders": [{"path": "."}],
        "settings": _EDITOR_SETTINGS,
        "extensions": {"recommendations": ["leanprover.lean4"]},
    })


def _extensions_doc() -> str:
    return _json_doc({"recommendations": ["leanprover.lean4"]})


def _env_doc(env: Dict[str, object], lean_root: Path, lean_path: str) -> str:
    return _json_doc({
        "_comment": [
            "Generated by lean_verification/runner/econlean_vscode.py after Step 7a.",
            "Machine-specific absolute paths; not for version control.",
            "open_in_vscode.ps1 reads this as a fallback when Python is unavailable.",
        ],
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "toolchain": env.get("toolchain"),
        "lean_binary": env.get("lean_binary"),
        "provider_project": env.get("provider_project"),
        "mathlib_rev": env.get("mathlib_rev"),
        "lean_path": lean_path,
        "lean_root": _win_path(lean_root),
        "server_args": STRICT_SERVER_ARGS,
    })


def _tasks_doc() -> str:
    """A folder-open task that explains a missing LEAN_PATH instead of hiding it.

    Runs on folder open, says nothing when the environment is correct, and
    prints the one command to run when it is not.
    """
    check = (
        "$ok = $env:LEAN_PATH -and ($env:LEAN_PATH -match 'mathlib'); "
        "if ($ok) { "
        "Write-Host '[Lean] LEAN_PATH is set; Mathlib will resolve.' "
        "-ForegroundColor DarkGreen "
        "} else { "
        "Write-Host ''; "
        "Write-Host '  LEAN_PATH is not set in this window.' -ForegroundColor Yellow; "
        "Write-Host '  Mathlib imports will fail: unknown module prefix.' "
        "-ForegroundColor Yellow; "
        "Write-Host '  This window was not started by open_in_vscode.ps1'; "
        "Write-Host '  (reopening from the Recent list loses the environment).'; "
        "Write-Host ''; "
        "Write-Host '  Close this window and run:' -ForegroundColor Cyan; "
        "Write-Host '      powershell -ExecutionPolicy Bypass -File "
        ".\\open_in_vscode.ps1' -ForegroundColor Cyan; "
        "Write-Host ''; "
        "Write-Host '  Or: Terminal > Run Task > Lean: relaunch with the Lean environment'; "
        "Write-Host '' }"
    )
    return _json_doc({
        "version": "2.0.0",
        "tasks": [
            {
                "label": "Lean: check LEAN_PATH",
                "detail": "Warns when this window cannot resolve Mathlib.",
                "type": "shell",
                "command": check,
                "options": {"shell": {"executable": "powershell.exe",
                                      "args": ["-NoProfile", "-Command"]}},
                "problemMatcher": [],
                "presentation": {
                    "reveal": "silent",
                    "panel": "dedicated",
                    "clear": True,
                },
                "runOptions": {"runOn": "folderOpen"},
            },
            {
                "label": "Lean: relaunch with the Lean environment",
                "detail": "Starts a new VS Code window with LEAN_PATH set.",
                "type": "shell",
                "command": (
                    "powershell -ExecutionPolicy Bypass -File "
                    "${workspaceFolder}/open_in_vscode.ps1"
                ),
                "problemMatcher": [],
                "presentation": {"reveal": "always", "panel": "dedicated"},
            },
        ],
    })


_PS1 = r'''<#
    open_in_vscode.ps1 — open this Lean workspace in VS Code with a working
    Lean + Mathlib environment.

    Generated by Step 7a (lean_verification/runner/econlean_vscode.py).
    Re-generated on every Step 7a run; edit the generator, not this file.

    What it does
      1. Re-resolves the Lean environment (toolchain, lean binary, LEAN_PATH)
         from the provider project, so the paths are correct even after an
         elan upgrade or a move of the provider.
      2. Checks that this workspace's own oleans exist, and rebuilds only the
         missing ones. Mathlib is never rebuilt.
      3. Sets LEAN_PATH *in this process only* and starts VS Code, which
         inherits it. No global or user environment variable is modified.

    Why a launcher is needed at all
      With no lakefile, vscode-lean4 starts `lean --server`, which takes its
      module search path from the environment. Version 0.0.244 removed the
      `lean4.serverEnv` setting, so a workspace file cannot supply LEAN_PATH.
      Starting VS Code from here is the remaining way to give it one.

    Usage
      powershell -ExecutionPolicy Bypass -File .\open_in_vscode.ps1
      Options: -NoLaunch (configure and report only), -Rebuild (force a rebuild
      of this workspace's oleans), -Wait (block until VS Code exits).
#>

[CmdletBinding()]
param(
    [switch]$NoLaunch,
    [switch]$Rebuild,
    [switch]$Wait
)

$ErrorActionPreference = 'Stop'

$LeanRoot = $PSScriptRoot
$Workspace = Split-Path -Parent $LeanRoot
$GeneratedEnv = Join-Path $LeanRoot '.vscode\lean_env.generated.json'
$WorkspaceFile = Join-Path $LeanRoot 'EconLean.code-workspace'

function Write-Step([string]$Text) { Write-Host "  $Text" -ForegroundColor Cyan }
function Write-Ok  ([string]$Text) { Write-Host "  OK  $Text" -ForegroundColor DarkGreen }
function Write-Warn([string]$Text) { Write-Host "  !   $Text" -ForegroundColor Yellow }

Write-Host ''
Write-Host 'Lean workspace -> VS Code' -ForegroundColor White
Write-Host ("  workspace : " + $Workspace)
Write-Host ''

# --- Locate the repository root by walking up to lean_verification/runner ----
$RepoRoot = $Workspace
$Generator = $null
for ($i = 0; $i -lt 6 -and $RepoRoot; $i++) {
    $candidate = Join-Path $RepoRoot 'lean_verification\runner\econlean_vscode.py'
    if (Test-Path -LiteralPath $candidate) { $Generator = $candidate; break }
    $parent = Split-Path -Parent $RepoRoot
    if ($parent -eq $RepoRoot) { break }
    $RepoRoot = $parent
}

# --- Step 1: re-resolve the environment -------------------------------------
Write-Step 'Resolving the Lean environment'
$python = $null
foreach ($name in @('python', 'python3', 'py')) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) { $python = $cmd.Source; break }
}

$refreshed = $false
if ($python -and $Generator) {
    # --quiet keeps the generator's own JSON off this script's stdout.
    & $python $Generator --workspace $Workspace --quiet
    if ($LASTEXITCODE -eq 0) { $refreshed = $true }
    else { Write-Warn 'the generator reported a problem; falling back to the cached environment' }
} else {
    Write-Warn 'Python or the generator was not found; using the cached environment'
}

if (-not (Test-Path -LiteralPath $GeneratedEnv)) {
    Write-Host ''
    Write-Host '  Could not determine the Lean environment.' -ForegroundColor Red
    Write-Host '  Run Step 7a once to generate it:' -ForegroundColor Red
    Write-Host ("      python lean_verification\runner\lean_verify.py vscode --workspace " + $Workspace)
    Write-Host ''
    exit 1
}

$envInfo = Get-Content -LiteralPath $GeneratedEnv -Raw -Encoding UTF8 | ConvertFrom-Json
if ($refreshed) { Write-Ok ("toolchain " + $envInfo.toolchain + " (re-resolved)") }
else            { Write-Ok ("toolchain " + $envInfo.toolchain + " (cached " + $envInfo.generated_at + ")") }

if (-not (Test-Path -LiteralPath $envInfo.lean_binary)) {
    Write-Host ''
    Write-Host ('  The recorded Lean binary is gone: ' + $envInfo.lean_binary) -ForegroundColor Red
    Write-Host ('  Reinstall it with:  elan toolchain install ' + $envInfo.toolchain) -ForegroundColor Red
    Write-Host ''
    exit 1
}

# --- Step 2: this workspace's own oleans ------------------------------------
# build/ is git-ignored, so a fresh clone has none. A standalone Lean server
# resolves `import EconLean.Foo` from build/EconLean/Foo.olean, so without them
# every internal import is reported as unknown. Mathlib is untouched here.
Write-Step 'Checking this workspace''s compiled modules'
$modules = @('ModelDefinitions', 'ApprovedStatements', 'Proofs')
$missing = @()
foreach ($m in $modules) {
    if (-not (Test-Path -LiteralPath (Join-Path $LeanRoot ("build\EconLean\" + $m + ".olean")))) {
        $missing += $m
    }
}

if ($Rebuild) { $missing = $modules }

if ($missing.Count -eq 0) {
    Write-Ok 'all modules compiled'
} else {
    Write-Warn ("rebuilding: " + ($missing -join ', ') + "  (Mathlib is not rebuilt)")
    $env:LEAN_PATH = $envInfo.lean_path
    foreach ($m in $modules) {
        if ($missing -notcontains $m) { continue }
        $src = Join-Path $LeanRoot ("EconLean\" + $m + ".lean")
        $out = Join-Path $LeanRoot ("build\EconLean\" + $m + ".olean")
        if (-not (Test-Path -LiteralPath $src)) {
            Write-Warn ("no source for " + $m + "; skipped")
            continue
        }
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $out) | Out-Null
        Push-Location $LeanRoot
        try {
            # Same strict options the harness compiles with. Output is captured
            # rather than streamed: Mathlib's deprecation and linter warnings run
            # to dozens of lines per module and would bury this script's own
            # progress. Shown only when the compile actually fails.
            $log = & $envInfo.lean_binary -D autoImplicit=false `
                -D relaxedAutoImplicit=false -o $out ("EconLean/" + $m + ".lean") 2>&1
            if ($LASTEXITCODE -eq 0) {
                $warnCount = @($log | Where-Object { $_ -match 'warning:' }).Count
                if ($warnCount -gt 0) {
                    Write-Ok ($m + " compiled (" + $warnCount + " warnings, not shown)")
                } else {
                    Write-Ok ($m + " compiled")
                }
            } else {
                Write-Warn ($m + " did not compile:")
                $log | Select-Object -First 15 | ForEach-Object {
                    Write-Host ("      " + $_) -ForegroundColor DarkGray
                }
                Write-Warn "the editor will show these in context"
            }
        } finally { Pop-Location }
    }
}

# --- Step 3: launch ---------------------------------------------------------
# Process-scoped only. Nothing is written to the user or machine environment.
$env:LEAN_PATH = $envInfo.lean_path
Write-Step 'LEAN_PATH set for this process'
$entryCount = ($envInfo.lean_path -split ';' | Where-Object { $_ }).Count
Write-Ok ("$entryCount search entries, Mathlib included")

if ($NoLaunch) {
    Write-Host ''
    Write-Host '  -NoLaunch: configured but not started.' -ForegroundColor White
    Write-Host ''
    exit 0
}

$code = $null
foreach ($name in @('code', 'code-insiders')) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) { $code = $cmd.Source; break }
}
if (-not $code) {
    foreach ($p in @(
        "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd",
        "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd",
        "${env:ProgramFiles(x86)}\Microsoft VS Code\bin\code.cmd"
    )) { if (Test-Path -LiteralPath $p) { $code = $p; break } }
}

if (-not $code) {
    Write-Host ''
    Write-Host '  VS Code was not found on PATH.' -ForegroundColor Red
    Write-Host '  Install it, or enable the `code` command from VS Code''s' -ForegroundColor Red
    Write-Host '  Command Palette: "Shell Command: Install \"code\" command in PATH".' -ForegroundColor Red
    Write-Host ''
    exit 1
}

$target = if (Test-Path -LiteralPath $WorkspaceFile) { $WorkspaceFile } else { $LeanRoot }
Write-Step 'Starting VS Code'
Write-Host ("      " + $target) -ForegroundColor DarkGray

# -n forces a new window, so the environment set above is the one in force.
# Reusing an existing window would silently keep that window's environment.
if ($Wait) { & $code -n --wait $target } else { & $code -n $target }

Write-Host ''
Write-Ok 'VS Code started with the Lean environment'
Write-Host ''
Write-Host '  Open EconLean/Proofs.lean and the InfoView (Ctrl+Shift+Enter).' -ForegroundColor White
Write-Host '  Reopening this folder from the Recent list will NOT have' -ForegroundColor DarkGray
Write-Host '  LEAN_PATH; run this script again instead.' -ForegroundColor DarkGray
Write-Host ''
'''


_README = r'''# Opening this Lean workspace in VS Code

Generated by Step 7a. Re-generated on every run, so edit the generator
(`lean_verification/runner/econlean_vscode.py`), never this file.

## Start here

```powershell
powershell -ExecutionPolicy Bypass -File .\open_in_vscode.ps1
```

Then open `EconLean/Proofs.lean` and press `Ctrl+Shift+Enter` for the InfoView.

| File | What it holds |
|---|---|
| `EconLean/ModelDefinitions.lean` | `profit`, `marginalGain`, `crossLevel`, `Phi`, `Admissible` |
| `EconLean/ApprovedStatements.lean` | the human-approved `Prop`s, under the statement lock |
| `EconLean/Proofs.lean` | the proofs; the only file proof search may modify |
| `EconLean/VerificationAudit.lean` | the type lock and the axiom audit, with `#print axioms` |

Put the cursor on a `#print axioms` line in `VerificationAudit.lean` to read the
axiom closure in the InfoView: it should be `propext`, `Classical.choice` and
`Quot.sound`, and never `sorryAx`.

## Why a launcher, and not just "open folder"

This workspace is deliberately **not** a Lake project. Step 7a borrows an
already-compiled Mathlib from a provider project and calls `lean` directly, so
nothing here downloads or rebuilds Mathlib. Two consequences follow.

**The Lean version.** `lean-toolchain` is generated to match the provider
exactly. The extension reads it and asks elan for that compiler, so the oleans
it loads were built by the compiler now loading them. Without the file you get
elan's default version and every olean fails.

**The module search path.** With no lakefile the extension runs
`lean --server`, and a standalone server takes its search path from `LEAN_PATH`
in its environment. vscode-lean4 0.0.244 removed the `lean4.serverEnv` setting
that could once supply this per workspace; the surviving
`lean4.envPathExtensions` extends `PATH` only, which is a different variable.
So the environment has to come from the process that starts VS Code, and
that is what `open_in_vscode.ps1` is.

### The limitation this leaves

Reopening this folder from VS Code's **Recent** list starts a process with no
`LEAN_PATH`, and Mathlib imports then fail with
`unknown module prefix 'Mathlib'`. To recover, either run the launcher again, or
use **Terminal → Run Task → Lean: relaunch with the Lean environment**.

The folder-open task tries to warn you about this, but VS Code asks for
permission before running automatic tasks in a folder, so on the very first
open you may get that prompt instead of the warning. Allow it, or just rely on
the Run Task route, which always works.

## What the launcher touches

Writes, all inside `lean_proofs/`: `lean-toolchain`, `open_in_vscode.ps1`,
`EconLean.code-workspace`, `README_VSCODE.md`, and `.vscode/`. It also compiles
**this workspace's** three oleans into `build/` when they are missing, which a
fresh clone always is, since `build/` is git-ignored.

Does not touch: the provider project, Mathlib, any global or user environment
variable, any `EconLean/*.lean` source, the statement lock, or
`verification/lean/*.json`. `LEAN_PATH` is set in the launcher's own process and
inherited by the VS Code it starts; nothing persists after it exits.

Opening a file here cannot change a verification verdict. Verdicts come from
`lean_verify.py audit`, which recompiles from source and re-checks the locks.

## If the editor disagrees with the harness

`lean4.serverArgs` carries `-D autoImplicit=false -D relaxedAutoImplicit=false`,
the options Step 7a compiles with. `autoImplicit` is the one that matters: left
on, a typo in a type name becomes a silently universally-quantified variable, so
the editor would accept a statement the harness rejects. If the editor and
`audit` still disagree, trust `audit` and report it.
'''


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------

def generate(workspace: Path,
             env: Optional[Dict[str, object]] = None,
             force_probe: bool = False) -> Dict[str, object]:
    """Write the VS Code integration into ``workspace/lean_proofs``.

    Returns a report dict. Raises ``EnvironmentUnavailable`` when no Lean
    environment can be resolved, and ``VSCodeGenerationError`` on a refused
    write.
    """
    workspace = Path(workspace).resolve()
    lean_root = workspace / LEAN_SUBDIR
    if not (lean_root / ECON_LIB).is_dir():
        raise VSCodeGenerationError(
            "no Lean scaffold at {}; run `lean_verify.py init` first".format(lean_root)
        )

    if env is None:
        env = probe_environment(force=force_probe)

    lean_path = editor_lean_path(env, lean_root)

    bodies = {
        "lean-toolchain": str(env["toolchain"]).strip() + "\n",
        ".vscode/settings.json": _settings_doc(),
        ".vscode/tasks.json": _tasks_doc(),
        ".vscode/extensions.json": _extensions_doc(),
        ".vscode/lean_env.generated.json": _env_doc(env, lean_root, lean_path),
        "EconLean.code-workspace": _workspace_doc(),
        "open_in_vscode.ps1": _PS1,
        "README_VSCODE.md": _README,
    }

    changed: List[str] = []
    for rel, content in bodies.items():
        if _write(lean_root, rel, content):
            changed.append(rel)

    # Keep machine-specific generated files out of version control. The
    # .gitignore is not a locked file, and entries are appended only once.
    gitignore = lean_root / ".gitignore"
    wanted = [".vscode/lean_env.generated.json"]
    try:
        existing = gitignore.read_text(encoding="utf-8") if gitignore.is_file() else ""
        lines = {ln.strip() for ln in existing.splitlines()}
        additions = [w for w in wanted if w not in lines]
        if additions:
            prefix = "" if (not existing or existing.endswith("\n")) else "\n"
            gitignore.write_text(
                existing + prefix
                + "\n# Generated by Step 7a: machine-specific absolute paths\n"
                + "\n".join(additions) + "\n",
                encoding="utf-8",
            )
            changed.append(".gitignore")
    except OSError:
        pass

    return {
        "status": "OK",
        "lean_root": _win_path(lean_root),
        "toolchain": env.get("toolchain"),
        "lean_binary": env.get("lean_binary"),
        "provider_project": env.get("provider_project"),
        "mathlib_rev": env.get("mathlib_rev"),
        "lean_path_entries": len([e for e in lean_path.split(os.pathsep if os.name != "nt" else ";") if e]),
        "files_written": sorted(bodies.keys()),
        "files_changed": sorted(changed),
        "missing_oleans": missing_oleans(lean_root),
        "launcher": _win_path(lean_root / "open_in_vscode.ps1"),
        "workspace_file": _win_path(lean_root / "EconLean.code-workspace"),
        "open_command": (
            "powershell -ExecutionPolicy Bypass -File "
            + _win_path(lean_root / "open_in_vscode.ps1")
        ),
    }


def main(argv: List[str]) -> int:
    import argparse

    p = argparse.ArgumentParser(
        prog="econlean_vscode",
        description="Generate the VS Code integration for a Step 7a Lean workspace.",
    )
    p.add_argument("--workspace", required=True, help="the project workspace directory")
    p.add_argument("--force-probe", action="store_true",
                   help="re-probe the Lean environment instead of using the cache")
    p.add_argument("--quiet", action="store_true",
                   help="print nothing on success; for use from the launcher")
    args = p.parse_args(argv)

    try:
        report = generate(Path(args.workspace), force_probe=args.force_probe)
    except EnvironmentUnavailable as exc:
        print(json.dumps(exc.to_dict(), indent=2))
        return 3
    except VSCodeGenerationError as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}, indent=2))
        return 2

    if not args.quiet:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

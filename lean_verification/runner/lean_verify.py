"""lean_verify.py -- the deterministic entry point for Step 7a.

Every Lean invocation the pipeline makes goes through this script. That is what
turns the budget from a prompt instruction into an enforced limit: the counter
is read from disk and incremented before the subprocess starts, so restarting
the agent, resuming the pipeline, or spawning a subagent does not reset it.

Commands
--------
  env-check                 Probe the Lean + Mathlib environment and report.
  init      --workspace W   Create the Lean scaffold from the templates.
  lock      --workspace W   Record the statement lock after human approval.
  attempt   --workspace W   One budgeted proof attempt (compiles Proofs.lean).
  audit     --workspace W   Independent verification: lock, types, axioms, scan.
  skip      --workspace W   Record NOT_ATTEMPTED when the researcher declines.
  budget    --workspace W   Show the budget, or extend it with authorization.
  status    --workspace W   Print lean_verification_status.json.
  vscode    --workspace W   Write the VS Code integration for the Lean workspace.

Usage is documented in prompts/07a-formal-verification.md and
lean_verification/README.md.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from econlean_vscode import (  # noqa: E402
    VSCodeGenerationError,
    generate as generate_vscode_integration,
    missing_oleans,
)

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

from econlean_audit import DEFAULT_AXIOM_ALLOWLIST, run_full_audit  # noqa: E402
from econlean_budget import Budget, BudgetExhausted  # noqa: E402
from econlean_env import (  # noqa: E402
    LEAN_VERIFICATION_DIR,
    EnvironmentUnavailable,
    probe_environment,
)
from econlean_lock import (  # noqa: E402
    create_lock,
    extract_statement_names,
    load_lock,
    verify_lock,
)
from econlean_runner import compile_file  # noqa: E402

TEMPLATES_DIR = LEAN_VERIFICATION_DIR / "templates"

LEAN_SUBDIR = Path("lean_proofs")
STATE_SUBDIR = Path("verification") / "lean"

FILE_ORDER = [
    ("ModelDefinitions", "EconLean/ModelDefinitions.lean"),
    ("ApprovedStatements", "EconLean/ApprovedStatements.lean"),
    ("Proofs", "EconLean/Proofs.lean"),
]
AUDIT_FILE = ("VerificationAudit", "EconLean/VerificationAudit.lean")


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())


def _lean_root(workspace: Path) -> Path:
    return Path(workspace) / LEAN_SUBDIR


def _build_dir(workspace: Path) -> Path:
    return _lean_root(workspace) / "build"


def _state_dir(workspace: Path) -> Path:
    return Path(workspace) / STATE_SUBDIR


def _log_attempt(workspace: Path, record: Dict[str, object]) -> None:
    """Append one line to the proof search log. Append-only, never rewritten."""
    path = _state_dir(workspace) / "lean_proof_search_log.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _write_status(workspace: Path, status: Dict[str, object]) -> Path:
    path = _state_dir(workspace) / "lean_verification_status.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(status, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return path


def _emit(payload: Dict[str, object], exit_code: int) -> int:
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return exit_code


def _env_or_report() -> Dict[str, object]:
    """Resolve the environment, or exit with ENVIRONMENT_UNAVAILABLE.

    Environment problems must never start a proof repair loop, so this raises
    out of the command rather than returning something the caller might retry.
    """
    return probe_environment()


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------

def cmd_env_check(args) -> int:
    try:
        env = _env_or_report()
    except EnvironmentUnavailable as exc:
        payload = exc.to_dict()
        payload["remediation_note"] = (
            "Step 7a records ENVIRONMENT_UNAVAILABLE and the pipeline continues "
            "to Step 7b / Step 8. Do not attempt proof repair."
        )
        return _emit(payload, 3)
    env = dict(env)
    env["mathlib_first_tools"] = ["exact?", "apply?", "simp?", "rw?", "aesop", "hint"]
    return _emit(env, 0)


def cmd_init(args) -> int:
    workspace = Path(args.workspace).resolve()
    lean_root = _lean_root(workspace)
    econ = lean_root / "EconLean"
    econ.mkdir(parents=True, exist_ok=True)
    _state_dir(workspace).mkdir(parents=True, exist_ok=True)
    _build_dir(workspace).mkdir(parents=True, exist_ok=True)

    created, skipped = [], []
    for _, rel in FILE_ORDER + [AUDIT_FILE]:
        src = TEMPLATES_DIR / Path(rel).name
        dst = lean_root / rel
        if dst.is_file():
            skipped.append(rel)
            continue
        if not src.is_file():
            return _emit({"status": "ERROR", "detail": "missing template {}".format(src)}, 2)
        shutil.copyfile(src, dst)
        created.append(rel)

    gitignore = lean_root / ".gitignore"
    if not gitignore.is_file():
        gitignore.write_text("build/\n*.olean\n*.ilean\n", encoding="utf-8")

    Budget.load_or_create(workspace, _limits_from_args(args))
    return _emit(
        {
            "status": "OK",
            "lean_root": str(lean_root).replace("\\", "/"),
            "created": created,
            "skipped_existing": skipped,
            "next_step": (
                "Fill ModelDefinitions.lean and ApprovedStatements.lean, write "
                "outputs/formalization_audit.md, then present FORMALIZATION APPROVAL. "
                "Run `lean_verify.py lock` only after the researcher approves."
            ),
        },
        0,
    )


def _limits_from_args(args) -> Dict[str, int]:
    limits = {}
    for key in (
        "max_attempts_per_claim",
        "lean_wall_clock_timeout_seconds",
        "step_total_budget_seconds",
        "max_consecutive_identical_errors",
        "max_claims_per_step",
        "mathlib_search_budget_seconds",
    ):
        value = getattr(args, key, None)
        if value is not None:
            limits[key] = value
    return limits


def cmd_lock(args) -> int:
    workspace = Path(args.workspace).resolve()
    lean_root = _lean_root(workspace)
    try:
        env = _env_or_report()
    except EnvironmentUnavailable as exc:
        return _emit(exc.to_dict(), 3)

    approved_path = lean_root / "EconLean" / "ApprovedStatements.lean"
    if not approved_path.is_file():
        return _emit({"status": "ERROR", "detail": "no {}".format(approved_path)}, 2)

    statements = extract_statement_names(approved_path)
    if not statements:
        return _emit(
            {
                "status": "ERROR",
                "detail": (
                    "ApprovedStatements.lean declares no `*_stmt : Prop` definition. "
                    "Each target must be stated as a Prop-valued definition so that "
                    "the proof can be typechecked against it."
                ),
            },
            2,
        )

    approval = {
        "approved_by": args.approved_by,
        "approved_at": _now(),
        "response": args.response,
        "formalization_audit": args.audit_path,
        "approved_axioms": args.approve_axiom or [],
        "scope_note": args.scope_note,
    }
    try:
        lock = create_lock(
            workspace=workspace,
            lean_root=lean_root,
            claim_ids=args.claim_id or [],
            approval=approval,
            env_info=env,
        )
    except (ValueError, FileNotFoundError) as exc:
        return _emit({"status": "ERROR", "detail": str(exc)}, 2)

    budget = Budget.load_or_create(workspace, _limits_from_args(args))
    budget.start_step_clock()

    return _emit(
        {
            "status": "LOCKED",
            "locked_at": lock["created_at"],
            "claim_ids": lock["claim_ids"],
            "approved_statements": list(lock["approved_statements"].keys()),
            "locked_files": {k: v["sha256_normalized"][:16] for k, v in lock["locked_files"].items()},
            "mathlib_rev": lock["environment"]["mathlib_rev"],
            "budget": budget.snapshot(),
        },
        0,
    )


def _compile_chain(
    workspace: Path,
    env: Dict[str, object],
    timeout: float,
    include_audit: bool,
) -> Dict[str, Dict[str, object]]:
    """Compile the module chain in dependency order, stopping at the first error."""
    lean_root = _lean_root(workspace)
    build = _build_dir(workspace)
    results: Dict[str, Dict[str, object]] = {}

    for label, rel in FILE_ORDER:
        src = lean_root / rel
        if not src.is_file():
            results[label] = {
                "ok": False, "error_class": "ENVIRONMENT_FAILURE",
                "messages": ["missing file {}".format(rel)], "has_error": True,
                "has_sorry": False, "timed_out": False, "exit_code": None,
                "lean_seconds": 0.0, "axiom_lines": [], "goals": [], "diagnostics": [],
            }
            return results
        olean = build / Path(rel).with_suffix(".olean")
        res = compile_file(
            lean_file=src,
            source_root=lean_root,
            build_dir=build,
            timeout_seconds=timeout,
            olean_out=olean,
            env_info=env,
        )
        results[label] = res
        # A hard error or a timeout leaves no usable olean, so the chain cannot
        # continue. A `sorry` does leave one: elaboration succeeded and the
        # declaration exists, it is simply unproved. Continuing in that case is
        # what lets VerificationAudit.lean run `#print axioms` and name sorryAx
        # explicitly, which is the authoritative evidence of the gap and the
        # only check that sees a gap hidden behind a separately compiled module.
        if res.get("timed_out") or res.get("has_error"):
            return results

    if include_audit:
        label, rel = AUDIT_FILE
        src = lean_root / rel
        if src.is_file():
            results[label] = compile_file(
                lean_file=src,
                source_root=lean_root,
                build_dir=build,
                timeout_seconds=timeout,
                olean_out=None,  # the audit file is elaborated, never cached
                env_info=env,
            )
    return results


def cmd_attempt(args) -> int:
    """One budgeted proof attempt. Refuses when the budget is spent."""
    workspace = Path(args.workspace).resolve()
    claim_id = args.claim_id

    try:
        env = _env_or_report()
    except EnvironmentUnavailable as exc:
        payload = exc.to_dict()
        payload["note"] = "No attempt was consumed. Do not enter a repair loop."
        return _emit(payload, 3)

    lock = load_lock(workspace)
    if lock is None:
        return _emit(
            {
                "status": "FORMALIZATION_REVIEW_REQUIRED",
                "detail": (
                    "no statement lock. Proof search may not begin before the "
                    "researcher approves the formalization at the FORMALIZATION "
                    "APPROVAL checkpoint."
                ),
            },
            4,
        )

    budget = Budget.load_or_create(workspace)
    budget.start_step_clock()

    # The lock must hold before a proof attempt, not only after. A violation
    # found here means the definitions moved while the search was running.
    pre_lock = verify_lock(workspace, _lean_root(workspace))
    if pre_lock["verdict"] == "STATEMENT_LOCK_VIOLATION":
        budget.pause_step_clock()
        return _emit(
            {
                "status": "INTEGRITY_CHECK_FAILED",
                "headline": "STATEMENT LOCK VIOLATION",
                "detail": (
                    "The approved definitions or statements changed. Proof search "
                    "may not continue. Return to Step 5 (Assumption Audit) or "
                    "Step 6 (Proposition Generation) and seek a fresh approval."
                ),
                "violations": pre_lock["violations"],
                "budget": budget.snapshot(),
            },
            5,
        )

    try:
        auth = budget.authorize_attempt(claim_id)
    except BudgetExhausted as exc:
        budget.pause_step_clock()
        payload = {
            "status": "BUDGET_EXHAUSTED",
            "headline": "VERIFICATION INCOMPLETE",
            "reason": exc.reason,
            "detail": exc.detail,
            "budget": budget.snapshot(),
            "required_action": (
                "Write the VERIFICATION INCOMPLETE block into "
                "outputs/lean_verification_report.md and continue to Step 7b / "
                "Step 8. Do not start another attempt. Only an explicit "
                "researcher instruction extends the budget, via "
                "`lean_verify.py budget --extend`."
            ),
        }
        _log_attempt(workspace, {
            "at": _now(), "claim_id": claim_id, "event": "ATTEMPT_REFUSED",
            "reason": exc.reason, "detail": exc.detail,
        })
        return _emit(payload, 6)

    timeout = float(auth["lean_timeout_seconds"])
    results = _compile_chain(workspace, env, timeout, include_audit=False)

    proofs = results.get("Proofs")
    failing_label, failing = None, None
    for label, _ in FILE_ORDER:
        res = results.get(label)
        if res is not None and not res["ok"]:
            failing_label, failing = label, res
            break

    if failing is None:
        outcome = proofs if proofs is not None else {}
        resolved = True
        error_class, messages, goals = "", [], []
        lean_seconds = sum(float(r.get("lean_seconds") or 0) for r in results.values())
    else:
        resolved = False
        error_class = str(failing.get("error_class") or "OTHER_ERROR")
        messages = list(failing.get("messages") or [])
        goals = list(failing.get("goals") or [])
        lean_seconds = sum(float(r.get("lean_seconds") or 0) for r in results.values())
        # A failure in a locked file is a formalization problem, not a proof
        # problem, and must not be repaired by editing the proof.
        # Only a genuine elaboration error in a locked file is a formalization
        # defect. A timeout or an environment failure there says nothing about
        # the formalization, and relabelling it would send the repair in a
        # direction the evidence does not support.
        if failing_label in ("ModelDefinitions", "ApprovedStatements") and error_class not in (
            "TIMEOUT",
            "ENVIRONMENT_FAILURE",
        ):
            error_class = "LOCKED_FILE_ERROR"

    progress = budget.record_result(
        claim_id=claim_id,
        lean_seconds=lean_seconds,
        error_class=error_class,
        messages=messages,
        resolved=resolved,
    )

    proofs_path = _lean_root(workspace) / "EconLean" / "Proofs.lean"
    proof_hash = None
    if proofs_path.is_file():
        import hashlib

        proof_hash = hashlib.sha256(
            proofs_path.read_text(encoding="utf-8").replace("\r\n", "\n").encode("utf-8")
        ).hexdigest()[:16]

    record = {
        "at": _now(),
        "event": "ATTEMPT",
        "attempt_id": auth["attempt_id"],
        "attempt_number": auth["attempt_number"],
        "claim_id": claim_id,
        "proof_file_sha256": proof_hash,
        "strategy_note": args.strategy or None,
        "mathlib_lemmas_used": args.mathlib_lemma or [],
        "resolved": resolved,
        "error_class": error_class,
        "error_signature": progress["signature"],
        "messages": messages[:5],
        "unsolved_goals": goals[:5],
        "lean_seconds": round(lean_seconds, 3),
        "attempts_remaining": auth["attempts_remaining"],
        "step_seconds_remaining": round(float(auth["step_seconds_remaining"]), 1),
        "no_progress_triggered": progress["no_progress"],
    }
    _log_attempt(workspace, record)

    payload = {
        "status": "PROOF_COMPILES" if resolved else "ATTEMPT_FAILED",
        "attempt": record,
        "budget": budget.snapshot(),
        "repair_guidance": _repair_guidance(error_class),
    }
    if resolved:
        payload["next_step"] = (
            "Run `lean_verify.py audit` for independent verification. A compiling "
            "proof is not a verified one: exit code 0 is also returned for a file "
            "whose theorems rest on sorry."
        )
    if progress["no_progress"]:
        payload["headline"] = "VERIFICATION INCOMPLETE"
        payload["status"] = "BUDGET_EXHAUSTED"
        payload["reason"] = "NO_PROGRESS"
        payload["detail"] = (
            "Two consecutive attempts produced the same normalized error. The "
            "search ended. Record what is unresolved and continue the pipeline."
        )
    if not resolved and error_class == "LOCKED_FILE_ERROR":
        payload["detail"] = (
            "The error is in a locked file. Repairing it by editing the model "
            "definitions or the approved statement is a statement substitution. "
            "Return to the formalization audit and seek re-approval."
        )
    budget.pause_step_clock()
    return _emit(payload, 0 if resolved else 1)


def _repair_guidance(error_class: str) -> str:
    table = {
        "": "",
        "SYNTAX_ERROR": "Fix the syntax. Do not change the proof strategy on a parse error.",
        "UNKNOWN_IDENTIFIER": (
            "A Mathlib name was guessed. Confirm the real name in this "
            "installation with `exact?`, `apply?`, or by grepping the Mathlib "
            "source under the provider project. Never write a remembered name."
        ),
        "TYPE_MISMATCH": (
            "Check the types and the mathematical definitions. Often a missing "
            "coercion, or a statement about the wrong object."
        ),
        "UNSOLVED_GOALS": (
            "Search Mathlib for the remaining goal before building a proof of it. "
            "Decompose into named auxiliary lemmas only if nothing exists."
        ),
        "TACTIC_FAILED": (
            "The tactic is not the problem to solve first. Check whether the goal "
            "is what you think, then look for the Mathlib lemma that closes it."
        ),
        "PROOF_GAP": "A declaration uses sorry. The proof is not finished.",
        "MAX_HEARTBEATS": (
            "Elaboration exceeded its budget. Simplify the proof or split it. Do "
            "not set maxHeartbeats 0; the audit rejects it."
        ),
        "MAX_RECURSION": "Reduce recursion, or raise maxRecDepth within the agreed ceiling.",
        "TIMEOUT": (
            "The wall-clock budget was spent. Record it and stop, or spend "
            "remaining budget on a different strategy -- not the same one."
        ),
        "LOCKED_FILE_ERROR": (
            "The error is in a locked file. This is a formalization defect, not a "
            "proof defect. Seek re-approval; do not edit the statement."
        ),
        "ENVIRONMENT_FAILURE": "An environment problem. Record it and stop. Do not repair proofs.",
    }
    return table.get(error_class, "Classify the error before editing the proof.")


def cmd_audit(args) -> int:
    """Independent verification. This command decides the final status."""
    workspace = Path(args.workspace).resolve()
    lean_root = _lean_root(workspace)

    try:
        env = _env_or_report()
    except EnvironmentUnavailable as exc:
        status = dict(exc.to_dict())
        status["audited_at"] = _now()
        _write_status(workspace, status)
        return _emit(status, 3)

    budget = Budget.load_or_create(workspace)
    # The audit is verification, not search. It is not charged an attempt, and
    # it is deliberately given its own generous timeout so that an exhausted
    # search budget cannot prevent the integrity checks from running.
    timeout = float(args.timeout or 300)

    results = _compile_chain(workspace, env, timeout, include_audit=True)
    audit_label = AUDIT_FILE[0]
    audit_result = results.get(audit_label) or {
        "ok": False, "has_error": True, "has_sorry": False, "timed_out": False,
        "axiom_lines": [], "messages": ["VerificationAudit.lean was not compiled"],
    }

    lock_verdict = verify_lock(workspace, lean_root)
    lock = load_lock(workspace) or {}
    expected_statements = list((lock.get("approved_statements") or {}).keys())

    target_theorems = args.theorem or []
    if not target_theorems:
        # Convention: statement `P1_stmt` is proved by theorem `P1`.
        target_theorems = [s[:-5] for s in expected_statements if s.endswith("_stmt")]

    allowlist = args.allow_axiom or DEFAULT_AXIOM_ALLOWLIST

    audit = run_full_audit(
        workspace=workspace,
        lean_root=lean_root,
        compile_results={k: v for k, v in results.items() if k != audit_label},
        audit_file_result=audit_result,
        lock_verdict=lock_verdict,
        target_theorems=target_theorems,
        expected_statements=expected_statements,
        allowlist=allowlist,
    )

    status = dict(audit)
    status["claim_ids"] = lock.get("claim_ids", [])
    status["environment"] = {
        "toolchain": env.get("toolchain"),
        "lean_version": env.get("lean_version"),
        "mathlib_rev": env.get("mathlib_rev"),
        "provider_project": env.get("provider_project"),
    }
    status["budget"] = budget.snapshot()
    status["scope"] = lock.get("approval", {}).get("scope_note")
    status["verification_scope_disclaimer"] = (
        "VERIFIED means the human-approved formal statement was proved in Lean "
        "with a clean axiom closure. It does not mean the economic model is "
        "correct, that its assumptions are realistic, that every proposition in "
        "the paper was checked, or that the theory has empirical content."
    )


    path = _write_status(workspace, status)
    _log_attempt(workspace, {
        "at": _now(), "event": "AUDIT", "status": status["status"],
        "blocking_count": len(status["blocking_findings"]),
    })

    # Step 7a ends here, so refresh the VS Code integration now: the researcher
    # can open the workspace and read the definitions, the statements, the
    # proofs and the axiom audit in the InfoView. Done for every verdict, not
    # only VERIFIED -- a failed integrity check is when the InfoView is most
    # useful. Never fatal; a verdict does not depend on an editor config.
    vscode_report = _refresh_vscode_integration(workspace, env=env)

    printable = {
        "status": status["status"],
        "status_file": str(path).replace("\\", "/"),
        "blocking_findings": status["blocking_findings"],
        "axiom_closure": status["checks"]["axiom_closure"]["per_theorem"],
        "statement_lock": lock_verdict["verdict"],
        "human_approved": status.get("human_approved"),
        "approved_by": status.get("approved_by"),
        "warnings": status.get("warnings", []),
        "type_lock": status["checks"]["type_lock"]["verdict"],
        "vscode": {
            "status": vscode_report.get("status"),
            "open_command": vscode_report.get("open_command"),
            "reason": vscode_report.get("reason"),
        },
        "target_theorems": target_theorems,
        "budget": status["budget"],
    }
    return _emit(printable, 0 if status["status"] == "VERIFIED" else 1)


def cmd_skip(args) -> int:
    """Record that the researcher declined Lean verification.

    Stage 7a's SKIP branch still owes downstream stages a machine-readable
    answer. Without this, a skipped stage and a stage that silently failed to
    run look identical to a later agent reading the workspace.
    """
    workspace = Path(args.workspace).resolve()
    status = {
        "schema_version": "1.0",
        "status": "NOT_ATTEMPTED",
        "audited_at": _now(),
        "reason": args.reason or "researcher declined Lean verification at HiL-7a",
        "declined_by": args.declined_by,
        "claim_ids": args.claim_id or [],
        "blocking_findings": [],
        "warnings": [],
        "verification_scope_disclaimer": (
            "Stage 7a did not run. No claim's status is affected: a claim keeps "
            "whatever proof_status it already had. NOT_ATTEMPTED is not evidence "
            "for or against any claim."
        ),
    }
    path = _write_status(workspace, status)
    _log_attempt(workspace, {"at": _now(), "event": "SKIP", "status": "NOT_ATTEMPTED",
                             "reason": status["reason"]})
    return _emit({"status": "NOT_ATTEMPTED", "status_file": str(path).replace("\\", "/"),
                  "next_step": "Continue to HiL-N1 (Stage 7b decision). Create no Lean artifacts."}, 0)


def cmd_budget(args) -> int:
    workspace = Path(args.workspace).resolve()
    budget = Budget.load_or_create(workspace)
    if args.extend:
        if not args.authorized_by:
            return _emit(
                {
                    "status": "ERROR",
                    "detail": (
                        "--extend requires --authorized-by. A budget increase is the "
                        "researcher's decision and is recorded with its authorization."
                    ),
                },
                2,
            )
        limits = _limits_from_args(args)
        if not limits:
            return _emit({"status": "ERROR", "detail": "no limits given to extend"}, 2)
        budget.set_limits(limits, args.authorized_by, args.reason or "not stated")
        return _emit({"status": "EXTENDED", "budget": budget.snapshot()}, 0)
    return _emit({"status": "OK", "budget": budget.snapshot()}, 0)


def cmd_status(args) -> int:
    workspace = Path(args.workspace).resolve()
    path = _state_dir(workspace) / "lean_verification_status.json"
    if not path.is_file():
        return _emit(
            {
                "status": "NOT_ATTEMPTED",
                "detail": "no lean_verification_status.json in this workspace",
            },
            0,
        )
    with path.open("r", encoding="utf-8") as fh:
        return _emit(json.load(fh), 0)


def _refresh_vscode_integration(workspace: Path, env=None) -> Dict[str, object]:
    """Write the VS Code integration, reporting failure without raising.

    Called at the end of `audit` so that a verified workspace is always
    openable in the editor. It is deliberately non-fatal: the integration is a
    convenience, and a verification verdict must never depend on whether an
    editor config could be written.
    """
    try:
        return generate_vscode_integration(workspace, env=env)
    except (EnvironmentUnavailable, VSCodeGenerationError, OSError) as exc:
        return {"status": "SKIPPED", "reason": "{}: {}".format(type(exc).__name__, exc)}


def cmd_vscode(args) -> int:
    workspace = Path(args.workspace).resolve()
    try:
        report = generate_vscode_integration(
            workspace, force_probe=getattr(args, "force_probe", False)
        )
    except EnvironmentUnavailable as exc:
        return _emit(exc.to_dict(), 3)
    except VSCodeGenerationError as exc:
        return _emit({"status": "ERROR", "reason": str(exc)}, 2)
    return _emit(report, 0)


# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lean_verify.py", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    def add_budget_flags(sp):
        sp.add_argument("--max-attempts-per-claim", type=int, dest="max_attempts_per_claim")
        sp.add_argument("--lean-timeout", type=int, dest="lean_wall_clock_timeout_seconds")
        sp.add_argument("--step-budget", type=int, dest="step_total_budget_seconds")
        sp.add_argument("--max-identical-errors", type=int, dest="max_consecutive_identical_errors")
        sp.add_argument("--max-claims", type=int, dest="max_claims_per_step")
        sp.add_argument("--mathlib-search-budget", type=int, dest="mathlib_search_budget_seconds")

    sp = sub.add_parser("env-check", help="probe the Lean + Mathlib environment")
    sp.add_argument("--force", action="store_true")
    sp.set_defaults(func=cmd_env_check)

    sp = sub.add_parser("init", help="create the Lean scaffold in a workspace")
    sp.add_argument("--workspace", required=True)
    add_budget_flags(sp)
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("lock", help="record the statement lock after human approval")
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--approved-by", required=True, help="who approved, e.g. 'human:Chen Zhu'")
    sp.add_argument("--response", required=True, help="the researcher's verbatim answer")
    sp.add_argument("--claim-id", action="append", help="pipeline claim ID, repeatable")
    sp.add_argument("--audit-path", default="outputs/formalization_audit.md")
    sp.add_argument("--approve-axiom", action="append", help="extra axiom the researcher approved")
    sp.add_argument("--scope-note", default="", help="what the formalization does and does not cover")
    add_budget_flags(sp)
    sp.set_defaults(func=cmd_lock)

    sp = sub.add_parser("attempt", help="one budgeted proof attempt")
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--claim-id", required=True)
    sp.add_argument("--strategy", help="one line on what this attempt changed")
    sp.add_argument("--mathlib-lemma", action="append", help="Mathlib lemma used, repeatable")
    sp.set_defaults(func=cmd_attempt)

    sp = sub.add_parser("audit", help="independent verification; decides the status")
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--theorem", action="append", help="target theorem name, repeatable")
    sp.add_argument("--allow-axiom", action="append", help="override the axiom allowlist")
    sp.add_argument("--timeout", type=int, default=300)
    sp.set_defaults(func=cmd_audit)

    sp = sub.add_parser("budget", help="show or extend the budget")
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--extend", action="store_true")
    sp.add_argument("--authorized-by")
    sp.add_argument("--reason")
    add_budget_flags(sp)
    sp.set_defaults(func=cmd_budget)

    sp = sub.add_parser("skip", help="record NOT_ATTEMPTED when the researcher declines")
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--reason")
    sp.add_argument("--declined-by", help="who declined, e.g. 'human:<name>'")
    sp.add_argument("--claim-id", action="append")
    sp.set_defaults(func=cmd_skip)

    sp = sub.add_parser(
        "vscode",
        help="write the VS Code integration (lean-toolchain, launcher, workspace)",
    )
    sp.add_argument("--workspace", required=True)
    sp.add_argument("--force-probe", action="store_true", dest="force_probe",
                    help="re-probe the Lean environment instead of using the cache")
    sp.set_defaults(func=cmd_vscode)

    sp = sub.add_parser("status", help="print the machine-readable status")
    sp.add_argument("--workspace", required=True)
    sp.set_defaults(func=cmd_status)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

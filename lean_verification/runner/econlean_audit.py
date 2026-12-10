"""Proof integrity audit: what stands between a compiling file and VERIFIED.

Lean exits 0 on a file whose theorems are all proved by ``sorry``. Compilation
success is therefore not evidence, and this module never treats it as such.
Five independent checks must all pass:

1. **Elaboration.** Every file compiles with no error diagnostic.
2. **Statement lock.** The locked files still hash to their approved values,
   and every approved statement is textually unchanged.
3. **Type lock.** ``VerificationAudit.lean`` typechecks ``example : <stmt> := <thm>``
   for every approved statement, so the proof inhabits the approved ``Prop``.
4. **Axiom closure.** ``#print axioms`` on each target theorem returns only
   axioms on the allowlist. ``sorryAx`` anywhere in the transitive closure is
   fatal, and this is what catches a gap hidden in an auxiliary lemma.
5. **Source scan.** No ``sorry``, ``admit``, ``native_decide``, unapproved
   ``axiom`` declaration, or ``maxHeartbeats 0`` in any proof file.

Checks 4 and 5 overlap deliberately. The axiom closure is the authoritative
one, because it sees through indirection that a text scan cannot. The text
scan catches the cases the axiom check cannot see: an escape hatch in a
declaration that no target theorem happens to depend on yet, and budget
options raised beyond what was agreed.

If the audit cannot read or parse the axiom output, the result is
INTEGRITY_CHECK_FAILED. An audit that cannot complete does not pass.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# The Lean axioms a classical mathematics development is expected to use.
# Anything else is an extension of the trusted computing base and needs the
# researcher's explicit approval, recorded in the lock.
DEFAULT_AXIOM_ALLOWLIST = ["propext", "Classical.choice", "Quot.sound"]

# Axioms that are always fatal regardless of allowlist configuration.
FATAL_AXIOMS = ["sorryAx"]

# Tokens that short-circuit a proof. `native_decide` is included because it
# moves trust from the kernel to the compiler and the host machine.
FORBIDDEN_TOKENS = [
    (r"\bsorry\b", "sorry"),
    (r"\badmit\b", "admit"),
    (r"\bnative_decide\b", "native_decide"),
    (r"\bsorryAx\b", "sorryAx"),
]

AXIOM_DECL = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?axiom\s+([A-Za-z_][A-Za-z0-9_.']*)", re.MULTILINE)
HEARTBEAT_ZERO = re.compile(r"set_option\s+maxHeartbeats\s+0\b")
HEARTBEAT_ANY = re.compile(r"set_option\s+maxHeartbeats\s+(\d+)")
RECDEPTH_ANY = re.compile(r"set_option\s+maxRecDepth\s+(\d+)")

# Ceilings on Lean's internal computation budget. Raising these without limit
# is the in-Lean equivalent of removing the wall-clock timeout.
MAX_ALLOWED_HEARTBEATS = 1000000
MAX_ALLOWED_RECDEPTH = 4096


def strip_comments(text: str) -> str:
    """Remove Lean line and block comments so a scan does not fire on prose.

    Doc comments mentioning the word "sorry" in an explanation are not proof
    gaps, and a scan that cannot tell the difference trains people to ignore it.
    """
    out = []
    i, n = 0, len(text)
    depth = 0
    while i < n:
        if depth == 0 and text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j == -1 else j
            continue
        if text.startswith("/-", i):
            depth += 1
            i += 2
            continue
        if depth > 0 and text.startswith("-/", i):
            depth -= 1
            i += 2
            continue
        if depth == 0:
            out.append(text[i])
        i += 1
    return "".join(out)


def scan_source(path: Path) -> Dict[str, object]:
    """Text-level integrity scan of one Lean file."""
    raw = Path(path).read_text(encoding="utf-8")
    code = strip_comments(raw)

    findings: List[Dict[str, object]] = []
    lines = code.splitlines()
    for pattern, label in FORBIDDEN_TOKENS:
        rx = re.compile(pattern)
        for idx, line in enumerate(lines, start=1):
            if rx.search(line):
                findings.append({"kind": "FORBIDDEN_TOKEN", "token": label,
                                 "line": idx, "text": line.strip()[:200]})

    declared_axioms = AXIOM_DECL.findall(code)

    options: List[Dict[str, object]] = []
    if HEARTBEAT_ZERO.search(code):
        findings.append({
            "kind": "UNBOUNDED_HEARTBEATS",
            "detail": "set_option maxHeartbeats 0 removes Lean's elaboration budget",
        })
    for m in HEARTBEAT_ANY.finditer(code):
        value = int(m.group(1))
        options.append({"option": "maxHeartbeats", "value": value})
        if value == 0 or value > MAX_ALLOWED_HEARTBEATS:
            findings.append({
                "kind": "EXCESSIVE_HEARTBEATS",
                "detail": "maxHeartbeats {} exceeds the agreed ceiling {}".format(
                    value, MAX_ALLOWED_HEARTBEATS),
            })
    for m in RECDEPTH_ANY.finditer(code):
        value = int(m.group(1))
        options.append({"option": "maxRecDepth", "value": value})
        if value > MAX_ALLOWED_RECDEPTH:
            findings.append({
                "kind": "EXCESSIVE_RECDEPTH",
                "detail": "maxRecDepth {} exceeds the agreed ceiling {}".format(
                    value, MAX_ALLOWED_RECDEPTH),
            })

    return {
        "file": str(path).replace("\\", "/"),
        "findings": findings,
        "declared_axioms": declared_axioms,
        "options": options,
    }


def parse_axiom_output(lines: List[str]) -> Dict[str, List[str]]:
    """Turn ``#print axioms`` output into {theorem: [axiom, ...]}.

    Recognizes both forms Lean emits: a dependency list, and the statement that
    a declaration depends on no axioms.
    """
    result: Dict[str, List[str]] = {}
    for line in lines:
        line = line.strip()
        m = re.match(r"^'([^']+)'\s+depends on axioms:\s*\[(.*)\]\s*$", line)
        if m:
            name = m.group(1)
            inner = m.group(2).strip()
            axioms = [a.strip() for a in inner.split(",") if a.strip()] if inner else []
            result[name] = axioms
            continue
        m = re.match(r"^'([^']+)'\s+does not depend on any axioms\s*$", line)
        if m:
            result[m.group(1)] = []
    return result


def audit_axioms(
    axiom_map: Dict[str, List[str]],
    expected_theorems: List[str],
    allowlist: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Check each target theorem's axiom closure against the allowlist."""
    allowed = set(allowlist or DEFAULT_AXIOM_ALLOWLIST)
    violations: List[Dict[str, object]] = []
    per_theorem: Dict[str, object] = {}

    for thm in expected_theorems:
        # Lean prints fully qualified names; accept a suffix match on the
        # namespace so the caller can pass either form.
        key = None
        if thm in axiom_map:
            key = thm
        else:
            for candidate in axiom_map:
                if candidate == thm or candidate.endswith("." + thm):
                    key = candidate
                    break
        if key is None:
            violations.append({
                "kind": "AXIOM_OUTPUT_MISSING",
                "theorem": thm,
                "detail": (
                    "no #print axioms output for this theorem; the audit could "
                    "not establish its axiom dependencies"
                ),
            })
            per_theorem[thm] = {"axioms": None, "status": "UNKNOWN"}
            continue

        axioms = axiom_map[key]
        fatal = [a for a in axioms if a in FATAL_AXIOMS]
        unapproved = [a for a in axioms if a not in allowed and a not in FATAL_AXIOMS]

        status = "CLEAN"
        if fatal:
            status = "SORRY_DEPENDENCY"
            violations.append({
                "kind": "SORRY_AXIOM",
                "theorem": key,
                "axioms": fatal,
                "detail": (
                    "the theorem depends on sorryAx, so some lemma in its "
                    "transitive closure is unproved. The file still compiles and "
                    "exits 0; this is the gap an exit code cannot see."
                ),
            })
        if unapproved:
            status = "UNAPPROVED_AXIOM" if status == "CLEAN" else status
            violations.append({
                "kind": "UNAPPROVED_AXIOM",
                "theorem": key,
                "axioms": unapproved,
                "detail": "axioms outside the approved allowlist {}".format(sorted(allowed)),
            })

        per_theorem[thm] = {"resolved_name": key, "axioms": axioms, "status": status}

    return {
        "allowlist": sorted(allowed),
        "per_theorem": per_theorem,
        "violations": violations,
        "complete": not any(v["kind"] == "AXIOM_OUTPUT_MISSING" for v in violations),
    }


def audit_typecheck(audit_result: Dict[str, object], expected_statements: List[str]) -> Dict[str, object]:
    """Confirm VerificationAudit.lean typechecked each proof against its statement.

    The audit file contains one ``example : <stmt> := <thm>`` per claim. If any
    proof proves a different proposition, that line fails to elaborate, so a
    clean compile of this file is the type-level statement lock.
    """
    violations: List[Dict[str, object]] = []
    if audit_result.get("timed_out"):
        violations.append({
            "kind": "TYPECHECK_INCOMPLETE",
            "detail": "VerificationAudit.lean timed out; the type lock was not established",
        })
    elif audit_result.get("has_error"):
        violations.append({
            "kind": "TYPECHECK_FAILED",
            "detail": "VerificationAudit.lean has elaboration errors",
            "messages": audit_result.get("messages", [])[:5],
        })
    elif audit_result.get("has_sorry"):
        violations.append({
            "kind": "TYPECHECK_USES_SORRY",
            "detail": "VerificationAudit.lean itself contains a proof gap",
        })

    axiom_map = parse_axiom_output(audit_result.get("axiom_lines", []))
    checked = sorted(axiom_map.keys())
    if not expected_statements:
        violations.append({
            "kind": "NO_APPROVED_STATEMENTS",
            "detail": "the lock records no approved statement to check against",
        })

    return {
        "verdict": "TYPE_LOCK_OK" if not violations else "TYPE_LOCK_FAILED",
        "violations": violations,
        "theorems_with_axiom_output": checked,
    }


def run_full_audit(
    workspace: Path,
    lean_root: Path,
    compile_results: Dict[str, Dict[str, object]],
    audit_file_result: Dict[str, object],
    lock_verdict: Dict[str, object],
    target_theorems: List[str],
    expected_statements: List[str],
    allowlist: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Combine every check into one status. This function decides VERIFIED.

    `compile_results` maps a file label to a runner result dict.
    """
    blocking: List[Dict[str, object]] = []
    warnings: List[Dict[str, object]] = []

    # --- check 1: elaboration -----------------------------------------
    compile_summary = {}
    for label, res in compile_results.items():
        compile_summary[label] = {
            "ok": res.get("ok"),
            "error_class": res.get("error_class"),
            "exit_code": res.get("exit_code"),
            "timed_out": res.get("timed_out"),
            "lean_seconds": res.get("lean_seconds"),
        }
        if res.get("timed_out"):
            blocking.append({"check": "elaboration", "kind": "TIMEOUT", "file": label})
        elif res.get("has_error"):
            blocking.append({
                "check": "elaboration", "kind": "COMPILE_ERROR", "file": label,
                "error_class": res.get("error_class"),
                "messages": res.get("messages", [])[:3],
            })
        elif res.get("has_sorry"):
            blocking.append({
                "check": "elaboration", "kind": "SORRY_WARNING", "file": label,
                "detail": "compiled with exit 0 but a declaration uses sorry",
            })

    # --- check 2: statement lock --------------------------------------
    if lock_verdict.get("verdict") == "STATEMENT_LOCK_VIOLATION":
        for v in lock_verdict.get("violations", []):
            blocking.append(dict(v, check="statement_lock"))
    elif lock_verdict.get("verdict") == "NO_LOCK":
        blocking.append({
            "check": "statement_lock", "kind": "MISSING_LOCK",
            "detail": "no approved statement lock; formalization approval is a precondition",
        })

    # --- check 3: type lock -------------------------------------------
    type_lock = audit_typecheck(audit_file_result, expected_statements)
    for v in type_lock["violations"]:
        blocking.append(dict(v, check="type_lock"))

    # --- check 4: axiom closure ---------------------------------------
    axiom_map = parse_axiom_output(audit_file_result.get("axiom_lines", []))
    axioms = audit_axioms(axiom_map, target_theorems, allowlist)
    for v in axioms["violations"]:
        blocking.append(dict(v, check="axiom_closure"))
    if not axioms["complete"]:
        blocking.append({
            "check": "axiom_closure", "kind": "AUDIT_INCOMPLETE",
            "detail": "axiom dependencies could not be read for every target theorem",
        })

    # --- check 5: source scan -----------------------------------------
    scans = []
    approved_axioms = set()
    lock_approval = (lock_verdict.get("approval") or {})
    for a in lock_approval.get("approved_axioms", []) or []:
        approved_axioms.add(a)

    for rel in ["EconLean/ModelDefinitions.lean", "EconLean/ApprovedStatements.lean",
                "EconLean/Proofs.lean", "EconLean/VerificationAudit.lean"]:
        p = Path(lean_root) / rel
        if not p.is_file():
            continue
        scan = scan_source(p)
        scans.append(scan)
        for f in scan["findings"]:
            blocking.append(dict(f, check="source_scan", file=rel))
        for ax in scan["declared_axioms"]:
            if ax not in approved_axioms:
                blocking.append({
                    "check": "source_scan", "kind": "UNAPPROVED_AXIOM_DECLARATION",
                    "file": rel, "axiom": ax,
                    "detail": (
                        "a custom axiom declaration extends the trusted computing "
                        "base and was not approved in the statement lock"
                    ),
                })

    # --- check 6: the human gate ---------------------------------------
    # Step 7a's status vocabulary distinguishes "proved" from "proved against a
    # statement a human approved". Only a `human:` actor satisfies the gate, so
    # a run the agent approved for itself cannot reach VERIFIED. This is an
    # assertion by whoever invoked the lock, not something the tool can check
    # independently -- it is recorded verbatim so a reviewer can audit it.
    approver = str((lock_verdict.get("approval") or {}).get("approved_by") or "")
    human_approved = approver.startswith("human:")
    if lock_verdict.get("lock_present") and not human_approved:
        warnings.append({
            "check": "human_gate",
            "kind": "NOT_HUMAN_APPROVED",
            "approved_by": approver or "(absent)",
            "detail": (
                "the formalization was not approved by a `human:` actor, so the "
                "status is capped at FORMALIZATION_REVIEW_REQUIRED"
            ),
        })

    # --- verdict -------------------------------------------------------
    status = _status_from(blocking, compile_results, audit_file_result)
    if status == "VERIFIED" and not human_approved:
        status = "FORMALIZATION_REVIEW_REQUIRED"

    return {
        "schema_version": "1.0",
        "audited_at": _now(),
        "status": status,
        "blocking_findings": blocking,
        "warnings": warnings,
        "checks": {
            "elaboration": compile_summary,
            "statement_lock": lock_verdict,
            "type_lock": type_lock,
            "axiom_closure": axioms,
            "source_scan": scans,
        },
        "target_theorems": target_theorems,
        "approved_statements": expected_statements,
        "human_approved": human_approved,
        "approved_by": approver or None,
    }


def _status_from(
    blocking: List[Dict[str, object]],
    compile_results: Dict[str, Dict[str, object]],
    audit_file_result: Dict[str, object],
) -> str:
    """Map findings to the pipeline's status vocabulary.

    The precedence matters. A lock violation outranks a proof failure, because
    a proof of an unapproved statement is a worse finding than no proof at all.
    """
    if not blocking:
        return "VERIFIED"

    kinds = [str(b.get("kind")) for b in blocking]

    if any(k in ("LOCKED_FILE_MODIFIED", "STATEMENT_MODIFIED", "STATEMENT_REMOVED",
                 "STATEMENT_ADDED", "LOCKED_FILE_MISSING") for k in kinds):
        return "INTEGRITY_CHECK_FAILED"
    if any(k in ("SORRY_AXIOM", "UNAPPROVED_AXIOM", "UNAPPROVED_AXIOM_DECLARATION",
                 "FORBIDDEN_TOKEN", "UNBOUNDED_HEARTBEATS", "EXCESSIVE_HEARTBEATS",
                 "EXCESSIVE_RECDEPTH", "AUDIT_INCOMPLETE") for k in kinds):
        return "INTEGRITY_CHECK_FAILED"
    if any(k == "MISSING_LOCK" for k in kinds):
        return "FORMALIZATION_REVIEW_REQUIRED"
    if any(k in ("TYPECHECK_FAILED", "TYPECHECK_USES_SORRY", "TYPE_LOCK_FAILED",
                 "AXIOM_OUTPUT_MISSING", "NO_APPROVED_STATEMENTS") for k in kinds):
        return "INTEGRITY_CHECK_FAILED"
    if any(k == "TIMEOUT" for k in kinds):
        return "BUDGET_EXHAUSTED"
    if any(k in ("COMPILE_ERROR", "SORRY_WARNING", "TYPECHECK_INCOMPLETE") for k in kinds):
        return "INCOMPLETE"
    return "INTEGRITY_CHECK_FAILED"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())

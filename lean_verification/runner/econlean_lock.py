"""Statement locking: the approved proposition cannot be swapped for an easier one.

Two mechanisms, and the second is the one that actually binds.

**Hash lock (detects).** After the researcher approves a formalization, the
SHA-256 of each locked file is recorded. Any later edit to the model
definitions, the parameter domains, the approved assumptions or the target
statements changes a hash, and the post-search integrity check reports
STATEMENT LOCK VIOLATION.

**Type lock (prevents).** ``ApprovedStatements.lean`` states each target as a
``Prop``-valued definition, binders and hypotheses included::

    def P1_stmt : Prop := forall A c : Real, 0 < c -> ...

``Proofs.lean`` must then produce a term of exactly that type::

    theorem P1 : P1_stmt := by ...

and ``VerificationAudit.lean`` re-checks it with ``example : P1_stmt := P1``.
Weakening the claim -- dropping a hypothesis, fixing a parameter, turning a
``forall`` into an ``exists``, relaxing a strict inequality -- produces a
different ``Prop``, and a proof of that different ``Prop`` will not typecheck
against the locked name. The hash says the statement file was not edited; the
typecheck says the proof proves that statement and not a neighbour of it.

A hash lock alone would be weaker than it looks, because a file can be restored
to its approved bytes after a proof was built against something else. The
typecheck closes that gap.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Dict, List, Optional

SCHEMA_VERSION = "1.0"

# Files whose content defines the mathematical meaning of the claim. Editing any
# of these after approval invalidates the lock.
LOCKED_FILES = ["EconLean/ModelDefinitions.lean", "EconLean/ApprovedStatements.lean"]

# Files the proof search is allowed to change freely.
MUTABLE_FILES = ["EconLean/Proofs.lean"]

LOCK_RELPATH = Path("verification") / "lean" / "statement_lock.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _normalized_source(path: Path) -> str:
    """File text with line endings normalized, so CRLF churn is not a violation."""
    raw = Path(path).read_text(encoding="utf-8")
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def extract_statement_names(approved_file: Path) -> List[str]:
    """Find the ``*_stmt`` Prop definitions in ApprovedStatements.lean."""
    text = _normalized_source(approved_file)
    # Strip line comments so a commented-out definition is not picked up.
    text = re.sub(r"--[^\n]*", "", text)
    names = re.findall(r"^\s*(?:noncomputable\s+)?def\s+([A-Za-z_][A-Za-z0-9_']*_stmt)\s*:\s*Prop",
                       text, flags=re.MULTILINE)
    seen, out = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def extract_statement_bodies(approved_file: Path) -> Dict[str, str]:
    """Map each ``*_stmt`` name to the normalized text of its definition.

    Hashing each statement separately means the report can say which claim's
    statement changed, not merely that the file changed.
    """
    text = _normalized_source(approved_file)
    text = re.sub(r"--[^\n]*", "", text)
    bodies: Dict[str, str] = {}
    pattern = re.compile(
        r"^\s*(?:noncomputable\s+)?def\s+([A-Za-z_][A-Za-z0-9_']*_stmt)\s*:\s*Prop\s*:=",
        flags=re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end]
        # Trim a trailing `end <namespace>` that belongs to the file, not the claim.
        body = re.sub(r"\bend\s+[A-Za-z_][A-Za-z0-9_.']*\s*$", "", body.strip())
        bodies[m.group(1)] = re.sub(r"\s+", " ", body).strip()
    return bodies


def create_lock(
    workspace: Path,
    lean_root: Path,
    claim_ids: List[str],
    approval: Dict[str, object],
    env_info: Dict[str, object],
    extra_locked: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Record the lock after the researcher approves the formalization.

    `approval` must carry the researcher's decision verbatim: who approved,
    when, and the text of the response. A lock with no approval record is not
    a lock, so this refuses to write one.
    """
    lean_root = Path(lean_root)
    if not approval.get("approved_by") or not approval.get("response"):
        raise ValueError(
            "a statement lock requires an approval record with 'approved_by' and "
            "'response' (the researcher's verbatim answer at the FORMALIZATION "
            "APPROVAL checkpoint)"
        )

    locked = list(LOCKED_FILES) + list(extra_locked or [])
    files: Dict[str, object] = {}
    for rel in locked:
        p = lean_root / rel
        if not p.is_file():
            raise FileNotFoundError("cannot lock a file that does not exist: {}".format(p))
        norm = _normalized_source(p)
        files[rel] = {
            "sha256": sha256_file(p),
            "sha256_normalized": sha256_text(norm),
            "bytes": p.stat().st_size,
            "lines": norm.count("\n") + 1,
        }

    approved_path = lean_root / "EconLean" / "ApprovedStatements.lean"
    statement_names = extract_statement_names(approved_path)
    bodies = extract_statement_bodies(approved_path)
    statements = {
        name: {
            "statement_sha256": sha256_text(bodies.get(name, "")),
            "statement_normalized": bodies.get(name, ""),
        }
        for name in statement_names
    }

    lock = {
        "schema_version": SCHEMA_VERSION,
        "created_at": _now(),
        "workspace": str(workspace).replace("\\", "/"),
        "lean_root": str(lean_root).replace("\\", "/"),
        "claim_ids": list(claim_ids),
        "locked_files": files,
        "mutable_files": list(MUTABLE_FILES),
        "approved_statements": statements,
        "approval": dict(approval),
        "environment": {
            "toolchain": env_info.get("toolchain"),
            "lean_version": env_info.get("lean_version"),
            "mathlib_rev": env_info.get("mathlib_rev"),
        },
        "history": [],
    }

    path = Path(workspace) / LOCK_RELPATH
    if path.is_file():
        # Re-locking after an approved revision keeps the prior lock as history.
        with path.open("r", encoding="utf-8") as fh:
            previous = json.load(fh)
        history = previous.pop("history", [])
        history.append({"superseded_at": _now(), "lock": previous})
        lock["history"] = history

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(lock, fh, indent=2)
        fh.write("\n")
    return lock


def load_lock(workspace: Path) -> Optional[Dict[str, object]]:
    path = Path(workspace) / LOCK_RELPATH
    if not path.is_file():
        return None
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def verify_lock(workspace: Path, lean_root: Path) -> Dict[str, object]:
    """Re-check every locked file and every approved statement.

    Returns a verdict dict. ``violations`` non-empty means the run may not be
    reported as VERIFIED, whatever Lean said about the proof.
    """
    lock = load_lock(workspace)
    if lock is None:
        return {
            "lock_present": False,
            "verdict": "NO_LOCK",
            "violations": [
                {
                    "kind": "MISSING_LOCK",
                    "detail": "no statement_lock.json; the formalization was never approved",
                }
            ],
        }

    lean_root = Path(lean_root)
    violations: List[Dict[str, object]] = []

    for rel, recorded in lock.get("locked_files", {}).items():
        p = lean_root / rel
        if not p.is_file():
            violations.append({"kind": "LOCKED_FILE_MISSING", "file": rel, "detail": str(p)})
            continue
        current = sha256_text(_normalized_source(p))
        expected = recorded.get("sha256_normalized")
        if current != expected:
            violations.append(
                {
                    "kind": "LOCKED_FILE_MODIFIED",
                    "file": rel,
                    "expected_sha256": expected,
                    "actual_sha256": current,
                    "detail": (
                        "This file carries the approved model definitions or the "
                        "approved statements. Editing it after approval replaces the "
                        "proposition that was reviewed."
                    ),
                }
            )

    approved_path = lean_root / "EconLean" / "ApprovedStatements.lean"
    if approved_path.is_file():
        bodies = extract_statement_bodies(approved_path)
        recorded_statements = lock.get("approved_statements", {})
        for name, rec in recorded_statements.items():
            if name not in bodies:
                violations.append(
                    {"kind": "STATEMENT_REMOVED", "statement": name,
                     "detail": "approved statement no longer present"}
                )
                continue
            if sha256_text(bodies[name]) != rec.get("statement_sha256"):
                violations.append(
                    {
                        "kind": "STATEMENT_MODIFIED",
                        "statement": name,
                        "approved": rec.get("statement_normalized"),
                        "current": bodies[name],
                    }
                )
        for name in bodies:
            if name not in recorded_statements:
                violations.append(
                    {"kind": "STATEMENT_ADDED", "statement": name,
                     "detail": "a statement not present at approval time"}
                )

    env_note = None
    if lock.get("environment", {}).get("mathlib_rev"):
        env_note = lock["environment"]["mathlib_rev"]

    return {
        "lock_present": True,
        "verdict": "LOCK_INTACT" if not violations else "STATEMENT_LOCK_VIOLATION",
        "violations": violations,
        "claim_ids": lock.get("claim_ids", []),
        "approved_statements": list(lock.get("approved_statements", {}).keys()),
        "approval": lock.get("approval"),
        "locked_mathlib_rev": env_note,
        "locked_at": lock.get("created_at"),
    }


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())

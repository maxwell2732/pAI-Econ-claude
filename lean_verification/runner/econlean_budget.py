"""Persistent proof-search budget for Step 7a.

The budget lives in a file inside the workspace, not in the agent's context.
Restarting the agent, resuming the pipeline, or spawning a subagent therefore
does not reset it: every counter is monotonically increasing and is written to
disk before the Lean subprocess starts.

What is enforced here is enforced in code:

  * attempts per claim
  * wall-clock seconds spent inside Lean
  * wall-clock seconds spent on the whole of Step 7a, excluding time spent
    waiting for a human
  * consecutive repeats of the same normalized error signature
  * automatic restarts after exhaustion -- zero, always

What is NOT enforced here, and is stated so in the report rather than implied:
Claude Code cannot interrupt its own token generation. The budget is checked
before every Lean call and before every proof edit, so an exhausted budget stops
the loop at the next checkpoint rather than mid-sentence.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Dict, List, Optional

SCHEMA_VERSION = "1.0"

DEFAULT_LIMITS = {
    "max_claims_per_step": 1,
    "max_attempts_per_claim": 5,
    "lean_wall_clock_timeout_seconds": 120,
    "mathlib_search_budget_seconds": 120,
    "step_total_budget_seconds": 600,
    "max_consecutive_identical_errors": 2,
    "max_auto_restarts": 0,
}

TERMINAL_REASONS = {
    "ATTEMPTS_EXHAUSTED",
    "STEP_TIME_EXHAUSTED",
    "NO_PROGRESS",
    "RESTART_REFUSED",
}


class BudgetExhausted(Exception):
    """Raised when a budget check refuses to authorize further work."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail


def normalize_error(text: str) -> str:
    """Collapse a Lean diagnostic to a comparable signature.

    Line and column numbers, absolute paths, metavariable indices and
    whitespace all vary between attempts that are substantively identical.
    Stripping them is what lets no-progress detection notice that an attempt
    failed the same way twice.
    """
    if not text:
        return ""
    s = text
    s = re.sub(r"[A-Za-z]:[\\/][^\s:]*", "<path>", s)
    s = re.sub(r"\d+:\d+", "<pos>", s)
    s = re.sub(r"\?m\.\d+", "?m", s)
    s = re.sub(r"\?[a-zA-Z_][a-zA-Z0-9_]*\.\d+", "?v", s)
    s = re.sub(r"\b\d+\b", "<n>", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def error_signature(error_class: str, messages: List[str]) -> str:
    """A stable hash over the error class and its normalized messages."""
    payload = error_class + "||" + "||".join(normalize_error(m) for m in sorted(messages))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class Budget:
    """The on-disk budget ledger for one workspace."""

    def __init__(self, path: Path, data: Dict[str, object]):
        self.path = path
        self.data = data

    # ---- construction -------------------------------------------------

    @classmethod
    def load_or_create(cls, workspace: Path, limits: Optional[Dict[str, int]] = None) -> "Budget":
        path = Path(workspace) / "verification" / "lean" / "lean_budget.json"
        if path.is_file():
            with path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            # A later invocation may raise limits only through set_limits(),
            # which records who raised them. Loading never silently rewrites.
            return cls(path, data)

        path.parent.mkdir(parents=True, exist_ok=True)
        merged = dict(DEFAULT_LIMITS)
        if limits:
            merged.update({k: v for k, v in limits.items() if k in DEFAULT_LIMITS})
        data = {
            "schema_version": SCHEMA_VERSION,
            "workspace": str(workspace).replace("\\", "/"),
            "created_at": _now(),
            "limits": merged,
            "limit_changes": [],
            "consumed": {
                "claims_started": 0,
                "lean_invocations": 0,
                "lean_seconds": 0.0,
                "agent_seconds": 0.0,
                "step_seconds": 0.0,
                "auto_restarts": 0,
            },
            "claims": {},
            "step_clock": {"accumulated_seconds": 0.0, "running_since": None},
            "terminated": False,
            "termination_reason": None,
            "termination_at": None,
        }
        obj = cls(path, data)
        obj.save()
        return obj

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".json.tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=2)
            fh.write("\n")
        tmp.replace(self.path)

    # ---- limits -------------------------------------------------------

    @property
    def limits(self) -> Dict[str, int]:
        return self.data["limits"]

    def set_limits(self, new_limits: Dict[str, int], authorized_by: str, reason: str) -> None:
        """Raise or lower a limit, recording who authorized it.

        Budget increases are the researcher's decision. Recording the
        authorization is what distinguishes an approved extension from an
        agent quietly giving itself more room.
        """
        applied = {}
        for key, value in new_limits.items():
            if key not in DEFAULT_LIMITS:
                raise ValueError("unknown budget key: {}".format(key))
            applied[key] = {"from": self.limits.get(key), "to": value}
            self.limits[key] = value
        self.data["limit_changes"].append(
            {
                "at": _now(),
                "authorized_by": authorized_by,
                "reason": reason,
                "applied": applied,
            }
        )
        # An explicit extension clears a prior termination so the researcher's
        # decision takes effect; it does not erase the record of it.
        if self.data.get("terminated"):
            self.data["terminated"] = False
            self.data["termination_reason"] = None
        self.save()

    # ---- the step clock ----------------------------------------------

    def start_step_clock(self) -> None:
        """Start counting Step 7a wall-clock time."""
        clock = self.data["step_clock"]
        if clock.get("running_since") is None:
            clock["running_since"] = time.time()
            self.save()

    def pause_step_clock(self) -> None:
        """Stop the clock while waiting for a human.

        Human approval time is excluded from the Step 7a budget by design:
        a researcher thinking about a formalization audit is not the runaway
        behaviour the budget exists to stop.
        """
        clock = self.data["step_clock"]
        started = clock.get("running_since")
        if started is not None:
            clock["accumulated_seconds"] = float(clock["accumulated_seconds"]) + (
                time.time() - float(started)
            )
            clock["running_since"] = None
            self.data["consumed"]["step_seconds"] = clock["accumulated_seconds"]
            self.save()

    def step_seconds_used(self) -> float:
        clock = self.data["step_clock"]
        used = float(clock["accumulated_seconds"])
        started = clock.get("running_since")
        if started is not None:
            used += time.time() - float(started)
        return used

    # ---- per-claim state ---------------------------------------------

    def claim(self, claim_id: str) -> Dict[str, object]:
        claims = self.data["claims"]
        if claim_id not in claims:
            claims[claim_id] = {
                "attempts": 0,
                "lean_seconds": 0.0,
                "error_signatures": [],
                "consecutive_identical": 0,
                "last_signature": None,
                "resolved": False,
                "terminated": False,
                "termination_reason": None,
            }
            self.data["consumed"]["claims_started"] = len(claims)
        return claims[claim_id]

    # ---- the gate every Lean call passes through ---------------------

    def authorize_attempt(self, claim_id: str) -> Dict[str, object]:
        """Refuse or authorize one more proof attempt on `claim_id`.

        Raises BudgetExhausted. Callers must not catch it and retry; the
        exhaustion path is to write VERIFICATION INCOMPLETE and stop.
        """
        if self.data.get("terminated"):
            raise BudgetExhausted(
                self.data.get("termination_reason") or "TERMINATED",
                "Step 7a was already terminated. Only an explicit researcher "
                "budget extension restarts it.",
            )

        if len(self.data["claims"]) >= int(self.limits["max_claims_per_step"]) and (
            claim_id not in self.data["claims"]
        ):
            raise BudgetExhausted(
                "CLAIM_LIMIT_REACHED",
                "Step 7a is budgeted for {} claim(s); {} already started.".format(
                    self.limits["max_claims_per_step"], len(self.data["claims"])
                ),
            )

        step_used = self.step_seconds_used()
        step_limit = float(self.limits["step_total_budget_seconds"])
        if step_used >= step_limit:
            self._terminate("STEP_TIME_EXHAUSTED")
            raise BudgetExhausted(
                "STEP_TIME_EXHAUSTED",
                "Step 7a has used {:.1f}s of its {:.0f}s budget.".format(step_used, step_limit),
            )

        claim = self.claim(claim_id)
        if claim.get("terminated"):
            raise BudgetExhausted(
                claim.get("termination_reason") or "CLAIM_TERMINATED",
                "This claim's search already ended.",
            )

        max_attempts = int(self.limits["max_attempts_per_claim"])
        if int(claim["attempts"]) >= max_attempts:
            self._terminate_claim(claim_id, "ATTEMPTS_EXHAUSTED")
            raise BudgetExhausted(
                "ATTEMPTS_EXHAUSTED",
                "{} has used all {} attempts.".format(claim_id, max_attempts),
            )

        max_identical = int(self.limits["max_consecutive_identical_errors"])
        if int(claim["consecutive_identical"]) >= max_identical:
            self._terminate_claim(claim_id, "NO_PROGRESS")
            raise BudgetExhausted(
                "NO_PROGRESS",
                "{} failed {} times with the same error signature ({}). "
                "Repeating a failed tactic is not progress.".format(
                    claim_id, claim["consecutive_identical"], claim["last_signature"]
                ),
            )

        remaining_step = step_limit - step_used
        timeout = min(
            float(self.limits["lean_wall_clock_timeout_seconds"]),
            max(5.0, remaining_step),
        )
        claim["attempts"] = int(claim["attempts"]) + 1
        self.data["consumed"]["lean_invocations"] = (
            int(self.data["consumed"]["lean_invocations"]) + 1
        )
        self.save()
        return {
            "attempt_id": "{}-{:02d}".format(claim_id, int(claim["attempts"])),
            "attempt_number": int(claim["attempts"]),
            "attempts_remaining": max_attempts - int(claim["attempts"]),
            "lean_timeout_seconds": timeout,
            "step_seconds_remaining": remaining_step,
        }

    def record_result(
        self,
        claim_id: str,
        lean_seconds: float,
        error_class: str,
        messages: List[str],
        resolved: bool,
    ) -> Dict[str, object]:
        """Record one attempt's outcome and update no-progress tracking."""
        claim = self.claim(claim_id)
        claim["lean_seconds"] = float(claim["lean_seconds"]) + float(lean_seconds)
        self.data["consumed"]["lean_seconds"] = (
            float(self.data["consumed"]["lean_seconds"]) + float(lean_seconds)
        )

        if resolved:
            claim["resolved"] = True
            claim["consecutive_identical"] = 0
            claim["last_signature"] = None
            self.save()
            return {"no_progress": False, "signature": None}

        signature = error_signature(error_class, messages)
        if signature == claim.get("last_signature"):
            claim["consecutive_identical"] = int(claim["consecutive_identical"]) + 1
        else:
            claim["consecutive_identical"] = 1
        claim["last_signature"] = signature
        claim["error_signatures"].append(
            {"attempt": int(claim["attempts"]), "class": error_class, "signature": signature}
        )

        no_progress = int(claim["consecutive_identical"]) >= int(
            self.limits["max_consecutive_identical_errors"]
        )
        if no_progress:
            self._terminate_claim(claim_id, "NO_PROGRESS")
        self.save()
        return {"no_progress": no_progress, "signature": signature}

    def record_agent_seconds(self, seconds: float) -> None:
        """Account time spent by the model writing proofs, apart from Lean time."""
        self.data["consumed"]["agent_seconds"] = (
            float(self.data["consumed"]["agent_seconds"]) + float(seconds)
        )
        self.save()

    def _terminate_claim(self, claim_id: str, reason: str) -> None:
        claim = self.claim(claim_id)
        claim["terminated"] = True
        claim["termination_reason"] = reason
        self.save()

    def _terminate(self, reason: str) -> None:
        self.data["terminated"] = True
        self.data["termination_reason"] = reason
        self.data["termination_at"] = _now()
        self.save()

    # ---- reporting ----------------------------------------------------

    def snapshot(self) -> Dict[str, object]:
        return {
            "limits": dict(self.limits),
            "consumed": dict(self.data["consumed"]),
            "step_seconds_used": round(self.step_seconds_used(), 2),
            "step_seconds_remaining": round(
                max(
                    0.0,
                    float(self.limits["step_total_budget_seconds"]) - self.step_seconds_used(),
                ),
                2,
            ),
            "terminated": bool(self.data.get("terminated")),
            "termination_reason": self.data.get("termination_reason"),
            "claims": {
                cid: {
                    "attempts": c["attempts"],
                    "attempts_remaining": max(
                        0, int(self.limits["max_attempts_per_claim"]) - int(c["attempts"])
                    ),
                    "lean_seconds": round(float(c["lean_seconds"]), 2),
                    "consecutive_identical": c["consecutive_identical"],
                    "resolved": c["resolved"],
                    "terminated": c["terminated"],
                    "termination_reason": c["termination_reason"],
                }
                for cid, c in self.data["claims"].items()
            },
        }


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())

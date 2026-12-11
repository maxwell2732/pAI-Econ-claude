# Stage 7a — Formal Verification (Lean) — OPTIONAL, USER-CONTROLLED

**Runs after Stage 7 + Gate 4. Never runs by default.**

```
Stage 7: Proof Sketch
    ↓  Gate 4
Stage 7a: Formal Verification (Lean, optional)     ← this file
    ↓
Stage 7b: Numerical Simulation (optional)
    ↓
Stage 8: Counterexample Finder
```

---

## 0. What this stage is for, and what it cannot do

Lean checks one thing with a determinism nothing else in this pipeline has:
**does a proof of this exact statement exist?** The kernel does not accept a
plausible argument, does not skip a case, and does not forget a hypothesis.

What it cannot do matters as much.

| Lean can establish | Lean cannot establish |
|---|---|
| the formal statement follows from the formal assumptions | that the formal statement says what the paper's proposition says |
| every case is covered, every hypothesis used is declared | that the assumptions are economically reasonable |
| no proof gap, no hidden axiom | that the model is the right model |
| whether `strictly` is earned or only asserted | whether the result is interesting or novel |

The gap in the right column is why Stage 7a has a human approval gate before any
proof search, and why `VERIFIED` is defined against *the approved formal
statement* rather than against the paper.

**A proposition Lean cannot prove is not thereby false.** `BUDGET_EXHAUSTED` and
`INCOMPLETE` are ordinary outcomes. The unacceptable outcomes are a false
`VERIFIED` and an unbounded proof-repair loop.

---

## 1. Entry: HiL-7a

Present this and wait. Do not run `lean_verify.py`, write Lean, or choose a
proposition before the researcher answers.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  HiL-7a | Formal Verification Decision (Stage 7a — optional)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Would you like to formally verify a mathematical proposition in Lean?

Lean checks, deterministically, whether a proof of an exactly stated
proposition exists. It is well suited to:
  1. comparative statics;
  2. existence or uniqueness of an optimum;
  3. parameter thresholds;
  4. concavity, convexity, monotonicity;
  5. inequalities and equilibrium conditions;
  6. welfare orderings;
  7. a "strictly" that may only be weakly true.

It is NOT suited to formalizing a whole paper or a full dynamic programme.

Please choose:
  1. SKIP           — record NOT_ATTEMPTED and continue to Stage 7b / Stage 8.
  2. MAIN           — verify the single most important tractable proposition.
  3. SELECT <IDs>   — verify the propositions you name.

Current budget (adjustable): 1 claim, 5 attempts, 120 s per Lean call,
600 s total for the stage.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

On SKIP, record it and go on:

```bash
python lean_verification/runner/lean_verify.py skip   --workspace Exploration/Project_NNN_<Abbrev>   --declined-by "human:<name>" --reason "<their reason>"
```

A skipped stage and a stage that silently failed to run look identical to a
later agent unless the status file exists. Create no other Lean artifact.

**Before anything else, run the environment check once:**

```bash
python lean_verification/runner/lean_verify.py env-check
```

`ENVIRONMENT_UNAVAILABLE` ends the stage: record the status, tell the
researcher what the `remedy` field says, and continue to Stage 7b / Stage 8.
**Never enter proof repair because of an environment problem.** Environment
initialization and proof search are separate activities and this is the seam.

---

## 2. Stage 7a.1 — Formalization

Read, and formalize from, the approved artifacts only:
`model_primitives.md`, `assumption_audit.md`, `candidate_propositions.md`,
`proof_sketches.md`, plus the parameter domains and equilibrium definitions.

Scaffold the workspace:

```bash
python lean_verification/runner/lean_verify.py init --workspace Exploration/Project_NNN_<Abbrev>
```

Four files appear under `<workspace>/lean_proofs/EconLean/`:

| File | Holds | Mutable during search? |
|---|---|---|
| `ModelDefinitions.lean` | primitives, parameter domains, equilibrium definitions | **No** — locked |
| `ApprovedStatements.lean` | one `*_stmt : Prop` per target | **No** — locked |
| `Proofs.lean` | proofs and auxiliary lemmas | Yes |
| `VerificationAudit.lean` | type lock and `#print axioms` | Only to add a target's two lines |

### Choosing the target

Default to **one** proposition: the most important one that is tractable.
Prefer a CORE claim. In `empirical-companion` mode, prefer the claim mapped to a
core empirical hypothesis in `empirical_theory_map.md`.

Where the full proposition is out of reach, a sub-proposition with real economic
content is acceptable **only with its scope stated**. Verifying a
sub-proposition and reporting the proposition as verified is a false
`VERIFIED`; it is the specific failure this stage exists to prevent.

### State every target as a `Prop`

```lean
def P1_stmt : Prop := ∀ A c : ℝ, Admissible A c → ∀ e : ℝ, payoff A c e ≤ payoff A c (effortStar A c)
```

and prove `theorem P1 : P1_stmt`. The naming convention is load-bearing:
`P1_stmt` is proved by `P1`, and the audit derives target theorem names that
way. This makes statement substitution a **type error** rather than something a
reviewer has to notice.

### Two Lean traps

**`autoImplicit`.** Outside a Lake library it defaults on, and then an
undefined name silently becomes a universally quantified variable: `ℝ` becomes
"some type", and the theorem is no longer about the reals. Every template sets
`autoImplicit false` and the runner forces it on the command line. Do not remove it.

**Narrow imports.** `import Mathlib` costs about 35 s per invocation; a targeted
set costs about 15 s. Every attempt pays it.

---

## 3. Stage 7a.2 — Formalization audit and human approval ★ HARD STOP

Write `outputs/formalization_audit.md` before any proof search. It carries a
correspondence table:

| Original mathematical object | Lean formalization | Equivalent? | Notes |
|---|---|---|---|
| model variable | Lean definition | | |
| parameter range | Lean hypothesis | | |
| economic assumption | Lean hypothesis | | |
| equilibrium definition | Lean definition | | |
| proposition to prove | Lean theorem statement | | |

and answers every one of these in writing:

- Is any parameter domain from the original missing?
- Is any assumption introduced that the paper does not make?
- Was a strict inequality weakened, or a weak one strengthened?
- Was a universal claim turned into an existential?
- Was a general claim narrowed to a special parameter case?
- Is any mathematical definition inconsistent with its economic meaning?
- Is the conclusion among the hypotheses, directly or by implication?
- Can the hypotheses be satisfied simultaneously? **Give a witness.**
- Is the statement vacuously true because its premises cannot be met?

The satisfiability witness is not optional. A statement with unsatisfiable
hypotheses is provable in Lean and says nothing, and it is the cheapest way for
this stage to produce a meaningless `VERIFIED`.

Then present:

```
FORMALIZATION APPROVAL

Claim:   <ID> — <one line>
Targets: <the *_stmt names>
Scope:   <what is covered; what is assumed rather than proved>

[APPROVE]                 lock the definitions and statements, begin proof search
[REVISE FORMALIZATION]    change the Lean statements before locking
[SKIP LEAN VERIFICATION]  record NOT_ATTEMPTED and continue
```

**Wait for the researcher.** Do not approve on their behalf, and do not infer
approval from an earlier "go ahead". On APPROVE, record the lock with their
verbatim answer:

```bash
python lean_verification/runner/lean_verify.py lock \
  --workspace Exploration/Project_NNN_<Abbrev> \
  --approved-by "human:<name>" \
  --response "<their verbatim answer>" \
  --claim-id P_C5 \
  --scope-note "<what this does and does not cover>"
```

`--approved-by` must begin with `human:` for a real approval. An approval
recorded under any other actor caps the final status at
`FORMALIZATION_REVIEW_REQUIRED`, whatever Lean reports. Recording a human
approval that did not happen is falsifying the evidence the whole stage rests on.

---

## 4. Stage 7a.3 — Bounded proof search

### Mathlib-first

```
understand the goal
  → search Mathlib for the definition, theorem or lemma
  → try the existing result and the standard tactics
  → decompose into the fewest necessary auxiliary lemmas
  → construct a new proof only where one is genuinely needed
```

Mathlib carries the mathematics economic theory runs on: ordered fields, real
analysis, inequalities, monotonicity, convexity, derivatives, optimization,
continuity, compactness, fixed points. Proving `(1-δ)^k ≤ 1` from scratch is a
waste of a budget that `pow_le_one₀` closes.

Tactics available here: `exact?`, `apply?`, `simp?`, `rw?`, `hint`, `aesop`,
`simp`, `norm_num`, `ring`, `ring_nf`, `linarith`, `nlinarith`, `positivity`,
`field_simp`, `omega`, `gcongr`.

> **Never write a Mathlib lemma name from memory.** Confirm it exists in *this*
> installation first, with `#check @name` or `exact?`. Two reasons, both real:
> names carry version-specific decorations (`pow_le_one₀`, not `pow_le_one`),
> and `@[to_additive]`-generated names such as `Finset.sum_range_succ'` do not
> appear anywhere in the Mathlib source, so grep will not find them. A guessed
> name costs an attempt and returns `UNKNOWN_IDENTIFIER`.

Record in the search log: the goal, the candidates found, the Mathlib lemma
adopted, whether Mathlib already had an equivalent result, and why each
auxiliary lemma was necessary.

### Each attempt

```bash
python lean_verification/runner/lean_verify.py attempt \
  --workspace Exploration/Project_NNN_<Abbrev> \
  --claim-id P_C5 \
  --strategy "one line on what this attempt changed" \
  --mathlib-lemma pow_le_one₀ --mathlib-lemma Finset.sum_range_add
```

This is the **only** sanctioned route to Lean. It checks the budget before
spawning the process and increments a counter on disk, so the limit survives an
agent restart. Calling `lean` or `lake` directly bypasses the budget and is
prohibited.

Only `Proofs.lean` may change, plus the two audit lines per target. Editing a
locked file during search is a `STATEMENT LOCK VIOLATION`.

### Error classification — a different repair per class

| Class | Repair |
|---|---|
| `SYNTAX_ERROR` | fix the syntax; do not change strategy on a parse error |
| `UNKNOWN_IDENTIFIER` | find the real Mathlib name; never re-guess |
| `TYPE_MISMATCH` | check types and definitions; often a coercion or the wrong object |
| `UNSOLVED_GOALS` | search Mathlib for the remaining goal before proving it |
| `TACTIC_FAILED` | check the goal is what you think, then look for the closing lemma |
| `PROOF_GAP` | a declaration uses `sorry`; the proof is unfinished |
| `MAX_HEARTBEATS` | simplify or split; `maxHeartbeats 0` is rejected by the audit |
| `MAX_RECURSION` | reduce recursion, or raise `maxRecDepth` within the ceiling |
| `LOCKED_FILE_ERROR` | a formalization defect. **Stop.** Go to §6 |
| `TIMEOUT` | record and stop, or try a *different* strategy within budget |
| `ENVIRONMENT_FAILURE` | record and stop. Never repair proofs |
| missing assumption | **Stop** and return to Stage 5 / Stage 6. Do not add it in Lean |
| possibly false claim | **Stop** and hand to Stage 8 |

### Budgets

| Control | Default |
|---|---|
| claims per Stage 7a | 1 |
| attempts per claim | 5 |
| wall-clock per Lean call | 120 s |
| Mathlib search budget | 120 s |
| Stage 7a total | 600 s (excludes time awaiting human approval) |
| consecutive identical errors | 2 |
| automatic restarts after exhaustion | **0** |

Keep the three clocks distinct: Lean execution time, model generation time, and
Stage 7a cumulative time. The runner records the first and third.

### Forbidden

- resubmitting a failed proof unchanged;
- cycling semantically equivalent tactic combinations on one goal;
- restarting a subagent to reset a counter;
- weakening the mathematical claim because the proof is hard;
- raising `maxHeartbeats`/`maxRecDepth` past the ceiling, or setting them to 0.

### Stopping

On exhaustion or no-progress, output `VERIFICATION INCOMPLETE` and state:
what was verified; which goals are unresolved; whether a mathematical error is
suspected; whether an extra assumption or Mathlib lemma is likely needed; where
a human should resume. **Do not start another round.** Only an explicit
researcher instruction extends the budget:

```bash
python lean_verification/runner/lean_verify.py budget --workspace <W> --extend \
  --max-attempts-per-claim 8 --authorized-by "human:<name>" --reason "<why>"
```

---

## 5. Stage 7a.4 — Independent verification

```bash
python lean_verification/runner/lean_verify.py audit --workspace Exploration/Project_NNN_<Abbrev>
```

This command, not the model's judgment, assigns the status. Six checks:

1. **Elaboration** — every file compiles with no error.
2. **Statement lock** — locked files hash to their approved values; every
   approved statement is textually unchanged.
3. **Type lock** — `example : <stmt> := <thm>` elaborates for every target.
4. **Axiom closure** — `#print axioms` returns only `propext`,
   `Classical.choice`, `Quot.sound`. `sorryAx` is fatal.
5. **Source scan** — no `sorry`, `admit`, `native_decide`, unapproved `axiom`,
   or budget option past the ceiling.
6. **Human gate** — the approval came from a `human:` actor.

> **Compilation success is not evidence.** Lean exits **0** on a file whose
> theorems rest on `sorry`; the gap is a *warning*. This was tested: a target
> theorem whose helper lemma was `sorry`, compiled in a separate module, gave
> exit code 0, no warning in the importing file, and no `sorry` token in any
> scanned file. Only the axiom closure caught it, by returning `sorryAx`. Never
> report a result on an exit code, a tactic that "succeeded", or your own
> reading of the proof.

If the axiom dependencies cannot be read or parsed, the status is
`INTEGRITY_CHECK_FAILED`. An audit that cannot complete does not pass.

What no script can check, and which stays with the researcher: whether the
assumptions are economically sensible, whether they are jointly satisfiable in
a meaningful way, and whether the formalization is faithful to the paper.

### The VS Code integration is written automatically

`audit` ends by writing the editor integration into `lean_proofs/`, for every
verdict and not only `VERIFIED` — a failed integrity check is when the InfoView
is most useful. It is never fatal: if it cannot be written, `audit` reports
`"vscode": {"status": "SKIPPED", "reason": ...}` and the verdict is unaffected.

Tell the researcher the command `audit` printed under `vscode.open_command`:

```bash
powershell -ExecutionPolicy Bypass -File <workspace>/lean_proofs/open_in_vscode.ps1
```

To regenerate without re-auditing:

```bash
python lean_verification/runner/lean_verify.py vscode --workspace Exploration/Project_NNN_<Abbrev>
```

**Why a launcher rather than "open folder".** The Step 7a workspace is
deliberately not a Lake project: it borrows a provider project's compiled
Mathlib and calls `lean` directly, so nothing here downloads or rebuilds
Mathlib. Two things then have to be supplied that Lake would otherwise supply.

- **The compiler version.** A generated `lean-toolchain` pins the provider's
  toolchain, so the extension asks elan for the compiler that built the oleans
  it is about to load. Without it elan hands over its default version and every
  olean fails to load.
- **The module search path.** With no lakefile the extension runs
  `lean --server`, which takes its search path from `LEAN_PATH` in its
  environment. vscode-lean4 0.0.244 removed the `lean4.serverEnv` setting that
  could once supply this per workspace, and the surviving
  `lean4.envPathExtensions` extends `PATH`, a different variable. So the
  environment must come from whatever process starts VS Code, which is what the
  launcher is.

The launcher re-resolves the environment on each run, rebuilds only this
workspace's own missing oleans (`build/` is git-ignored, so a fresh clone has
none), sets `LEAN_PATH` **in its own process only**, and starts a new window.
No global or user environment variable is changed, the provider project is never
written, `lake` is never invoked, and no `EconLean/*.lean` is touched, so the
statement lock cannot be disturbed.

`lean4.serverArgs` carries `-D autoImplicit=false -D relaxedAutoImplicit=false`,
the options the harness compiles with, so the editor applies the same strictness
as verification. Confirmed reaching the worker process, not merely the server.

**The limitation to pass on.** Reopening the folder from VS Code's *Recent*
list starts a process with no `LEAN_PATH`, and Mathlib then fails with
`unknown module prefix 'Mathlib'`. The generated `tasks.json` detects this on
folder open and prints the fix. Recovery is to run the launcher again, or
**Terminal → Run Task → Lean: relaunch with the Lean environment**.

Opening a file in the editor cannot change a verdict. Verdicts come only from
`audit`, which recompiles from source and re-checks the locks.

---

## 6. Statement locking, and what to do when the statement is wrong

Locked at approval, by SHA-256: `ModelDefinitions.lean`,
`ApprovedStatements.lean`, each statement body separately, the environment
(toolchain and Mathlib revision), and the approval record. Re-checked after
search. Any change ⇒

```
STATEMENT LOCK VIOLATION
```

and the run may not be reported as verified. Prior locks are kept in
`statement_lock.json → history`.

**If the proposition needs an assumption it does not have, do not add it in
Lean.** Return to Stage 5 (Assumption Audit) and Stage 6 (Proposition
Generation), revise the proposition there, re-run the formalization audit, and
take a fresh approval. A claim revised this way is a **new claim** at
`NOT VERIFIED` per `prompts/verification-record.md` transition rule 6.

---

## 7. Status vocabulary

| Status | Meaning |
|---|---|
| `VERIFIED` | human-approved formal statement proved; integrity and axiom checks passed |
| `FORMALIZATION_REVIEW_REQUIRED` | Lean proof passed; formalization not yet human-confirmed |
| `INCOMPLETE` | proof not finished |
| `BUDGET_EXHAUSTED` | attempt, time, or no-progress limit reached |
| `ASSUMPTION_REVIEW_REQUIRED` | the model's assumptions may need to change |
| `COUNTEREXAMPLE_FOUND` | a valid counterexample to the claim was found |
| `INTEGRITY_CHECK_FAILED` | lock, axiom, or other integrity check failed |
| `ENVIRONMENT_UNAVAILABLE` | Lean or Mathlib not usable |
| `NOT_ATTEMPTED` | the researcher did not select Lean verification |

**`VERIFIED` means one thing**: the approved formal statement has a Lean proof
with a clean axiom closure. It does **not** mean the economic model is correct,
the assumptions are realistic, every proposition was checked, the theory is
novel, or the model has empirical content. Say so wherever the status appears.

---

## 8. Artifacts

```
<workspace>/
├── lean_proofs/
│   ├── EconLean/{ModelDefinitions,ApprovedStatements,Proofs,VerificationAudit}.lean
│   ├── build/                              # oleans, git-ignored
│   ├── lean-toolchain                      # generated; pins the provider's toolchain
│   ├── open_in_vscode.ps1                  # generated; the supported way to open this
│   ├── EconLean.code-workspace             # generated
│   ├── README_VSCODE.md                    # generated
│   └── .vscode/{settings,tasks,extensions}.json
│       └── lean_env.generated.json         # machine-specific paths, git-ignored
├── verification/lean/
│   ├── statement_lock.json
│   ├── lean_budget.json
│   ├── lean_verification_status.json       # machine-readable; downstream reads THIS
│   └── lean_proof_search_log.jsonl         # append-only, one line per attempt
└── outputs/
    ├── formalization_audit.md
    └── lean_verification_report.md
```

`lean_verification_report.md` must carry: the target and original claim; Lean
and Mathlib versions; the formalized statements; human approval status; Mathlib
reuse; attempts and elapsed time; the Lean result; axiom dependencies; the lock
check; unresolved goals; the verification scope; and the final status.

**Downstream stages read the JSON, never the prose.** A later agent must not
decide from a natural-language report whether verification passed.

Write a `lean_verification` block into `verification_record.json` for the claim;
schema in `prompts/verification-record.md`.

---

## 9. Relation to the rest of the pipeline

**Lean did not finish.** Continue to Stage 7b and Stage 8 with the status
recorded. A `NOT VERIFIED` claim stays `NOT VERIFIED`.

**Lean verified the claim.** Stage 8 still runs. It still has to check the
propositions that were not formalized, reversals outside the stated parameter
range, whether the economic interpretation outruns the mathematics, whether the
numerical code matches the model, and real-world applicability.

**A Lean `VERIFIED` does not satisfy Gate 4 or Gate 6 by itself**, and it does
not convert a claim to `VERIFIED` in `verification_record.json`. It is strong
evidence for the Entailment Ledger — particularly L3 (strictness), L4 (sign
arithmetic), L6 (local to global) and L8 (corner coverage) — and a gate still
makes the decision.

**If Stage 7a finds a counterexample, a contradiction, or an assumption change,
the existing gates handle it.** Stage 7a being optional does not make its
findings optional. A counterexample inside the stated parameter domain is FT-3
and non-downgradable class ND-2.

**`empirical-companion` mode.** Prefer the claim mapped to a core empirical
hypothesis. Do not widen the theoretical model to make formalization easier. Do
not lower the proof standard to agree with an empirical result. A counterexample
inside the declared empirical domain still triggers its gate.

---

## 10. The reusable lemma library

`lean_verification/economic_lemmas/` holds verified, reusable economic
mathematics. Mathlib-first still applies: a lemma belongs there only if it has
clear reuse value, is fully verified, and states its conditions. Do not expand
the library to justify expanding it.

# Lean Formal Verification Harness

Optional Lean-based formal verification for Stage 7a of the
`theoretical-economics-claude-skill` pipeline. Selected mathematical
propositions are checked against human-approved formal statements. Proof search
prioritizes existing Mathlib results and operates under explicit computational
and iteration budgets. Verification status, unresolved obligations, and proof
dependencies are recorded as auditable artifacts.

Stage prompt: `prompts/07a-formal-verification.md`.

---

## Why Lean

The pipeline's recurring failure mode, documented in `CLAUDE.md`, is a claim
whose derivation is correct and whose *statement* does not follow from it.
Re-deriving a displayed equation does not catch it. Lean does: the kernel will
not accept a proof that omits a hypothesis, skips a case, or asserts `strictly`
where only `weakly` was established.

**What Lean checks:** that a proof of an exactly stated proposition exists, with
every case covered and every dependency accounted for.

**What Lean does not check:** that the formal statement says what the paper's
proposition says, that the assumptions are economically reasonable, that the
model is the right model, or that the result is interesting. That is what the
formalization audit and the human approval gate are for.

---

## Requirements

- [elan](https://github.com/leanprover/elan) on `PATH` (supplies `lean` and `lake`)
- an existing Lake project with Mathlib **already downloaded and compiled**

The harness **borrows** that project's Mathlib build. It never downloads
Mathlib, never compiles it, never writes to the provider project, and never
changes a global toolchain. It reads the provider's `LEAN_PATH` and resolves the
`lean` binary for the toolchain the provider pins — which is usually *not* the
machine default, and mixing them produces an `incompatible header` error.

## Configuration

Three discovery routes, first hit wins. No path is hardcoded.

**1. Environment variable**

```bash
export PAI_ECON_LEAN_PROJECT=/path/to/your/mathlib-project
```

**2. Config file** — copy `lean_env.example.json` to `lean_env.json`
(git-ignored) and set:

```json
{ "provider_project": "C:/Users/you/econ_proofs" }
```

**3. Auto-discovery** — common locations are scanned for a Lake project whose
Mathlib is built: `~/econ_proofs`, `~/lean_proofs`, `~/mathlib_project`,
`~/lean`, `~/LeanProject`, `~/econlean`, each also under `~/Documents`,
`~/projects`, `~/src`, plus the current directory and
`lean_verification/provider/`.

Verify:

```bash
python lean_verification/runner/lean_verify.py env-check
```

### Creating a provider project, if you have none

```bash
elan toolchain install leanprover/lean4:v4.37.0-rc2
mkdir mathlib-project && cd mathlib-project
lake +leanprover/lean4:v4.37.0-rc2 new . math
lake exe cache get      # downloads the prebuilt Mathlib; do not compile it yourself
lake build
```

Expect roughly 5–8 GB. `lake exe cache get` is the step that matters: compiling
Mathlib from source takes hours.

---

## Usage

```bash
R=lean_verification/runner/lean_verify.py
W=Exploration/Project_NNN_<Abbrev>

python $R env-check                                  # probe the environment
python $R init    --workspace $W                     # scaffold the Lean files
#   ... fill ModelDefinitions.lean and ApprovedStatements.lean,
#   ... write outputs/formalization_audit.md, obtain human approval ...
python $R lock    --workspace $W --approved-by "human:Name" --response "APPROVE" --claim-id P_C5
python $R attempt --workspace $W --claim-id P_C5 --strategy "..."   # repeat, budgeted
python $R audit   --workspace $W                     # independent verification
python $R skip    --workspace $W --declined-by "human:Name"   # record NOT_ATTEMPTED
python $R status  --workspace $W                     # machine-readable status
python $R budget  --workspace $W                     # show the budget
python $R vscode  --workspace $W                     # (re)write the VS Code integration
```

`audit` writes the VS Code integration itself, so `vscode` is only needed to
regenerate it, for instance after an elan upgrade moved the toolchain.

Exit codes: `0` success · `1` Lean/audit failure · `2` usage ·
`3` `ENVIRONMENT_UNAVAILABLE` · `4` no lock · `5` lock violation ·
`6` budget exhausted.

### Choosing what to verify

One proposition per run, the most important tractable one. Good targets:
comparative statics, existence or uniqueness of an optimum, parameter
thresholds, concavity or convexity, monotonicity, inequalities, equilibrium
conditions, welfare orderings — and above all **a `strictly` you are not sure
is earned**.

Poor targets: a whole paper, a full dynamic programme, anything needing measure
theory the model never states, and trivial algebraic identities (they verify
nothing worth the budget).

A sub-proposition is acceptable when the full claim is out of reach, **with its
scope stated**. Reporting a verified sub-proposition as a verified proposition
is the specific failure this harness exists to prevent.

### Adjusting the budget

| Control | Default | Flag |
|---|---|---|
| claims per stage | 1 | `--max-claims` |
| attempts per claim | 5 | `--max-attempts-per-claim` |
| wall-clock per Lean call | 120 s | `--lean-timeout` |
| Mathlib search budget | 120 s | `--mathlib-search-budget` |
| stage total | 600 s | `--step-budget` |
| consecutive identical errors | 2 | `--max-identical-errors` |
| automatic restarts | 0 | not adjustable |

Set at `init`/`lock`, or raise later with an authorization on the record:

```bash
python $R budget --workspace $W --extend \
  --max-attempts-per-claim 8 --authorized-by "human:Name" --reason "near a proof"
```

`--extend` without `--authorized-by` is refused. A budget increase is the
researcher's decision and is recorded as theirs.

**On timeouts:** `import Mathlib` costs about 35 s per invocation against about
15 s for targeted imports, so the 120 s default is the floor at which a
non-trivial proof can breathe. Below ~60 s even a correct proof will time out
on import alone.

---

## Statuses

| Status | Meaning |
|---|---|
| `VERIFIED` | human-approved formal statement proved; integrity and axiom checks passed |
| `FORMALIZATION_REVIEW_REQUIRED` | Lean proof passed; formalization not yet human-confirmed |
| `INCOMPLETE` | proof not finished |
| `BUDGET_EXHAUSTED` | attempt, time, or no-progress limit reached |
| `ASSUMPTION_REVIEW_REQUIRED` | the model's assumptions may need to change |
| `COUNTEREXAMPLE_FOUND` | a valid counterexample was found |
| `INTEGRITY_CHECK_FAILED` | lock, axiom, or other integrity check failed |
| `ENVIRONMENT_UNAVAILABLE` | Lean or Mathlib not usable |
| `NOT_ATTEMPTED` | the researcher did not select Lean verification |

`VERIFIED` means the approved formal statement has a Lean proof with a clean
axiom closure. It does **not** mean the economic model is correct, the
assumptions are realistic, every proposition was checked, the theory is novel,
or the model has empirical content.

**Lean failing to prove something does not make it false.** `BUDGET_EXHAUSTED`
and `INCOMPLETE` are ordinary outcomes; the pipeline continues to Stage 7b and
Stage 8 with the status recorded.

---

## Continuing without a finished verification

Nothing blocks. Record the status and go on to Stage 7b / Stage 8. The claim
keeps whatever status it had, and Stage 8 still has to check the propositions
that were never formalized, reversals outside the parameter range, and whether
the economic interpretation outruns the mathematics.

If Stage 7a *does* find a counterexample or a contradiction, the existing
quality gates handle it. Stage 7a being optional does not make its findings
optional.

---

## How the integrity guarantees work

**Statement locking, two mechanisms.** A SHA-256 lock over
`ModelDefinitions.lean`, `ApprovedStatements.lean`, each statement body, the
environment, and the approval record *detects* a post-approval edit. The type
lock *prevents* substitution: each target is a `Prop`-valued definition, the
proof must inhabit it, and `VerificationAudit.lean` re-checks with
`example : P1_stmt := P1`. Dropping a hypothesis, fixing a parameter, turning
`∀` into `∃`, or relaxing `<` to `≤` all yield a different `Prop`, so the
substituted proof does not typecheck. The hash alone would be weaker than it
looks, since a file can be restored to its approved bytes after a proof was
built against something else.

**Compilation success is not evidence.** Lean exits **0** on a file whose
theorems rest on `sorry` — the gap is only a warning. Tested here: a target
whose helper lemma was `sorry` in a separately compiled module produced exit
code 0, no warning in the importing file, and no `sorry` token in any scanned
file. Only `#print axioms` caught it, returning `sorryAx`. The audit therefore
never trusts an exit code.

**Real timeouts.** The wall-clock limit is enforced in Python, not by
`maxHeartbeats` (which bounds elaboration work, not time, and does not help if a
file hangs before elaboration). On Windows the child runs inside a Job Object
created with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, and Lean is invoked directly
rather than through `lake`. Both matter: `taskkill /F /T` on a `lake env lean`
process was observed to orphan `lean.exe` children holding ~3 GB.

**Budgets that survive a restart.** Counters live in
`verification/lean/lean_budget.json` and are incremented before the subprocess
starts. A new process, a resumed pipeline, or a fresh subagent reads the same
file. Demonstrated: three attempts across three separate Python processes
counted 1, 2, 3 and the fourth was refused.

---

## Hard constraints and soft constraints

Stated separately, because conflating them is how a harness comes to be trusted
for more than it does.

**Enforced in code (hard).**

| Constraint | Mechanism |
|---|---|
| wall-clock timeout per Lean call | Python kill + Windows Job Object |
| attempts per claim, stage time, no-progress stop | on-disk counters checked before each subprocess |
| budget survives agent restart | persisted JSON, monotonic |
| budget extension needs authorization | `--extend` refuses without `--authorized-by` |
| locked-file edits detected | SHA-256 over files and statement bodies |
| statement substitution prevented | Lean type check against the approved `Prop` |
| `sorry` / `sorryAx` / unapproved axioms rejected | `#print axioms` parsing + source scan |
| `maxHeartbeats 0` and excessive ceilings rejected | source scan |
| `autoImplicit` forced off | runner command line, every invocation |
| self-approval cannot reach `VERIFIED` | audit caps status unless the actor is `human:` |
| environment failure consumes no budget | checked before authorization |

**Agent discipline only (soft).**

| Constraint | Why it cannot be enforced here |
|---|---|
| the model stops generating when the budget is spent | Claude Code cannot interrupt its own token generation. The budget is checked before every Lean call and every proof edit, so an exhausted budget stops the loop at the next checkpoint, not mid-sentence |
| `lean`/`lake` are not called directly, bypassing the budget | a shell is a shell. The repository ships a `PreToolUse` hook that blocks direct invocation; without the hook installed this is convention |
| the formalization is faithful to the paper | no script can check it. This is what the human gate is for |
| `--approved-by "human:..."` names a real approval | an assertion by the caller, recorded verbatim for audit |
| only one proposition per run | convention, with the claim counter as a backstop |
| Mathlib-first ordering | convention; the search log makes departures visible |

---

## Layout

```
lean_verification/
├── README.md
├── lean_env.example.json         # copy to lean_env.json (git-ignored)
├── runner/
│   ├── lean_verify.py            # CLI: the only sanctioned route to Lean
│   ├── econlean_env.py           # discovery, LEAN_PATH, toolchain resolution
│   ├── econlean_runner.py        # one Lean call, hard timeout, diagnostics
│   ├── econlean_budget.py        # persistent budget, no-progress detection
│   ├── econlean_lock.py          # statement lock: create and verify
│   ├── econlean_audit.py         # integrity audit; decides the status
│   └── econlean_vscode.py        # editor integration: toolchain, LEAN_PATH, launcher
├── templates/                    # the four Lean files `init` copies
└── economic_lemmas/              # verified reusable economic mathematics
```

---

## Opening a verified workspace in VS Code

```bash
powershell -ExecutionPolicy Bypass -File <workspace>/lean_proofs/open_in_vscode.ps1
```

Generated by `audit`, so it is present as soon as Step 7a has run once. It opens
`lean_proofs/` with a working Lean + Mathlib environment, which lets the
researcher read the definitions, the approved statements, the proofs and the
`#print axioms` output in the InfoView.

A launcher is needed because the Step 7a workspace is **not** a Lake project.
It borrows the provider project's compiled Mathlib and calls `lean` directly, so
nothing in it downloads or rebuilds Mathlib. Two things then have to be supplied
that Lake would otherwise supply:

| Missing | Symptom when absent | Supplied by |
|---|---|---|
| The compiler version | every olean fails: elan hands over its default toolchain, not the one that built them | a generated `lean-toolchain` pinning the provider's toolchain |
| The module search path | `unknown module prefix 'Mathlib'` | `LEAN_PATH`, exported by the launcher into its own process and inherited by the VS Code it starts |

`LEAN_PATH` cannot be set from a workspace file: vscode-lean4 0.0.244 removed
the `lean4.serverEnv` setting, and `lean4.envPathExtensions` extends `PATH`,
which is a different variable. Hence the launcher.

**What it touches.** Inside `lean_proofs/` only: `lean-toolchain`,
`open_in_vscode.ps1`, `EconLean.code-workspace`, `README_VSCODE.md`, `.vscode/`,
and this workspace's own missing oleans in `build/` (a fresh clone has none,
since `build/` is git-ignored). It does not write the provider project, does not
invoke `lake`, does not change any global or user environment variable, and does
not touch `EconLean/*.lean`, so the statement lock cannot be disturbed. The
generator enforces this with a whitelist rather than by convention.

**Known limitation.** Reopening the folder from VS Code's *Recent* list starts a
process with no `LEAN_PATH`, and Mathlib imports then fail. The generated
`tasks.json` detects this on folder open and prints the fix. Recover by running
the launcher again, or **Terminal → Run Task → Lean: relaunch with the Lean
environment**.

Opening a file in the editor cannot change a verification verdict. Verdicts come
only from `audit`, which recompiles from source and re-checks the locks.

---

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `ENVIRONMENT_UNAVAILABLE: no Lake project with a built Mathlib` | set `PAI_ECON_LEAN_PROJECT`, or create `lean_env.json`. Read the `remedy` field |
| `the lake executable is not on PATH` | install elan and reopen the shell |
| `incompatible header` | a toolchain mismatch. The runner resolves the pinned binary; seeing this means it was bypassed by calling `lean` directly |
| every attempt returns `TIMEOUT` | `import Mathlib` alone costs ~35 s. Narrow the imports and raise `--lean-timeout` |
| `UNKNOWN_IDENTIFIER` on a name you are sure of | the name is version-specific (`pow_le_one₀`) or `@[to_additive]`-generated and absent from the source. Confirm with `#check @name` |
| `UnicodeDecodeError` / `UnicodeEncodeError` | fixed: Lean's UTF-8 output is decoded explicitly and the streams are reconfigured. Set `PYTHONIOENCODING=utf-8` for your own scripts on a non-UTF-8 locale |
| `module name 'EconLean.Aux' is not portable` | `Aux`, `Con`, `Prn` and friends are reserved Windows filenames. Rename |
| `STATEMENT LOCK VIOLATION` after a legitimate revision | correct behaviour. Revise at Stage 5/6, re-audit, take a fresh approval, re-lock |
| orphaned `lean.exe` holding gigabytes | only occurs if Lean was run outside the runner. The runner's Job Object reaps the tree |
| VS Code: `unknown module prefix 'Mathlib'` | the window has no `LEAN_PATH`, which happens when the folder was reopened from the *Recent* list. Close it and run `open_in_vscode.ps1` |
| VS Code: `incompatible header` or every olean fails to load | `lean_proofs/lean-toolchain` is missing or stale. Run `lean_verify.py vscode --workspace $W --force-probe` |
| VS Code: internal imports (`EconLean.ModelDefinitions`) unknown while Mathlib resolves | `build/` has no oleans, as in a fresh clone. The launcher rebuilds the missing ones; just run it |
| VS Code accepts a statement that `audit` rejects | the editor is missing the harness's strict options. They are in `lean4.serverArgs`; regenerate with the `vscode` command. Trust `audit` |

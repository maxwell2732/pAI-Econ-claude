# Economic Lemmas — verified reusable mathematics

Lemmas from economic theory that have been fully verified in Lean and carry
clear conditions of use.

## Admission criteria

A lemma belongs here only if all four hold:

1. **Mathlib does not already have it.** Mathlib-first is not suspended for this
   directory. A restatement of `pow_le_one₀` under an economic name is a
   liability: it adds a dependency and verifies nothing.
2. **Clear reuse value.** It has been needed by more than one model, or it
   plainly will be.
3. **Fully verified.** Compiles with no error, no `sorry`, and an axiom closure
   of `propext`, `Classical.choice`, `Quot.sound` only.
4. **Conditions stated.** The parameter domain and every hypothesis appear in
   the statement, not in a comment.

Do not expand this library to justify expanding it. It grows when a project
needs something twice.

## Contents

| File | Lemmas | Verified |
|---|---|---|
| `EconLemmas/QuadraticEffort.lean` | interior optimum of a linear-benefit / quadratic-cost problem; strict comparative static in the cost parameter | yes — see header |

## Use

These files are not on the pipeline's compile chain. To use one, copy the lemma
into the project's `ModelDefinitions.lean` or `Proofs.lean`, or import it by
adding its directory to `LEAN_PATH`. Copying is usually right: it keeps the
project's locked files self-contained, which is what the statement lock hashes.

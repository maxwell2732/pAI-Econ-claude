/-
  Proofs.lean — proof search workspace.

  This is the ONLY file the proof search may modify. It may contain:
    * proofs of the approved statements, each as `theorem P1 : P1_stmt := ...`
    * auxiliary lemmas genuinely needed by those proofs

  It may NOT contain:
    * `sorry`, `admit`, or `native_decide`
    * an `axiom` declaration that the statement lock does not approve
    * `set_option maxHeartbeats 0`
    * any restatement of an approved target

  The integrity audit rejects each of these, and the axiom closure check sees
  through an auxiliary lemma, so a gap moved out of the main proof is still found.

  ## Mathlib-first

  Before proving a mathematical fact, establish that Mathlib does not already
  have it. In order:

      understand the goal
        → search Mathlib for the definition, theorem or lemma
        → try the existing result and the standard tactics
        → decompose into the fewest necessary auxiliary lemmas
        → construct a new proof only where one is genuinely needed

  Search tools available in this installation: `exact?`, `apply?`, `simp?`,
  `rw?`, `hint`, `aesop`. Useful tactics: `simp`, `norm_num`, `ring`, `ring_nf`,
  `linarith`, `nlinarith`, `positivity`, `field_simp`, `omega`, `gcongr`.

  Never write a Mathlib lemma name from memory. A remembered name that does not
  exist costs an attempt and yields UNKNOWN_IDENTIFIER. Confirm the name in this
  installation first.
-/

import EconLean.ApprovedStatements

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace EconLean

/-! ### Auxiliary lemmas

    Only what the approved targets actually need, and only where Mathlib has
    no equivalent. Record in the proof search log which Mathlib results were
    found and reused, and why each auxiliary lemma was necessary.
-/

/-! ### Proofs of the approved targets

    One theorem per approved statement, named by dropping the `_stmt` suffix.
-/

/-- Placeholder proof of the placeholder target. -/
theorem P0 : P0_stmt := by
  intro a _ha
  unfold placeholderObjective
  ring

end EconLean

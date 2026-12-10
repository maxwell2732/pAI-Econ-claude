/-
  VerificationAudit.lean — independent re-checking inside Lean.

  Two things are established here that a successful compile of `Proofs.lean`
  does not establish on its own.

  **The type lock.** For each approved target,

      example : P1_stmt := P1

  forces the proof term to inhabit the approved `Prop` exactly. If the proof
  proves a weaker or different proposition, this line fails to elaborate.

  **The axiom closure.** For each target,

      #print axioms P1

  prints every axiom the theorem depends on, transitively. This is the check
  that catches a gap hidden in an auxiliary lemma: Lean compiles a file whose
  theorems rest on `sorry` and exits 0, with only a warning, but the closure
  then contains `sorryAx`.

  `lean_verify.py audit` parses this file's output. Only `propext`,
  `Classical.choice` and `Quot.sound` are accepted by default; anything else,
  and any target whose axiom output cannot be read, blocks VERIFIED.

  This file is elaborated and never cached as an olean, so its checks re-run
  on every audit.
-/

import EconLean.Proofs

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace EconLean

/-! ### Type lock: each proof must inhabit its approved statement -/

example : P0_stmt := P0

/-! ### Axiom closure: transitive dependencies of each target -/

#print axioms P0

end EconLean

/-
  ModelDefinitions.lean — approved model structure.

  LOCKED FILE. After the researcher answers APPROVE at the FORMALIZATION
  APPROVAL checkpoint, this file's hash is recorded in
  verification/lean/statement_lock.json. Editing it during proof search is a
  STATEMENT LOCK VIOLATION and the run cannot be reported as VERIFIED.

  What belongs here:
    * the primitives of the economic model (payoffs, costs, technology)
    * the parameter domains, as named hypothesis abbreviations
    * the equilibrium or optimality definitions

  What does not belong here:
    * the propositions to be proved        -> ApprovedStatements.lean
    * proofs and auxiliary lemmas          -> Proofs.lean

  Import the narrowest Mathlib modules that suffice. `import Mathlib` loads the
  whole library and costs roughly 35 s per invocation against about 15 s for a
  targeted set, which matters because every proof attempt pays it.
-/

import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Order.Bounds.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

-- autoImplicit turns an undefined name into a silently universally quantified
-- variable, which can make a theorem vacuous or change what it says. The runner
-- also forces these off on the command line; stating them here keeps the file
-- honest when opened in an editor.
set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace EconLean

/-! ### Primitives

    Replace the placeholder below with the approved model. Every symbol should
    correspond to a row of the formalization audit table in
    `outputs/formalization_audit.md`.
-/

/-- Placeholder primitive. Replace with the approved model's objective. -/
noncomputable def placeholderObjective (a e : ℝ) : ℝ := a * e

/-! ### Parameter domains

    State each domain as a named abbreviation so that the approved statements
    can refer to it, and so that a reviewer can see at a glance which domain a
    proposition was proved over. A domain silently widened or narrowed is the
    most common way a formalization stops matching the paper.
-/

/-- Placeholder domain. Replace with the approved parameter restrictions. -/
def PlaceholderDomain (a : ℝ) : Prop := 0 < a

end EconLean

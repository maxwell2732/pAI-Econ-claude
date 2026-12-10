/-
  ApprovedStatements.lean — the propositions the researcher approved.

  LOCKED FILE. Its hash, and the normalized text of every `*_stmt` definition,
  are recorded in verification/lean/statement_lock.json at approval time.

  ## Why each target is a `Prop`-valued definition

  A target is stated as

      def P1_stmt : Prop := ∀ A c : ℝ, 0 < c → ...

  and `Proofs.lean` must then produce `theorem P1 : P1_stmt`. This makes
  statement substitution a type error rather than a thing to notice in review.
  Dropping a hypothesis, fixing a parameter at a convenient value, turning a
  `∀` into an `∃`, or relaxing `<` to `≤` all yield a different `Prop`, and a
  proof of that different `Prop` will not typecheck against the locked name.

  The naming convention is load-bearing: statement `P1_stmt` is proved by
  theorem `P1`. `lean_verify.py audit` derives the target theorem names from
  the locked statement names this way.

  ## Checklist before approval

  Each item below is a way a formalization can be faithful-looking and wrong.
  The formalization audit in `outputs/formalization_audit.md` answers all of
  them in writing.

    * every parameter domain from the original proposition is present
    * no hypothesis was added that the paper does not assume
    * no strict inequality became weak, and none became strict
    * no universal claim became an existential one
    * no general claim was narrowed to a special parameter case
    * the conclusion is not among the hypotheses, directly or by implication
    * the hypotheses are mutually satisfiable, so the statement is not
      vacuously true
-/

import EconLean.ModelDefinitions

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace EconLean

/-! ### Approved targets

    One `*_stmt` definition per approved proposition. Write the statement in
    full, with all binders and hypotheses: the body of this definition is what
    the lock hashes and what the proof is checked against.
-/

/-- Placeholder target. Replace with the approved proposition. -/
def P0_stmt : Prop := ∀ a : ℝ, PlaceholderDomain a → placeholderObjective a 0 = 0

end EconLean

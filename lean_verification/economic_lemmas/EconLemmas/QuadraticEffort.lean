/-
  QuadraticEffort.lean — linear benefit, quadratic cost.

  The workhorse interior-optimum problem of applied micro: an agent chooses
  effort `e` to maximize `π(e) = A·e − (c/2)·e²`.

  Verified 2026-12-10 with Lean 4.37.0-rc2, Mathlib
  0c200c9b54fe785fbaeea52be8f47c60245788bc.
  Axiom closure: propext, Classical.choice, Quot.sound. No sorry.

  Mathlib supplies the inequality work (`positivity`,
  `div_lt_div_of_pos_left`, `mul_lt_mul_of_pos_right`); what is added here is
  the model-specific algebra, which Mathlib has no reason to carry.

  Conditions of use: `0 < A` and `0 < c`. `c > 0` is strict convexity of the
  cost and is what makes the optimum interior and the comparative static
  strict; at `c = 0` the problem has no maximum.
-/

import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace EconLemmas

/-- Net payoff from effort `e`: `π(e) = A·e − (c/2)·e²`. -/
noncomputable def quadPayoff (A c e : ℝ) : ℝ := A * e - (c / 2) * e ^ 2

/-- The first-order-condition optimum, `e* = A/c`. -/
noncomputable def quadEffortStar (A c : ℝ) : ℝ := A / c

/-- The payoff gap from `e*` is exactly `(c/2)·(e − A/c)²`. The algebraic
    identity the optimality result rests on; stated separately because it is
    what a reviewer should check. -/
theorem quad_payoff_gap (A c e : ℝ) (hc : 0 < c) :
    quadPayoff A c (quadEffortStar A c) - quadPayoff A c e
      = (c / 2) * (e - A / c) ^ 2 := by
  unfold quadPayoff quadEffortStar
  have hne : c ≠ 0 := ne_of_gt hc
  field_simp
  ring

/-- **Global optimality.** `e* = A/c` maximizes the payoff over all of `ℝ`, not
    merely over a neighbourhood. Needs only `c > 0`. -/
theorem quad_global_opt (A c : ℝ) (hc : 0 < c) (e : ℝ) :
    quadPayoff A c e ≤ quadPayoff A c (quadEffortStar A c) := by
  have hgap := quad_payoff_gap A c e hc
  have hnn : (0 : ℝ) ≤ (c / 2) * (e - A / c) ^ 2 := by positivity
  linarith

/-- **Uniqueness.** Any maximizer equals `A/c`. -/
theorem quad_opt_unique (A c e : ℝ) (hc : 0 < c)
    (hmax : ∀ x : ℝ, quadPayoff A c x ≤ quadPayoff A c e) :
    e = quadEffortStar A c := by
  have hle : quadPayoff A c (quadEffortStar A c) ≤ quadPayoff A c e :=
    hmax (quadEffortStar A c)
  have hgap := quad_payoff_gap A c e hc
  have hsq : (c / 2) * (e - A / c) ^ 2 ≤ 0 := by linarith
  have hsq0 : (e - A / c) ^ 2 ≤ 0 := by nlinarith [sq_nonneg (e - A / c)]
  have : (e - A / c) ^ 2 = 0 := le_antisymm hsq0 (sq_nonneg _)
  have : e - A / c = 0 := by
    exact pow_eq_zero_iff (n := 2) (by norm_num) |>.mp this
  unfold quadEffortStar
  linarith

/-- **Strict comparative static.** Optimal effort is strictly decreasing in the
    cost curvature `c`. The classic sign result; strict because `A > 0`. -/
theorem quad_effort_strict_anti (A c₁ c₂ : ℝ) (hA : 0 < A) (hc₁ : 0 < c₁)
    (h : c₁ < c₂) : quadEffortStar A c₂ < quadEffortStar A c₁ := by
  unfold quadEffortStar
  exact div_lt_div_of_pos_left hA hc₁ h

/-- **Monotonicity in the return.** Optimal effort is strictly increasing in
    the marginal benefit `A`. -/
theorem quad_effort_strict_mono (A₁ A₂ c : ℝ) (hc : 0 < c) (h : A₁ < A₂) :
    quadEffortStar A₁ c < quadEffortStar A₂ c := by
  unfold quadEffortStar
  exact div_lt_div_of_pos_right h hc

end EconLemmas

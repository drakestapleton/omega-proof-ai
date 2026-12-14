import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith

open scoped InnerProductSpace
namespace RowProjection

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

-- q points toward the desired token, with measured activation included.
theorem wins_need_movement (h v q : E) (a : ℝ) (win : 0 ≤ ⟪h + a • v, q⟫_ℝ) :
    -⟪h, q⟫_ℝ ≤ ⟪v, a • q⟫_ℝ := by
  rw [inner_add_left, real_inner_smul_left] at win
  rw [real_inner_smul_right]
  linarith

theorem movement_bound (v q : E) (cap : ‖v‖ ≤ 40) :
    ⟪v, q⟫_ℝ ≤ 40 * ‖q‖ := by
  exact (le_abs_self _).trans ((abs_real_inner_le_norm v q).trans
    (mul_le_mul_of_nonneg_right cap (norm_nonneg q)))

theorem zero_activation (h v : E) : h + (0 : ℝ) • v = h := by simp

theorem combined (v p q : E) (x y : ℝ) (cap : ‖v‖ ≤ 40)
    (first : x ≤ ⟪v, p⟫_ℝ) (second : y ≤ ⟪v, q⟫_ℝ)
    (separation : 40 * ‖p + (3 : ℝ) • q‖ < x + 3 * y) : False := by
  have bound := movement_bound v (p + (3 : ℝ) • q) cap
  rw [inner_add_right, real_inner_smul_right] at bound
  linarith

theorem affine_interval (b s u t : ℝ) (lo : 0 ≤ t) (hi : t ≤ u)
    (initial : 0 < b) (last : 0 < b + u*s) : 0 < b + t*s := by
  rcases le_total 0 s with h | h
  · exact add_pos_of_pos_of_nonneg initial (mul_nonneg lo h)
  · exact last.trans_le (add_le_add_right (mul_le_mul_of_nonpos_right hi h) _)

#print axioms wins_need_movement
#print axioms movement_bound
#print axioms zero_activation
#print axioms combined
#print axioms affine_interval
end RowProjection

import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
-- SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception

open scoped InnerProductSpace BigOperators

namespace DirectGeometry

-- For the exact-real interpretation of the reconstructed factors.
theorem frobenius {m n : ℕ} (a : Fin m → ℝ) (b : Fin n → ℝ) :
    (∑ i, ∑ j, (a i * b j)^2) = (∑ i, (a i)^2) * (∑ j, (b j)^2) := by
  simp only [mul_pow, ← Finset.mul_sum, ← Finset.sum_mul]

theorem hidden {n : ℕ} (f u : Fin n → ℝ) (v : ℝ) :
    (∑ j, f j * (u j * v)) = (∑ j, f j * u j) * v := by
  simp only [← mul_assoc, Finset.sum_mul]

theorem control {n : ℕ} (f u : Fin n → ℝ) (v : ℝ)
    (h : ∀ j, u j = 0 ∨ f j = 0) : (∑ j, f j * (u j * v)) = 0 := by
  apply Finset.sum_eq_zero
  intro j _
  rcases h j with t | t <;> simp [t]

theorem wins (gap slope move : ℝ) (s : 0 < slope) (h : gap / slope < move) :
    0 < move * slope - gap := sub_pos.mpr ((div_lt_iff₀ s).mp h)

theorem reverse (gap slope move : ℝ) (s : slope < 0) (h : move < gap / slope) :
    0 < move * slope - gap := sub_pos.mpr ((lt_div_iff_of_neg s).mp h)

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

-- One step with residual direction q, a previous constraint b,
-- new constraint a and its required value val.
theorem preserves (x q b : E) (t : ℝ) (h : ⟪q, b⟫_ℝ = 0) :
    ⟪x + t • q, b⟫_ℝ = ⟪x, b⟫_ℝ := by
  rw [inner_add_left, real_inner_smul_left, h, mul_zero, add_zero]

theorem meets (x q a : E) (val mag : ℝ) (h : ⟪q, a⟫_ℝ = mag) (nz : mag ≠ 0) :
    ⟪x + ((val - ⟪x, a⟫_ℝ) / mag) • q, a⟫_ℝ = val := by
  rw [inner_add_left, real_inner_smul_left, h, div_mul_cancel₀ _ nz]
  ring

-- A solution in the constraint span is shortest. Here its residual
-- against any other solution has already been shown orthogonal.
theorem minimal (x y : E) (h : ⟪x, y - x⟫_ℝ = 0) :
    ‖x‖^2 ≤ ‖y‖^2 := by
  have e := norm_add_sq_real x (y-x)
  rw [h, add_sub_cancel] at e
  nlinarith [sq_nonneg ‖y-x‖]

#print axioms frobenius
#print axioms hidden
#print axioms control
#print axioms wins
#print axioms reverse
#print axioms preserves
#print axioms meets
#print axioms minimal
end DirectGeometry

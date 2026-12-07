/-
SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
VpVnpProofUnderstandingLaw.lean

Formal Lean 4 verification of the VP != VNP worked Hamiltonian-cycle graph example,
characteristic-2 formal-vs-evaluation separation, 2x2 permanent-vs-determinant collapse,
and broken-model negative controls.

Zero `sorry`, zero `native_decide`, standard core axioms only.
-/

import Mathlib.Algebra.MvPolynomial.Basic
import Mathlib.Algebra.MvPolynomial.CommRing
import Mathlib.Data.ZMod.Basic
import Mathlib.GroupTheory.Perm.Cycle.Basic
import Mathlib.Tactic

open MvPolynomial Finset

namespace VpVnpProofUnderstandingLaw

/-- 4-vertex, 7-edge directed graph G with exactly two Hamiltonian cycles:
    C1: 0 -> 1 -> 2 -> 3 -> 0
    C2: 0 -> 2 -> 1 -> 3 -> 0 -/
def G4 (u v : Fin 4) : Bool :=
  (u = 0 && v = 1) || (u = 1 && v = 2) || (u = 2 && v = 3) || (u = 3 && v = 0) ||
  (u = 0 && v = 2) || (u = 2 && v = 1) || (u = 1 && v = 3)

/-- Broken-model graph: delete edge (3, 0), leaving 0 Hamiltonian cycles. -/
def G4Broken (u v : Fin 4) : Bool :=
  G4 u v && !(u = 3 && v = 0)

/-- The symbolic Hamiltonian-cycle polynomial of G4 with a distinct variable X (i, j)
    for each directed edge. -/
noncomputable def hcG4 (R : Type*) [CommRing R] : MvPolynomial (Fin 4 × Fin 4) R :=
  X (0, 1) * X (1, 2) * X (2, 3) * X (3, 0) +
  X (0, 2) * X (2, 1) * X (1, 3) * X (3, 0)

/-- Explicit permutation C1 : 0 -> 1 -> 2 -> 3 -> 0. -/
def tour1 : Equiv.Perm (Fin 4) where
  toFun | 0 => 1 | 1 => 2 | 2 => 3 | 3 => 0
  invFun | 0 => 3 | 1 => 0 | 2 => 1 | 3 => 2
  left_inv := by intro x; fin_cases x <;> rfl
  right_inv := by intro x; fin_cases x <;> rfl

/-- Explicit permutation C2 : 0 -> 2 -> 1 -> 3 -> 0. -/
def tour2 : Equiv.Perm (Fin 4) where
  toFun | 0 => 2 | 1 => 3 | 2 => 1 | 3 => 0
  invFun | 0 => 3 | 1 => 2 | 2 => 0 | 3 => 1
  left_inv := by intro x; fin_cases x <;> rfl
  right_inv := by intro x; fin_cases x <;> rfl

/-- Predicate that a permutation σ is a single-cycle Hamiltonian tour supported on a digraph A. -/
def IsHamTour (A : Fin 4 → Fin 4 → Bool) (σ : Equiv.Perm (Fin 4)) : Prop :=
  (∀ i : Fin 4, A i (σ i) = true) ∧
  (∀ i : Fin 4, σ i ≠ i) ∧
  (∀ i : Fin 4, σ (σ i) ≠ i) ∧
  (∀ i : Fin 4, σ (σ (σ i)) ≠ i)

theorem tour1_is_ham_tour : IsHamTour G4 tour1 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro i <;> fin_cases i <;> decide

theorem tour2_is_ham_tour : IsHamTour G4 tour2 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro i <;> fin_cases i <;> decide

theorem tour1_ne_tour2 : tour1 ≠ tour2 := by
  intro h
  have h0 : tour1 0 = tour2 0 := congrArg (fun f => f 0) h
  revert h0
  decide

/-- Every Hamiltonian tour of G4 is either tour1 or tour2 (exact 2-tour characterization). -/
theorem G4_exact_two_tours (σ : Equiv.Perm (Fin 4)) (h : IsHamTour G4 σ) :
    σ = tour1 ∨ σ = tour2 := by
  obtain ⟨hE, h1, h2, _⟩ := h
  have h3 : σ 3 = 0 := by
    have he := hE 3
    revert he
    cases hσ3 : σ 3 using Fin.cases with
    | zero => intro _; rfl
    | succ j => fin_cases j <;> simp [G4]
  have h0 : σ 0 = 1 ∨ σ 0 = 2 := by
    have he := hE 0
    revert he
    cases hσ0 : σ 0 using Fin.cases with
    | zero => simp [G4]
    | succ j =>
      fin_cases j
      · intro _; exact Or.inl rfl
      · intro _; exact Or.inr rfl
      · simp [G4]
  rcases h0 with h01 | h02
  · left
    have h12 : σ 1 = 2 := by
      have he := hE 1
      have hne3 : σ 1 ≠ 3 := by
        intro h13
        have h2v := hE 2
        have hinj0 : σ 2 ≠ 1 := fun h21 => by
          have : (2 : Fin 4) = 0 := σ.injective (h21.trans h01.symm)
          omega
        have hinj1 : σ 2 ≠ 3 := fun h23 => by
          have : (2 : Fin 4) = 1 := σ.injective (h23.trans h13.symm)
          omega
        revert h2v hinj0 hinj1
        cases hσ2 : σ 2 using Fin.cases with
        | zero => simp [G4]
        | succ j => fin_cases j <;> simp [G4]
      revert he hne3
      cases hσ1 : σ 1 using Fin.cases with
      | zero => simp [G4]
      | succ j => fin_cases j <;> simp [G4]
    have h23 : σ 2 = 3 := by
      have he := hE 2
      have hne1 : σ 2 ≠ 1 := fun h21 => by
        have : (2 : Fin 4) = 0 := σ.injective (h21.trans h01.symm)
        omega
      revert he hne1
      cases hσ2 : σ 2 using Fin.cases with
      | zero => simp [G4]
      | succ j => fin_cases j <;> simp [G4]
    exact Equiv.ext fun i => by
      fin_cases i
      · exact h01
      · exact h12
      · exact h23
      · exact h3
  · right
    have h21 : σ 2 = 1 := by
      have he := hE 2
      have hne3 : σ 2 ≠ 3 := by
        intro h23
        have h1v := hE 1
        have hinj0 : σ 1 ≠ 2 := fun h12 => by
          have : (1 : Fin 4) = 0 := σ.injective (h12.trans h02.symm)
          omega
        have hinj2 : σ 1 ≠ 3 := fun h13 => by
          have : (1 : Fin 4) = 2 := σ.injective (h13.trans h23.symm)
          omega
        revert h1v hinj0 hinj2
        cases hσ1 : σ 1 using Fin.cases with
        | zero => simp [G4]
        | succ j => fin_cases j <;> simp [G4]
      revert he hne3
      cases hσ2 : σ 2 using Fin.cases with
      | zero => simp [G4]
      | succ j => fin_cases j <;> simp [G4]
    have h13 : σ 1 = 3 := by
      have he := hE 1
      have hne2 : σ 1 ≠ 2 := fun h12 => by
        have : (1 : Fin 4) = 0 := σ.injective (h12.trans h02.symm)
        omega
      revert he hne2
      cases hσ1 : σ 1 using Fin.cases with
      | zero => simp [G4]
      | succ j => fin_cases j <;> simp [G4]
    exact Equiv.ext fun i => by
      fin_cases i
      · exact h02
      · exact h13
      · exact h21
      · exact h3

/-- Over Z, evaluating HC_G4 with all present edges set to 1 gives 2. -/
theorem hcG4_eval_ones_Int :
    MvPolynomial.eval (fun _ : Fin 4 × Fin 4 => (1 : ℤ)) (hcG4 ℤ) = 2 := by
  simp [hcG4]

/-- Over F_2 = ZMod 2, evaluating HC_G4 with all present edges set to 1 gives 0 (parity cancellation). -/
theorem hcG4_eval_ones_F2 :
    MvPolynomial.eval (fun _ : Fin 4 × Fin 4 => (1 : ZMod 2)) (hcG4 (ZMod 2)) = 0 := by
  simp [hcG4]
  decide

/-- Witness assignment isolating tour1 over F_2 (x_{0,2} = 0, others = 1) evaluates to 1. -/
def isolateTour1F2 (e : Fin 4 × Fin 4) : ZMod 2 :=
  if e = (0, 2) then 0 else 1

theorem hcG4_eval_isolate_F2 :
    MvPolynomial.eval isolateTour1F2 (hcG4 (ZMod 2)) = 1 := by
  simp [hcG4, isolateTour1F2]

/-- Crucially, as a formal polynomial in F_2[x], HC_G4 is strictly nonzero! -/
theorem hcG4_ne_zero_F2 : hcG4 (ZMod 2) ≠ 0 := by
  intro h
  have hev := congrArg (MvPolynomial.eval isolateTour1F2) h
  rw [hcG4_eval_isolate_F2, map_zero] at hev
  exact one_ne_zero hev

/-- Over F_2, the 2x2 permanent collapses to the 2x2 determinant (characteristic-2 exception). -/
noncomputable def perm2 (R : Type*) [CommRing R] : MvPolynomial (Fin 2 × Fin 2) R :=
  X (0, 0) * X (1, 1) + X (0, 1) * X (1, 0)

noncomputable def det2 (R : Type*) [CommRing R] : MvPolynomial (Fin 2 × Fin 2) R :=
  X (0, 0) * X (1, 1) - X (0, 1) * X (1, 0)

theorem perm2_eq_det2_F2 : perm2 (ZMod 2) = det2 (ZMod 2) := by
  unfold perm2 det2
  have h2 : (2 : MvPolynomial (Fin 2 × Fin 2) (ZMod 2)) = 0 := by
    have hz : ((2 : ℕ) : ZMod 2) = 0 := by decide
    calc (2 : MvPolynomial (Fin 2 × Fin 2) (ZMod 2))
        = ((2 : ℕ) : MvPolynomial (Fin 2 × Fin 2) (ZMod 2)) := by norm_num
      _ = MvPolynomial.C ((2 : ℕ) : ZMod 2) := (map_natCast MvPolynomial.C 2).symm
      _ = MvPolynomial.C 0 := by rw [hz]
      _ = 0 := map_zero _
  have hadd : (X ((0 : Fin 2), (1 : Fin 2)) * X (1, 0) : MvPolynomial (Fin 2 × Fin 2) (ZMod 2)) +
      X (0, 1) * X (1, 0) = 0 := by
    rw [← two_mul, h2, zero_mul]
  have hneg : -(X ((0 : Fin 2), (1 : Fin 2)) * X (1, 0) : MvPolynomial (Fin 2 × Fin 2) (ZMod 2)) =
      X (0, 1) * X (1, 0) :=
    (neg_eq_iff_add_eq_zero.mpr hadd).symm ▸ by ring
  rw [sub_eq_add_neg, hneg]

/-! ### Broken-Model Negative Controls -/

/-- Negative Control 1: Deleting edge (3, 0) eliminates ALL Hamiltonian tours. -/
theorem neg_ctrl_broken_edge30_no_tour (σ : Equiv.Perm (Fin 4)) : ¬ IsHamTour G4Broken σ := by
  intro h
  have h3 := h.1 3
  revert h3
  cases hσ3 : σ 3 using Fin.cases with
  | zero => simp [G4Broken, G4]
  | succ j => fin_cases j <;> simp [G4Broken, G4]

/-- Negative Control 2: All-ones evaluation over F_2 CANNOT decide Hamiltonian tour existence
    (G4 has 2 tours yet eval_F2(1) = 0, matching G4Broken which has 0 tours and eval_F2(1) = 0). -/
theorem neg_ctrl_eval_ones_F2_cannot_decide_tour :
    (∃ σ, IsHamTour G4 σ) ∧ (∀ σ, ¬ IsHamTour G4Broken σ) ∧
    MvPolynomial.eval (fun _ => (1 : ZMod 2)) (hcG4 (ZMod 2)) =
      MvPolynomial.eval (fun _ => (1 : ZMod 2)) (0 : MvPolynomial (Fin 4 × Fin 4) (ZMod 2)) := by
  refine ⟨⟨tour1, tour1_is_ham_tour⟩, neg_ctrl_broken_edge30_no_tour, ?_⟩
  rw [hcG4_eval_ones_F2, map_zero]

/-- Negative Control 3: Outside characteristic 2 (e.g. over Z), permanent != determinant. -/
theorem neg_ctrl_perm2_ne_det2_Int : perm2 ℤ ≠ det2 ℤ := by
  intro h
  have hev := congrArg (MvPolynomial.eval (fun _ : Fin 2 × Fin 2 => (1 : ℤ))) h
  simp [perm2, det2] at hev

#print axioms tour1_is_ham_tour
#print axioms tour2_is_ham_tour
#print axioms tour1_ne_tour2
#print axioms G4_exact_two_tours
#print axioms hcG4_eval_ones_Int
#print axioms hcG4_eval_ones_F2
#print axioms hcG4_eval_isolate_F2
#print axioms hcG4_ne_zero_F2
#print axioms perm2_eq_det2_F2
#print axioms neg_ctrl_broken_edge30_no_tour
#print axioms neg_ctrl_eval_ones_F2_cannot_decide_tour
#print axioms neg_ctrl_perm2_ne_det2_Int

end VpVnpProofUnderstandingLaw

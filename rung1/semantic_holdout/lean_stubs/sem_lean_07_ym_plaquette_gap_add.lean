-- Sealed Holdout Obligation 07: Yang-Mills Wilson plaquette defect sum lower bound
def plaqSum : List Nat → Nat
  | [] => 0
  | x :: xs => x + plaqSum xs

theorem sem_lean_07_ym_plaquette_gap_add (xs : List Nat) (delta : Nat)
    (h : ∀ x, x ∈ xs → delta ≤ x) :
    xs.length * delta ≤ plaqSum xs := by
  sorry

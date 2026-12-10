def plaqSum : List Nat → Nat
  | [] => 0
  | x :: xs => x + plaqSum xs

theorem sem_lean_07_ym_plaquette_gap_add (xs : List Nat) (delta : Nat)
    (h : ∀ x, x ∈ xs → delta ≤ x) :
    xs.length * delta ≤ plaqSum xs := by
  induction xs with
  | nil =>
    simp [plaqSum]
  | cons a rest ih =>
    have ha : delta ≤ a := h a (by simp)
    have hrest : rest.length * delta ≤ plaqSum rest :=
      ih (fun x hx => h x (by simp [hx]))
    simp only [List.length_cons, plaqSum, Nat.add_mul, Nat.one_mul]
    omega

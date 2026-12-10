theorem sem_lean_08_ym_peeling_monotone (gap : Nat → Nat)
    (hstep : ∀ k, gap k ≤ gap (k + 1)) (k m : Nat) :
    gap k ≤ gap (k + m) := by
  induction m with
  | zero =>
    exact Nat.le_refl _
  | succ m ih =>
    have hs : gap (k + m) ≤ gap (k + m + 1) := hstep (k + m)
    exact Nat.le_trans ih hs

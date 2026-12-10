-- Sealed Holdout Obligation 06: OMBN01 Byzantine supermajority quorum intersection
theorem sem_lean_06_ombn01_quorum_majority (n q1 q2 : Nat)
    (h1 : 3 * q1 > 2 * n) (h2 : 3 * q2 > 2 * n) :
    3 * (q1 + q2) > 4 * n ∧ q1 + q2 > n := by
  sorry

-- Sealed Holdout Obligation 05: OMBN01 bounty escrow supply conservation
theorem sem_lean_05_ombn01_escrow_conservation (pool payout fee : Nat)
    (h1 : payout ≤ pool) (h2 : fee ≤ pool - payout) :
    payout + fee + (pool - payout - fee) = pool ∧ payout + fee ≤ pool := by
  sorry

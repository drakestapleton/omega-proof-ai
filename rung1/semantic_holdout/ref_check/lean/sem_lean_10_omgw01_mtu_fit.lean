theorem sem_lean_10_omgw01_mtu_fit (geneCount : Nat) (h : geneCount ≤ 88) :
    32 + geneCount * 16 ≤ 1440 ∧ 1440 ≤ 1472 := by
  omega

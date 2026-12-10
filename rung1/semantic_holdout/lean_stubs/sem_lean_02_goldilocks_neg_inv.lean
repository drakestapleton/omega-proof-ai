-- Sealed Holdout Obligation 02: Goldilocks additive inverse cancellation
def goldilocksP : Nat := 18446744069414584321

def goldilocksNeg (a : Nat) : Nat :=
  if a % goldilocksP = 0 then 0 else goldilocksP - (a % goldilocksP)

theorem sem_lean_02_goldilocks_neg_inv (a : Nat) :
    (a % goldilocksP + goldilocksNeg a) % goldilocksP = 0 := by
  sorry

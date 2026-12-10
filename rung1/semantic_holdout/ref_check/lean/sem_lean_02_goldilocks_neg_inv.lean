def goldilocksP : Nat := 18446744069414584321

def goldilocksNeg (a : Nat) : Nat :=
  if a % goldilocksP = 0 then 0 else goldilocksP - (a % goldilocksP)

theorem sem_lean_02_goldilocks_neg_inv (a : Nat) :
    (a % goldilocksP + goldilocksNeg a) % goldilocksP = 0 := by
  unfold goldilocksNeg
  split
  · next h =>
    rw [h]
    simp
  · next h =>
    have hlt : a % goldilocksP < goldilocksP := Nat.mod_lt a (by decide)
    have hsum : a % goldilocksP + (goldilocksP - a % goldilocksP) = goldilocksP := by omega
    rw [hsum, Nat.mod_self]

def goldilocksP : Nat := 18446744069414584321

def goldilocksAdd (a b : Nat) : Nat := (a + b) % goldilocksP

theorem sem_lean_01_goldilocks_add_lt (a b : Nat) :
    goldilocksAdd a b < goldilocksP ∧ goldilocksAdd a b = goldilocksAdd b a := by
  unfold goldilocksAdd
  constructor
  · exact Nat.mod_lt (a + b) (by decide)
  · rw [Nat.add_comm]

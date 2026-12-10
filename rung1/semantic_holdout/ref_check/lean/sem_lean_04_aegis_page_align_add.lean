theorem sem_lean_04_aegis_page_align_add (a b k : Nat)
    (ha : a % 4096 = 0) (hb : b % 4096 = 0) :
    (a + b) % 4096 = 0 ∧ (a * k) % 4096 = 0 := by
  constructor
  · rw [Nat.add_mod, ha, hb]
  · rw [Nat.mul_mod, ha, Nat.zero_mul]

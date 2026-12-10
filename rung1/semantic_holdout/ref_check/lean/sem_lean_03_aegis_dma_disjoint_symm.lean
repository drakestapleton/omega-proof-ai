def intervalDisjoint (lo1 hi1 lo2 hi2 : Nat) : Prop :=
  hi1 ≤ lo2 ∨ hi2 ≤ lo1

theorem sem_lean_03_aegis_dma_disjoint_symm (lo1 hi1 lo2 hi2 base dlen k : Nat) :
    (intervalDisjoint lo1 hi1 lo2 hi2 ↔ intervalDisjoint lo2 hi2 lo1 hi1) ∧
    intervalDisjoint base (base + dlen) (base + dlen) (base + dlen + k) := by
  unfold intervalDisjoint
  constructor
  · exact Or.comm
  · left
    exact Nat.le_refl _

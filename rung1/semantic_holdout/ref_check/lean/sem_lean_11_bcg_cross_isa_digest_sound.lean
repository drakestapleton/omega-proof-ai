def evalCredit (armDig x86Dig expDig reward : Nat) : Nat :=
  if armDig = x86Dig ∧ x86Dig = expDig then reward else 0

theorem sem_lean_11_bcg_cross_isa_digest_sound (armDig x86Dig expDig reward : Nat) :
    (armDig = x86Dig → x86Dig = expDig → evalCredit armDig x86Dig expDig reward = reward) ∧
    (armDig ≠ x86Dig → evalCredit armDig x86Dig expDig reward = 0) := by
  unfold evalCredit
  constructor
  · intro h1 h2
    simp [h1, h2]
  · intro hne
    simp [hne]

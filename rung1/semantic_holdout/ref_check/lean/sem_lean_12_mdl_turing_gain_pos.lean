def turingGain (lBase lPost nTok : Nat) : Nat :=
  (lBase - lPost) * nTok

theorem sem_lean_12_mdl_turing_gain_pos (lBase lPost lShuf nTok : Nat)
    (hImprove : lPost < lBase) (hShuf : lBase ≤ lShuf) (hN : 0 < nTok) :
    0 < turingGain lBase lPost nTok ∧
    turingGain lBase lShuf nTok = 0 ∧
    turingGain lBase lShuf nTok < turingGain lBase lPost nTok := by
  unfold turingGain
  have hpos : 0 < (lBase - lPost) * nTok := Nat.mul_pos (by omega) hN
  have hzero : (lBase - lShuf) * nTok = 0 := by
    have hz : lBase - lShuf = 0 := by omega
    rw [hz, Nat.zero_mul]
  exact ⟨hpos, hzero, by omega⟩

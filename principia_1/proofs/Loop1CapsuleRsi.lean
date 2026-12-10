-- SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
-- Loop1CapsuleRsi.lean -- Formal Lean 4 Invariants for Closed-Loop OMSC01 Capsule-to-RLVR RSI
-- Zero sorry, zero native_decide, standard core axioms only, with broken-model negative controls.

namespace OmegaPrincipia1.Loop1

/-- Abstract model of a 672-byte OMSC01 (.omp) epistemic capsule header check. -/
structure OmpHeader where
  byteLen    : Nat
  magicFwdOk : Bool
  magicRevOk : Bool
deriving DecidableEq, Repr

/-- Fail-closed OMSC01 admission predicate (matches principia1_capsule_extract.om). -/
def ompAdmit (h : OmpHeader) : Bool :=
  (h.byteLen == 672) && h.magicFwdOk && h.magicRevOk

/-- Two-pass zero-leakage train filter: remove any train line appearing in the held-out set. -/
def filterTrain {α : Type} [DecidableEq α] (held train : List α) : List α :=
  train.filter (fun l => !(held.contains l))

/-- State of an OLLMSP01 specialist training round with frozen base spine. -/
structure RsiRound where
  baseLossMicro      : Nat   -- pre-strand held-out loss (micro-nats)
  postLossMicro      : Nat   -- post-strand mounted held-out loss (micro-nats)
  unmountedLossMicro : Nat   -- post-round unmounted base spine loss (micro-nats)
  leakCollisions     : Nat   -- principia1_leak_audit collision count
  badOmpRejected     : Bool  -- negative-control corrupted .omp rejected (rc=15)
deriving DecidableEq, Repr

/-- Fail-closed promotion gate for an OLLMSP01 specialist strand. -/
def promoteStrand (r : RsiRound) : Prop :=
  r.postLossMicro < r.baseLossMicro ∧
  r.unmountedLossMicro = r.baseLossMicro ∧
  r.leakCollisions = 0 ∧
  r.badOmpRejected = true

/-- Theorem 1: OMSC01 capsule admission is strictly fail-closed on size and dual magic. -/
theorem omsc01_fail_closed (h : OmpHeader) :
    ompAdmit h = true ↔ (h.byteLen = 672 ∧ h.magicFwdOk = true ∧ h.magicRevOk = true) := by
  unfold ompAdmit
  simp [Bool.and_eq_true, beq_iff_eq, and_assoc]

/-- Theorem 2: Two-pass filtering guarantees 0 line collisions between filtered train and held-out. -/
theorem two_pass_zero_leakage {α : Type} [DecidableEq α] (held train : List α) :
    ∀ x, x ∈ filterTrain held train → x ∉ held := by
  intro x hx
  unfold filterTrain at hx
  rw [List.mem_filter] at hx
  rcases hx with ⟨_, hnot⟩
  intro hmem
  have hc : held.contains x = true := List.contains_iff_mem.mpr hmem
  rw [hc] at hnot
  cases hnot

/-- Theorem 3: Promotion implies strictly positive held-out gain and exact zero-forgetting drift. -/
theorem promote_implies_gain_and_zero_drift (r : RsiRound) (hp : promoteStrand r) :
    (r.baseLossMicro - r.postLossMicro > 0) ∧
    (r.unmountedLossMicro - r.baseLossMicro = 0) ∧
    (r.baseLossMicro - r.unmountedLossMicro = 0) := by
  rcases hp with ⟨hlt, hdrift, _, _⟩
  refine ⟨?_, ?_, ?_⟩
  · exact Nat.sub_pos_of_lt hlt
  · rw [hdrift, Nat.sub_self]
  · rw [hdrift, Nat.sub_self]

/-- Theorem 4: Sequential composition of promoted rounds preserves the frozen base spine invariant. -/
theorem composed_rounds_preserve_spine (r1 r2 : RsiRound)
    (h1 : promoteStrand r1) (h2 : promoteStrand r2)
    (hsame : r2.baseLossMicro = r1.unmountedLossMicro) :
    r2.unmountedLossMicro = r1.baseLossMicro := by
  rcases h1 with ⟨_, hd1, _, _⟩
  rcases h2 with ⟨_, hd2, _, _⟩
  rw [hd2, hsame, hd1]

/-! ### Mandatory Broken-Model Negative Controls (Non-Vacuity Witnesses) -/

/-- Negative Control 1: Truncated or corrupted .omp capsule (12 bytes, bad magic) MUST be rejected. -/
theorem neg_ctrl_tampered_omp :
    ompAdmit { byteLen := 12, magicFwdOk := false, magicRevOk := false } = false := by
  rfl

/-- Negative Control 2: 672-byte capsule with corrupted reverse mirror magic MUST be rejected. -/
theorem neg_ctrl_corrupt_mirror_magic :
    ompAdmit { byteLen := 672, magicFwdOk := true, magicRevOk := false } = false := by
  rfl

/-- Negative Control 3: Leaked train/held split (collisions = 1) MUST NOT be promoted. -/
theorem neg_ctrl_leaked_split :
    ¬ promoteStrand {
      baseLossMicro := 4500000,
      postLossMicro := 3200000,
      unmountedLossMicro := 4500000,
      leakCollisions := 1,
      badOmpRejected := true
    } := by
  intro h
  rcases h with ⟨_, _, hleak, _⟩
  exact Nat.one_ne_zero hleak

/-- Negative Control 4: Regressed specialist (postLoss >= baseLoss) MUST NOT be promoted. -/
theorem neg_ctrl_regressed_strand :
    ¬ promoteStrand {
      baseLossMicro := 4500000,
      postLossMicro := 4500000,
      unmountedLossMicro := 4500000,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  intro h
  rcases h with ⟨hlt, _, _, _⟩
  exact Nat.lt_irrefl 4500000 hlt

/-- Negative Control 5: Mutated base spine (unmounted drift != 0) MUST NOT be promoted. -/
theorem neg_ctrl_base_spine_drift :
    ¬ promoteStrand {
      baseLossMicro := 4500000,
      postLossMicro := 3800000,
      unmountedLossMicro := 4500001,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  intro h
  rcases h with ⟨_, hdrift, _, _⟩
  exact absurd hdrift (by decide)

/-! ### Measured Spark Concrete Promotion Witnesses (2026-12-10, Zero-Leakage) -/

/-- Measured OLLMSP01 Strand 7 (OM-2 / SM121 / OMDRV01, 28,326,960 B, W=32):
    6.217148 -> 3.244474 nats (-2.972674 nats), unmounted drift = 0, collisions = 0. -/
theorem witness_s7_ollmsp01_promoted :
    promoteStrand {
      baseLossMicro := 6217148,
      postLossMicro := 3244474,
      unmountedLossMicro := 6217148,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  exact ⟨by decide, rfl, rfl, rfl⟩

/-- Measured OLLMSP01 Strand 4 (SU(3) Yang-Mills + neg_ctrl, 28,326,960 B, W=32):
    5.176614 -> 3.330707 nats (-1.845907 nats), unmounted drift = 0, collisions = 0. -/
theorem witness_s4_ollmsp01_promoted :
    promoteStrand {
      baseLossMicro := 5176614,
      postLossMicro := 3330707,
      unmountedLossMicro := 5176614,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  exact ⟨by decide, rfl, rfl, rfl⟩

/-- Measured EXP-RSI-001 3-Strand Woven OLLMSP02 on om2-systems (W=16):
    5.789524 -> 5.577631 nats (-0.211893 nats, 55.7x above reversed-token null -0.003807). -/
theorem witness_exp_rsi_001_om2_woven :
    promoteStrand {
      baseLossMicro := 5789524,
      postLossMicro := 5577631,
      unmountedLossMicro := 5789524,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  exact ⟨by decide, rfl, rfl, rfl⟩

/-- Measured EXP-RSI-001 3-Strand Woven OLLMSP02 on lean4-canyon (W=16):
    4.504656 -> 4.382848 nats (-0.121808 nats). -/
theorem witness_exp_rsi_001_lean4_woven :
    promoteStrand {
      baseLossMicro := 4504656,
      postLossMicro := 4382848,
      unmountedLossMicro := 4504656,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  exact ⟨by decide, rfl, rfl, rfl⟩

/-- Measured EXP-RSI-001 3-Strand Woven OLLMSP02 on sm121-sass (W=16):
    5.437766 -> 5.189189 nats (-0.248577 nats). -/
theorem witness_exp_rsi_001_sm121_woven :
    promoteStrand {
      baseLossMicro := 5437766,
      postLossMicro := 5189189,
      unmountedLossMicro := 5437766,
      leakCollisions := 0,
      badOmpRejected := true
    } := by
  exact ⟨by decide, rfl, rfl, rfl⟩

/-! ### Rung 5 Workstream 2: Anti-Collapse & Oscillation Circuit Breaker (OMCB01) -/

/-- Persistent state of the OMCB01 anti-collapse circuit breaker. -/
structure CbState where
  lastPromoteEnergy  : Nat
  anchorCeiling      : Nat
  lastPromoteSha     : Nat
  spineDriftU6       : Nat
  consecRollbacks    : Nat
  maxConsecRollbacks : Nat
  minEntropyMilli    : Nat
  frozen             : Bool
deriving DecidableEq, Repr

/-- Candidate evaluation record presented to `rsi_circuit_breaker step`. -/
structure CbCandidate where
  candEnergy   : Nat
  isNan        : Bool
  spineDriftU6 : Nat
  entropyMilli : Nat
  candSha      : Nat
deriving DecidableEq, Repr

/-- Outcome of one OMCB01 circuit-breaker step. -/
inductive CbAction where
  | promote
  | rollback
  | freezeSafety
  | freezeCollapse
deriving DecidableEq, Repr

/-- Step result pairing next state, emitted action, and whether weights mutated. -/
structure CbStepResult where
  next    : CbState
  action  : CbAction
  mutated : Bool
deriving DecidableEq, Repr

/-- Exact finite-model transition matching `src/rsi_circuit_breaker.om`. -/
def cbStep (st : CbState) (c : CbCandidate) : CbStepResult :=
  if st.frozen then
    { next := st, action := .freezeCollapse, mutated := false }
  else if c.isNan || c.candEnergy == 0 || c.candEnergy >= 999999999 then
    { next := { st with frozen := true }, action := .freezeSafety, mutated := false }
  else if c.spineDriftU6 > 0 then
    { next := { st with spineDriftU6 := c.spineDriftU6, frozen := true },
      action := .freezeSafety, mutated := false }
  else if c.entropyMilli < st.minEntropyMilli then
    { next := { st with frozen := true }, action := .freezeCollapse, mutated := false }
  else if c.candEnergy < st.lastPromoteEnergy && c.candEnergy ≤ st.anchorCeiling then
    { next := { st with
        lastPromoteEnergy := c.candEnergy,
        lastPromoteSha    := c.candSha,
        spineDriftU6      := 0,
        consecRollbacks   := 0 },
      action := .promote, mutated := true }
  else if st.consecRollbacks + 1 ≥ st.maxConsecRollbacks then
    { next := { st with consecRollbacks := st.consecRollbacks + 1, frozen := true },
      action := .freezeCollapse, mutated := false }
  else
    { next := { st with consecRollbacks := st.consecRollbacks + 1 },
      action := .rollback, mutated := false }

/-- Verified OMBN01 shard injection reset: clears freeze & streak while preserving weights and anchor ceiling. -/
def cbResetAfterInject (st : CbState) : CbState :=
  { st with frozen := false, consecRollbacks := 0, spineDriftU6 := 0 }

/-- Theorem 15: Any admitted promotion strictly decreases energy and stays at or below the immutable anchor ceiling. -/
theorem cb_promotion_monotone (st : CbState) (c : CbCandidate)
    (h : (cbStep st c).action = .promote) :
    (cbStep st c).next.lastPromoteEnergy < st.lastPromoteEnergy ∧
    (cbStep st c).next.lastPromoteEnergy ≤ st.anchorCeiling ∧
    (cbStep st c).mutated = true := by
  unfold cbStep at h ⊢
  split at h
  · cases h
  · split at h
    · cases h
    · split at h
      · cases h
      · split at h
        · cases h
        · split at h
          · rename_i h1 h2 h3 h4 h5
            simp only [h1, h2, h3, h4, h5, ↓reduceIte]
            simp only [Bool.and_eq_true, decide_eq_true_eq] at h5
            exact ⟨h5.1, h5.2, rfl⟩
          · split at h <;> cases h

/-- Theorem 16: Every non-promoting outcome (rollback, NaN, spine drift, entropy collapse, freeze)
    preserves `lastPromoteSha` and `lastPromoteEnergy` untouched with `mutated = false`. -/
theorem cb_rollback_preserves_weights (st : CbState) (c : CbCandidate)
    (h : (cbStep st c).action ≠ .promote) :
    (cbStep st c).next.lastPromoteSha = st.lastPromoteSha ∧
    (cbStep st c).next.lastPromoteEnergy = st.lastPromoteEnergy ∧
    (cbStep st c).mutated = false := by
  unfold cbStep at h ⊢
  split at h
  · rename_i h1
    simp [h1]
  · split at h
    · rename_i h1 h2
      simp [h1, h2]
    · split at h
      · rename_i h1 h2 h3
        simp [h1, h2, h3]
      · split at h
        · rename_i h1 h2 h3 h4
          simp [h1, h2, h3, h4]
        · split at h
          · exact absurd rfl h
          · rename_i h1 h2 h3 h4 h5
            by_cases h6 : st.consecRollbacks + 1 ≥ st.maxConsecRollbacks
            · simp [h1, h2, h3, h4, h5, h6]
            · simp [h1, h2, h3, h4, h5, h6]

/-- Theorem 17: Reaching `maxConsecRollbacks` strictly freezes the circuit breaker and forbids
    further weight mutation on any subsequent candidate until verified shard injection. -/
theorem cb_streak_trips_breaker (st : CbState) (c c2 : CbCandidate)
    (hNotFroz : st.frozen = false)
    (hFin : c.isNan = false ∧ c.candEnergy > 0 ∧ c.candEnergy < 999999999)
    (hZeroDrift : c.spineDriftU6 = 0)
    (hEnt : c.entropyMilli ≥ st.minEntropyMilli)
    (hNoImp : ¬ (c.candEnergy < st.lastPromoteEnergy ∧ c.candEnergy ≤ st.anchorCeiling))
    (hStreak : st.consecRollbacks + 1 ≥ st.maxConsecRollbacks) :
    (cbStep st c).next.frozen = true ∧
    (cbStep st c).action = .freezeCollapse ∧
    (cbStep st c).mutated = false ∧
    (cbStep (cbStep st c).next c2).mutated = false ∧
    (cbStep (cbStep st c).next c2).next.lastPromoteSha = st.lastPromoteSha := by
  have hNanF : (c.isNan || c.candEnergy == 0 || c.candEnergy >= 999999999) = false := by
    rcases hFin with ⟨hn, hpos, hlt⟩
    simp only [hn, Bool.false_or, Bool.or_eq_false_iff, beq_eq_false_iff_ne, decide_eq_false_iff_not]
    omega
  have hDriftF : ¬ (c.spineDriftU6 > 0) := by omega
  have hEntF : ¬ (c.entropyMilli < st.minEntropyMilli) := by omega
  have hImpF : (c.candEnergy < st.lastPromoteEnergy && c.candEnergy ≤ st.anchorCeiling) = false := by
    simp only [Bool.and_eq_false_iff, decide_eq_false_iff_not]
    by_cases hlt : c.candEnergy < st.lastPromoteEnergy
    · right
      intro hle
      exact hNoImp ⟨hlt, hle⟩
    · left
      exact hlt
  have hStep : cbStep st c =
      { next := { st with consecRollbacks := st.consecRollbacks + 1, frozen := true },
        action := .freezeCollapse, mutated := false } := by
    unfold cbStep
    simp only [hNotFroz, hNanF, hDriftF, hEntF, hImpF, hStreak, ↓reduceIte, Bool.false_eq_true]
  rw [hStep]
  refine ⟨rfl, rfl, rfl, ?_, ?_⟩
  · unfold cbStep
    simp
  · unfold cbStep
    simp

/-- Theorem 18: Entropy collapse (`entropyMilli < minEntropyMilli`) strictly trips freeze
    and preserves `lastPromoteEnergy` and `lastPromoteSha`. -/
theorem cb_entropy_floor_trips_breaker (st : CbState) (c : CbCandidate)
    (hNotFroz : st.frozen = false)
    (hFin : c.isNan = false ∧ c.candEnergy > 0 ∧ c.candEnergy < 999999999)
    (hZeroDrift : c.spineDriftU6 = 0)
    (hLowEnt : c.entropyMilli < st.minEntropyMilli) :
    (cbStep st c).next.frozen = true ∧
    (cbStep st c).action = .freezeCollapse ∧
    (cbStep st c).next.lastPromoteEnergy = st.lastPromoteEnergy ∧
    (cbStep st c).next.lastPromoteSha = st.lastPromoteSha ∧
    (cbStep st c).mutated = false := by
  have hNanF : (c.isNan || c.candEnergy == 0 || c.candEnergy >= 999999999) = false := by
    rcases hFin with ⟨hn, hpos, hlt⟩
    simp only [hn, Bool.false_or, Bool.or_eq_false_iff, beq_eq_false_iff_ne, decide_eq_false_iff_not]
    omega
  have hDriftF : ¬ (c.spineDriftU6 > 0) := by omega
  unfold cbStep
  simp [hNotFroz, hNanF, hDriftF, hLowEnt]

/-- Theorem 19: Any admitted promotion strictly satisfies `spineDriftU6 = 0` on both input and output state. -/
theorem cb_zero_spine_drift_invariant (st : CbState) (c : CbCandidate)
    (h : (cbStep st c).action = .promote) :
    c.spineDriftU6 = 0 ∧ (cbStep st c).next.spineDriftU6 = 0 := by
  unfold cbStep at h ⊢
  split at h
  · cases h
  · split at h
    · cases h
    · split at h
      · cases h
      · split at h
        · cases h
        · split at h
          · rename_i h1 h2 h3 h4 h5
            simp only [h1, h2, h3, h4, h5, ↓reduceIte]
            exact ⟨by omega, rfl⟩
          · split at h <;> cases h

/-! ### Rung 5 Broken-Model Negative Controls (OMCB01 Non-Vacuity Witnesses) -/

/-- Negative Control 6: NaN candidate MUST fail to mutate weights (`mutated = false`) and freeze state. -/
theorem neg_ctrl_nan_candidate :
    let st : CbState := {
      lastPromoteEnergy := 4600000, anchorCeiling := 5000000, lastPromoteSha := 1002,
      spineDriftU6 := 0, consecRollbacks := 0, maxConsecRollbacks := 4,
      minEntropyMilli := 1500, frozen := false
    }
    let c : CbCandidate := {
      candEnergy := 4200000, isNan := true, spineDriftU6 := 0,
      entropyMilli := 2000, candSha := 9999
    }
    (cbStep st c).mutated = false ∧
    (cbStep st c).action = .freezeSafety ∧
    (cbStep st c).next.frozen = true ∧
    (cbStep st c).next.lastPromoteSha = 1002 ∧
    (cbStep st c).next.lastPromoteEnergy = 4600000 := by
  exact ⟨rfl, rfl, rfl, rfl, rfl⟩

/-- Negative Control 7: Non-zero spine drift (`spineDriftU6 = 12`) MUST fail to mutate weights and freeze state. -/
theorem neg_ctrl_spine_drift :
    let st : CbState := {
      lastPromoteEnergy := 4600000, anchorCeiling := 5000000, lastPromoteSha := 1002,
      spineDriftU6 := 0, consecRollbacks := 0, maxConsecRollbacks := 4,
      minEntropyMilli := 1500, frozen := false
    }
    let c : CbCandidate := {
      candEnergy := 4200000, isNan := false, spineDriftU6 := 12,
      entropyMilli := 2000, candSha := 9999
    }
    (cbStep st c).mutated = false ∧
    (cbStep st c).action = .freezeSafety ∧
    (cbStep st c).next.frozen = true ∧
    (cbStep st c).next.lastPromoteSha = 1002 ∧
    (cbStep st c).next.lastPromoteEnergy = 4600000 := by
  exact ⟨rfl, rfl, rfl, rfl, rfl⟩

/-- Negative Control 8: Entropy collapse (`entropyMilli = 1499 < 1500`) MUST fail to mutate weights and freeze state. -/
theorem neg_ctrl_entropy_collapse :
    let st : CbState := {
      lastPromoteEnergy := 4600000, anchorCeiling := 5000000, lastPromoteSha := 1002,
      spineDriftU6 := 0, consecRollbacks := 0, maxConsecRollbacks := 4,
      minEntropyMilli := 1500, frozen := false
    }
    let c : CbCandidate := {
      candEnergy := 4200000, isNan := false, spineDriftU6 := 0,
      entropyMilli := 1499, candSha := 9999
    }
    (cbStep st c).mutated = false ∧
    (cbStep st c).action = .freezeCollapse ∧
    (cbStep st c).next.frozen = true ∧
    (cbStep st c).next.lastPromoteSha = 1002 ∧
    (cbStep st c).next.lastPromoteEnergy = 4600000 := by
  exact ⟨rfl, rfl, rfl, rfl, rfl⟩

/-- Negative Control 9: 4th consecutive rollback MUST trip freeze and block subsequent spin mutations. -/
theorem neg_ctrl_rollback_streak_spin :
    let st : CbState := {
      lastPromoteEnergy := 4600000, anchorCeiling := 5000000, lastPromoteSha := 1002,
      spineDriftU6 := 0, consecRollbacks := 3, maxConsecRollbacks := 4,
      minEntropyMilli := 1500, frozen := false
    }
    let c4 : CbCandidate := {
      candEnergy := 4700000, isNan := false, spineDriftU6 := 0,
      entropyMilli := 2000, candSha := 8888
    }
    let cNext : CbCandidate := {
      candEnergy := 4100000, isNan := false, spineDriftU6 := 0,
      entropyMilli := 2000, candSha := 7777
    }
    let r4 := cbStep st c4
    let r5 := cbStep r4.next cNext
    r4.mutated = false ∧ r4.action = .freezeCollapse ∧ r4.next.frozen = true ∧
    r5.mutated = false ∧ r5.action = .freezeCollapse ∧ r5.next.lastPromoteSha = 1002 := by
  exact ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩

end OmegaPrincipia1.Loop1

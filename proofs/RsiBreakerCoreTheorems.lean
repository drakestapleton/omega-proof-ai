-- SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
-- Machine-checked Lean 4.36.0 proofs over mechanically lifted OSC1IR bytecode
-- of omega-proof-ai/src/rsi_breaker_core.om (OMCB01 circuit-breaker core).
-- Zero sorry, zero native_decide, standard Lean 4 core axioms only.

namespace RsiBreakerCoreLifted

theorem omir_identity_bound :
    omirSha256 = "faa9cb550720e64b73b0f6402227bacd0c88a69a045b7c98a4441174bb7636bf" := rfl

-- Theorem 1: cb_valid_energy (fn_0) accepts iff is_nan = 0, e != 0, and e < sentinel (zero traps).
theorem cb_valid_energy_exact (st : State) (e is_nan sentinel : UInt64) :
    (fn_0 16 st e is_nan sentinel).1 = st ∧
    (fn_0 16 st e is_nan sentinel).2 =
      if is_nan ≠ 0 then 0 else if e = 0 then 0 else if sentinel ≤ e then 0 else 1 := by
  simp only [fn_0, fn_0_exec, envSet, b2u, u2b]
  by_cases h1 : is_nan = 0 <;> simp [h1]
  by_cases h2 : e = 0 <;> simp [h2]
  by_cases h3 : sentinel ≤ e <;> simp [h3]

-- Theorem 2: cb_safety_code (fn_1) enforces frozen (72), invalid/drift (71), entropy floor (72).
theorem cb_safety_code_exact (st : State) (frozen valid_e drift_u6 ent_m min_ent : UInt64) :
    (fn_1 16 st frozen valid_e drift_u6 ent_m min_ent).1 = st ∧
    (fn_1 16 st frozen valid_e drift_u6 ent_m min_ent).2 =
      if frozen ≠ 0 then 72
      else if valid_e = 0 then 71
      else if drift_u6 ≠ 0 then 71
      else if ent_m < min_ent then 72
      else 0 := by
  simp only [fn_1, fn_1_exec, envSet, b2u, u2b]
  by_cases h1 : frozen = 0 <;> simp [h1]
  by_cases h2 : valid_e = 0 <;> simp [h2]
  by_cases h3 : drift_u6 = 0 <;> simp [h3]
  by_cases h4 : ent_m < min_ent <;> simp [h4]

-- Theorem 3: cb_decide_cand (fn_2) promotes (0) iff cand < last ∧ cand <= anchor, else freezes (72) iff consec+1 >= max_rb else rollback (10).
theorem cb_decide_cand_exact (st : State) (cand last anchor consec max_rb : UInt64) :
    (fn_2 16 st cand last anchor consec max_rb).1 = st ∧
    (fn_2 16 st cand last anchor consec max_rb).2 =
      if cand < last ∧ cand ≤ anchor then 0
      else if consec + 1 ≥ max_rb then 72
      else 10 := by
  simp only [fn_2, fn_2_exec, envSet, b2u, u2b]
  by_cases h1 : cand < last <;> simp [h1]
  · by_cases h2 : cand ≤ anchor <;> simp [h2]
    by_cases h3 : max_rb ≤ consec + 1 <;> simp [h3]
  · by_cases h3 : max_rb ≤ consec + 1 <;> simp [h3]

-- Theorem 4: cb_anchor_code (fn_3) rejects any invalid or anchor-regressing sealed_e with 71.
theorem cb_anchor_code_refuses_regression (st : State) (sealed_e anchor_e sentinel : UInt64)
    (hst : st.trapped = 0) (hreg : anchor_e < sealed_e) :
    (fn_3 24 st sealed_e 0 anchor_e sentinel).2 = 71 := by
  simp only [fn_3, fn_3_exec, fn_0, fn_0_exec, envSet, b2u, u2b]
  by_cases h2 : sealed_e = 0
  · simp [h2, hst]
  · by_cases h3 : sentinel ≤ sealed_e
    · simp [h2, h3, hst]
    · simp [h2, h3, hst, hreg]

-- Theorem 5: cb_promo_ratio (fn_4) never traps on wr = 0 and computes exact (wp * 1000) / wr.
theorem cb_promo_ratio_safe_and_exact (st : State) (wp wr : UInt64) :
    (fn_4 16 st wp wr).1 = st ∧
    (fn_4 16 st wp wr).2 = if wr = 0 then 0 else (wp * UInt64.ofNat 1000) / wr := by
  simp only [fn_4, fn_4_exec, envSet, b2u, u2b, udiv]
  by_cases h : wr = 0 <;> simp [h]

-- Broken-model negative control 1: NaN energy is NEVER accepted by cb_valid_energy.
theorem neg_ctrl_nan_never_valid (st : State) (e sentinel : UInt64) :
    (fn_0 16 st e 1 sentinel).2 ≠ 1 := by
  simp [fn_0, fn_0_exec, envSet, b2u, u2b]

-- Broken-model negative control 2: Non-zero spine drift NEVER passes safety check (must return 71 != 0).
theorem neg_ctrl_drift_never_passes (st : State) (valid_e ent_m min_ent : UInt64) :
    (fn_1 16 st 0 valid_e 1 ent_m min_ent).2 ≠ 0 := by
  simp only [fn_1, fn_1_exec, envSet, b2u, u2b]
  by_cases h : valid_e = 0 <;> simp [h]

-- Broken-model negative control 3: Anchor violation cand > anchor NEVER promotes (0) even if cand < last.
theorem neg_ctrl_anchor_breach_never_promotes (st : State) :
    (fn_2 16 st 95 100 94 0 4).2 ≠ 0 := by
  simp [fn_2, fn_2_exec, envSet, b2u, u2b]

#print axioms omir_identity_bound
#print axioms cb_valid_energy_exact
#print axioms cb_safety_code_exact
#print axioms cb_decide_cand_exact
#print axioms cb_anchor_code_refuses_regression
#print axioms cb_promo_ratio_safe_and_exact
#print axioms neg_ctrl_nan_never_valid
#print axioms neg_ctrl_drift_never_passes
#print axioms neg_ctrl_anchor_breach_never_promotes
end RsiBreakerCoreLifted

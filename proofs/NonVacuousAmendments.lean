/-!
SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
proofs/NonVacuousAmendments.lean

Standalone zero-Mathlib Lean 4 companion superseding two archived `h -> h`
tautological lemmas in upstream SHA-256-pinned files (which are left byte-untouched
to preserve immutable upstream manifests):
  1. `BcgTr35bLaw.sweep_loop_terminates` (archived stub in `bcg_tr/lean/BcgTr35bLaw.lean`)
     -> superseded by an explicit fuel-bounded recursive BCG-TR sweep loop `bcgSweep`
        with inductive termination, monotonicity, early zero-energy stop, strict-drop
        bound, and broken-model negative control `neg_ctrl_unbounded_sweep_exceeds_cap`.
  2. `OmegaProofMechanism.ns_cycle_decay_beats_derivative_loss` (archived stub in
     `experiments/navier_stokes_proof_training/lean/MechanismOracle.lean`)
     -> superseded by an explicit residual decay progression `sigmaNum j = 2 + j`
        (numerator of `(2 + j) / 10`), proving monotonicity, constructive existential
        overtaking for every derivative loss `K`, sharp threshold iff, and broken-model
        negative control `neg_ctrl_constant_decay_never_beats_large_K`.

Zero `sorry`, zero `native_decide`, zero warnings, standard core axioms only.
-/

namespace NonVacuousAmendments

-- ============================================================================
-- Part 1: Non-Vacuous BCG-TR Bounded Sweep-Loop Termination & Descent
-- ============================================================================

/-- One Lyapunov + cycle-guarded candidate update matching `bcg_tr/src/bcg_tr.om`. -/
def stepEnergy (bestE candE : Nat) (visited : Bool) : Nat :=
  if visited then bestE
  else if candE < bestE then candE
  else bestE

/-- Explicit fuel-bounded BCG-TR sweep loop returning `(finalEnergy, stepsExecuted)`.
    Stops immediately when `e = 0`, `fuel = 0`, or the proposal stream is exhausted. -/
def bcgSweep : Nat → Nat → List (Nat × Bool) → Nat × Nat
  | 0, e, _ => (e, 0)
  | _, 0, _ => (0, 0)
  | _, e, [] => (e, 0)
  | fuel + 1, e, (candE, vis) :: rest =>
    let e' := stepEnergy e candE vis
    let res := bcgSweep fuel e' rest
    (res.1, res.2 + 1)

/-- Number of strict energy drops executed by `bcgSweep`. -/
def bcgStrictDrops : Nat → Nat → List (Nat × Bool) → Nat
  | 0, _, _ => 0
  | _, 0, _ => 0
  | _, _, [] => 0
  | fuel + 1, e, (candE, vis) :: rest =>
    let e' := stepEnergy e candE vis
    let drop := if e' < e then 1 else 0
    drop + bcgStrictDrops fuel e' rest

theorem stepEnergy_le (bestE candE : Nat) (vis : Bool) :
    stepEnergy bestE candE vis ≤ bestE := by
  unfold stepEnergy
  cases vis <;> simp only [↓reduceIte, Bool.false_eq_true]
  · split <;> omega
  · exact Nat.le_refl bestE

/-- Genuine bounded termination: `bcgSweep` executes at most `maxIters` steps
    for ANY initial energy `e0` and ANY arbitrarily long proposal stream. -/
theorem bcgSweep_steps_le_maxIters :
    ∀ (maxIters e0 : Nat) (props : List (Nat × Bool)),
      (bcgSweep maxIters e0 props).2 ≤ maxIters := by
  intro maxIters
  induction maxIters with
  | zero =>
    intro e0 props
    simp [bcgSweep]
  | succ fuel ih =>
    intro e0 props
    cases e0 with
    | zero => simp [bcgSweep]
    | succ e =>
      cases props with
      | nil => simp [bcgSweep]
      | cons hd tl =>
        rcases hd with ⟨candE, vis⟩
        simp only [bcgSweep]
        have h := ih (stepEnergy (e + 1) candE vis) tl
        omega

/-- Genuine monotonicity across the full bounded sweep loop. -/
theorem bcgSweep_energy_monotone :
    ∀ (maxIters e0 : Nat) (props : List (Nat × Bool)),
      (bcgSweep maxIters e0 props).1 ≤ e0 := by
  intro maxIters
  induction maxIters with
  | zero =>
    intro e0 props
    simp [bcgSweep]
  | succ fuel ih =>
    intro e0 props
    cases e0 with
    | zero => simp [bcgSweep]
    | succ e =>
      cases props with
      | nil => simp [bcgSweep]
      | cons hd tl =>
        rcases hd with ⟨candE, vis⟩
        simp only [bcgSweep]
        have h1 := ih (stepEnergy (e + 1) candE vis) tl
        have h2 := stepEnergy_le (e + 1) candE vis
        omega

/-- Zero energy halts immediately with 0 additional oracle calls. -/
theorem bcgSweep_stops_at_zero (maxIters : Nat) (props : List (Nat × Bool)) :
    bcgSweep maxIters 0 props = (0, 0) := by
  cases maxIters <;> simp [bcgSweep]

/-- Total strict energy drops executed by `bcgSweep` cannot exceed `e0` OR `maxIters`. -/
theorem bcgSweep_strict_drops_bound :
    ∀ (maxIters e0 : Nat) (props : List (Nat × Bool)),
      bcgStrictDrops maxIters e0 props ≤ maxIters ∧
      bcgStrictDrops maxIters e0 props ≤ e0 := by
  intro maxIters
  induction maxIters with
  | zero =>
    intro e0 props
    simp [bcgStrictDrops]
  | succ fuel ih =>
    intro e0 props
    cases e0 with
    | zero => simp [bcgStrictDrops]
    | succ e =>
      cases props with
      | nil => simp [bcgStrictDrops]
      | cons hd tl =>
        rcases hd with ⟨candE, vis⟩
        simp only [bcgStrictDrops]
        have hrec := ih (stepEnergy (e + 1) candE vis) tl
        have hle := stepEnergy_le (e + 1) candE vis
        split <;> omega

/-- Broken-Model Negative Control 1: an unbounded sweep ignoring `maxIters`
    executes more than `maxIters` steps on a 4-proposal stream with `maxIters = 2`. -/
def brokenUnboundedSweepSteps (e0 : Nat) : List (Nat × Bool) → Nat
  | [] => 0
  | (candE, vis) :: rest =>
    if e0 = 0 then 0
    else 1 + brokenUnboundedSweepSteps (stepEnergy e0 candE vis) rest

theorem neg_ctrl_unbounded_sweep_exceeds_cap :
    let maxIters := 2
    let props : List (Nat × Bool) := [(72, false), (72, false), (72, false), (72, false)]
    brokenUnboundedSweepSteps 80 props > maxIters ∧
    (bcgSweep maxIters 80 props).2 ≤ maxIters := by
  decide

-- ============================================================================
-- Part 2: Non-Vacuous Navier-Stokes Cycle Residual Decay Progression
-- ============================================================================

/-- Numerator of residual decay exponent `sigma_j = (2 + j) / 10` (Prop 9.6). -/
def sigmaNum (j : Nat) : Nat := 2 + j

/-- Strict monotonicity of the cycle residual decay progression. -/
theorem ns_cycle_decay_strictly_increasing (j : Nat) :
    sigmaNum j < sigmaNum (j + 1) := by
  unfold sigmaNum
  omega

/-- Constructive overtaking theorem: for EVERY fixed derivative loss `K`, there exists
    an explicit cycle index `j0 = 10 * K` beyond which `sigma_j > K` (i.e. `10 * K < sigmaNum j`). -/
theorem ns_cycle_decay_eventually_exceeds (K : Nat) :
    ∃ j0 : Nat, ∀ j : Nat, j0 ≤ j → 10 * K < sigmaNum j := by
  refine ⟨10 * K, ?_⟩
  intro j hj
  unfold sigmaNum
  omega

/-- Exact sharp threshold equivalence valid for all `K, j : Nat`. -/
theorem ns_cycle_decay_sharp_threshold (K j : Nat) :
    10 * K < sigmaNum j ↔ 10 * K ≤ j + 1 := by
  unfold sigmaNum
  omega

/-- Broken-Model Negative Control 2: a broken constant-decay cycle (`sigma_j = 2/10`)
    can NEVER beat derivative loss `K = 1` at any cycle index `j`. -/
def brokenConstSigmaNum (_j : Nat) : Nat := 2

theorem neg_ctrl_constant_decay_never_beats_large_K :
    ∀ j : Nat, ¬ (10 * 1 < brokenConstSigmaNum j) := by
  intro j
  unfold brokenConstSigmaNum
  omega

#print axioms stepEnergy_le
#print axioms bcgSweep_steps_le_maxIters
#print axioms bcgSweep_energy_monotone
#print axioms bcgSweep_stops_at_zero
#print axioms bcgSweep_strict_drops_bound
#print axioms neg_ctrl_unbounded_sweep_exceeds_cap
#print axioms ns_cycle_decay_strictly_increasing
#print axioms ns_cycle_decay_eventually_exceeds
#print axioms ns_cycle_decay_sharp_threshold
#print axioms neg_ctrl_constant_decay_never_beats_large_K

end NonVacuousAmendments

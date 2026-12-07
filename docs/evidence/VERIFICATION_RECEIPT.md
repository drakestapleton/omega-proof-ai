# `omega-proof-ai` Cross-Platform Verification Receipt

```yaml
audit_metadata:
  repo: omega-proof-ai
  doi: "10.5281/zenodo.24755073"
  author: "Stapleton, M. Drake"
  orcid: "0009-0002-6890-7111"
  license_sha256: "c4cdd93ac70fe25b664c71dff5380032ad3d6b0b4474c43ad4d0edf7c7881fb2"
  lean4:
    files:
      - "bcg_tr/lean/BcgTr35bLaw.lean"
      - "experiments/navier_stokes_proof_training/lean/MechanismOracle.lean"
      - "proofs/NonVacuousAmendments.lean"
      - "proofs/VpVnpProofUnderstandingLaw.lean"
    substantive_theorem_count: 64
    archived_vacuous_stubs_excluded: 2
    sorry_count: 0
    native_decide_count: 0
    axioms: [propext, Classical.choice, Quot.sound]
    negative_control: "refuted (16/16 Lean 4 broken-model controls + live omc/lean/capsule tamper controls)"
    broken_model_controls: [neg_ctrl_compile_only_admits_wrong_exit, neg_ctrl_lean_without_sorry_guard_admits_cheating, neg_ctrl_lean_without_sig_guard_admits_wrong_theorem, neg_ctrl_unmonotone_accept_allows_regression, neg_ctrl_low_compile_penalty_breaks_hierarchy, neg_ctrl_no_cycle_guard_allows_duplicate_waste, neg_ctrl_ns_large_h_breaks_core_energy, neg_ctrl_ns_wrong_cross_coeff_fails, neg_ctrl_ns_cone_boundary_loses_positivity, neg_ctrl_ns_half_cube_overlaps, neg_ctrl_rh_complex_quad_violates_turan, neg_ctrl_broken_edge30_no_tour, neg_ctrl_eval_ones_F2_cannot_decide_tour, neg_ctrl_perm2_ne_det2_Int, neg_ctrl_unbounded_sweep_exceeds_cap, neg_ctrl_constant_decay_never_beats_large_K]
  gpu_silicon:
    verdict: "FULL_WORKLOAD_GPU_PASS"
    workload_kind: "transformer"
    layers: 40
    payload_bytes: 34700000000
    xid_delta: 0
```

## 1. Pure Seeded `OM-2` Static Hazard Audit (`omega-inspector scan --strict`)

| Source File | Verdict | Exit Code | Functions | Max Regs | Hazards (`reg_over`, `nested_new`, `unbounded_while`, `call_cycles`, `zeon_retry_trap`) |
|---|---|---:|---:|---:|---|
| `bcg_tr/src/bcg_tr.om` | `CLEAN` | `0` | `95` | `12` | `0 / 0 / 0 / 0 / 0` |
| `bcg_tr/src/bcg_tr_capsule.om` | `CLEAN` | `0` | `21` | `11` | `0 / 0 / 0 / 0 / 0` |
| `src/vpvnp_hc_example.om` | `CLEAN` | `0` | `14` | `10` | `0 / 0 / 0 / 0 / 0` |

## 2. Cross-Platform Verification Matrix (`sh verify.sh`)

| Check | MacBook Apple Silicon (`Darwin arm64`, Lean `4.32.2`) | DGX Spark (`Linux aarch64`, Lean `4.36.0`) |
|---|---|---|
| `bcg_tr_capsule.om` 672-byte `OMSC01` SHA-256 | `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab` (`PASS`, tamper byte 128 `rc=61`) | `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab` (`PASS`, tamper byte 128 `rc=61`) |
| `vpvnp_hc_example.om` output SHA-256 | `218c7e1f6d866686c74325ec6526ef3b5ab7385a0febb6244f5106794d6f21ce` (`PASS`, deleted-edge NC `tours=0`) | `218c7e1f6d866686c74325ec6526ef3b5ab7385a0febb6244f5106794d6f21ce` (`PASS`, deleted-edge NC `tours=0`) |
| `bcg_tr.om` static Linux AArch64 ELF compile | Cross-compiles cleanly (`rc=0`, `55,852-byte` ELF) | Rebuilds bit-exact `54,936-byte` ELF SHA-256 `ed3b5e97b6c690d95adaf599834dab239443c1bb904e6badd65eb3962733ac87` |
| Live `bcg-tr` E2E oracle loop (`phase1_e2e_test.py`) | Direct `omc` (`error 11` on infix) & `lean` (`rc=1` on `exact rfl`) negative controls PASS | Full live `bcg-tr` + real `omc` + real `lean 4.36.0` PASS (`bcg_cycles=1`, `bcg_regress=1`, `sorry` blocked `E=16`, final `E=0`) |
| `verify_bcg_tr.py` + `verify_bcg_tr_35b_skeptic.py` | `SKEPTIC_PASS` (`96/96` tasks, `0.74 ms`) | `SKEPTIC_PASS` (`96/96` tasks, `1.01 ms`) |
| Standalone Lean 4 (`BcgTr35bLaw.lean`, `MechanismOracle.lean`, `NonVacuousAmendments.lean`) | `PASS` (`52` substantive theorems, `13` `neg_ctrl_*`, `0 sorry`, `0 native_decide`; `NonVacuousAmendments.lean` `-DwarningAsError=true`) | `PASS` (`52` substantive theorems, `13` `neg_ctrl_*`, `0 sorry`, `0 native_decide`; `NonVacuousAmendments.lean` `-DwarningAsError=true`) |
| Mathlib Lean 4 (`VpVnpProofUnderstandingLaw.lean`) | `NOT_RUN` (requires Mathlib workspace) | `PASS` (`12` theorems, `3` `neg_ctrl_*`, `[propext, Classical.choice, Quot.sound]`, `0 sorry`, `0 native_decide`) |
| Zero-leakage split audits & `60/60` upstream `SHA256SUMS.txt` | `PASS` | `PASS` |

## 3. Archived Live 35B `q36-35b` Hardware Boundary

- **Scope:** `FULL_WORKLOAD_GPU_PASS`, `workload_kind=transformer`, `layers=40`, `payload_bytes=34700000000`, `XID_DELTA=0` (see `bcg_tr/receipts/BCG_TR_35B_RECEIPT.md`, `bcg_tr/receipts/live_om2_h2h.tsv`, `bcg_tr/receipts/live_lean_h2h.tsv`).
- **Results:** `OM-2` `2/64 -> 6/64` (`3.00×`), Lean 4 `9/32 -> 12/32` (`1.33×`), Combined `11/96 -> 18/96` (`1.64×`), `122` cycles blocked, `109` regressions blocked, `0/96` Lyapunov regressions, `0/96` AR wins.

## 4. Anti-Vacuity Disclosure (`proofs/NonVacuousAmendments.lean`)

Two archived `h -> h` tautological stubs in upstream SHA-256-pinned files are kept byte-untouched to preserve upstream manifests, excluded from substantive theorem counts (`64` substantive total), and superseded by genuine inductive/constructive theorems + 2 broken-model controls in `proofs/NonVacuousAmendments.lean` (`10` theorems: `1 []`, `1 [propext]`, `6 [propext, Quot.sound]`, `2 [propext, Classical.choice, Quot.sound]` across both Lean `4.32.2` and Lean `4.36.0`):
- `BcgTr35bLaw.sweep_loop_terminates` (L170) -> superseded by `bcgSweep_steps_le_maxIters`, `bcgSweep_energy_monotone`, `bcgSweep_stops_at_zero`, `bcgSweep_strict_drops_bound`, and `neg_ctrl_unbounded_sweep_exceeds_cap`.
- `OmegaProofMechanism.ns_cycle_decay_beats_derivative_loss` (L59) -> superseded by `ns_cycle_decay_strictly_increasing`, `ns_cycle_decay_eventually_exceeds`, `ns_cycle_decay_sharp_threshold`, and `neg_ctrl_constant_decay_never_beats_large_K`.

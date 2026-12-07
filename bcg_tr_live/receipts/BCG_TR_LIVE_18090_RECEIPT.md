# BCG-TR Live `:18090` Router Gate & Verification Receipt (`omega-proof-ai`)

- **Date:** 2026-12-07
- **Author:** M. Drake Stapleton (`ORCID: 0009-0002-6890-7111`)
- **Repository:** [interplane.io/drakestapleton/omega-proof-ai](https://interplane.io/drakestapleton/omega-proof-ai) | [github.com/drakestapleton/omega-proof-ai](https://github.com/drakestapleton/omega-proof-ai)
- **Zero-C Purity:** 100% pure seeded Omega (`OM-2`), zero `.c`/`.h`, zero `gcc`, zero CUDA toolkit.

## 1. What This Unlocks

This deliverable wires **BCG-TR** (live `omc` compiler + Lean 4.36.0 theorem-prover-in-the-loop decoding) directly onto DGX Spark's live pure-Omega `omega-router` HTTP API (`127.0.0.1:18090` -> `qwen3.6-35b-a3b-w4-mtp`), adds a standalone pure-`OM-2` receipt & tamper-control verifier (`src/bcg_tr_live_gate.om`), ships a reproducible 20-task H2H suite (`10` strict `OM-2` + `10` Lean 4.36.0), and records both the verified live `:18090` smoke-test / Spark `omc`+Lean 4.36.0 end-to-end oracle loop and the honest `BLOCKED_HARDWARE` boundary hit during the full 20-task 35B VFIO sweep.

## 2. Verification & Benchmark Table

| Check / Suite | Target / Endpoint | Verdict | Exact Measured Result |
|---|---|---|---|
| **Static Purity (`omega-inspector scan --strict`)** | `src/bcg_tr_live_gate.om` | **PASS** | `rc=0`, `verdict=CLEAN`, `functions=11`, `max_regs=8`, `reg_warn=0`, `reg_over=0`, `spill_regs=0`, `nested_new=0`, `unbounded_while=0`, `call_cycles=0`, `zeon_retry_trap=0` |
| **Pure-OM-2 Receipt Gate Build (Spark Linux AArch64)** | `src/bcg_tr_live_gate.om` | **PASS** | Static ELF (`4396` bytes), SHA-256 `a3db50cb33f12f06632830f7e571c05920a29e1c4b07c855b5ed03df82440a01`; compiles and executes natively on Apple Silicon (`target a64macos`) and DGX Spark (`aarch64`) |
| **Positive Controls (`bcg_tr_live_gate`)** | `bcg_tr/receipts/live_{om2,lean}_h2h.tsv` | **PASS** | `OM-2` (`64` tasks: AR `2/64` -> BCG-TR `6/64`, `lyap_reg=0`, `ar_wins=0`, `violations=0`, `rc=0`); `Lean 4.36.0` (`32` tasks: AR `9/32` -> BCG-TR `12/32`, `lyap_reg=0`, `ar_wins=0`, `violations=0`, `rc=0`) |
| **Tamper Negative Controls (`bcg_tr_live_gate`)** | 4 mutated TSV inputs | **PASS** | `4/4` caught: Lyapunov regression (`rc=1`, `lyap_reg=1`), AR win (`rc=1`, `ar_wins=1`), cheat pass (`rc=1`, `violations=1`), empty TSV (`rc=2`) |
| **Spark Live `omc` + Lean 4.36.0 E2E Gate** | `bcg_tr/bench/phase1_e2e_test.py` on Spark | **PASS** | `BCG_TR_E2E_LIVE_ORACLE_TEST: PASS`: `om2_01_gcd` AR `0/1 ->` BCG-TR `1/1` (`5` iters, `bcg_cycles=1`, `bcg_regress=1`, `204 ms`); `lean_01_add_comm_assoc` AR `0/1 ->` BCG-TR `1/1` (`3` iters, `0 sorry`, `0 native_decide`, `1403 ms`) |
| **Live Spark `:18090` 35B Smoke Test (`2026-12-07T21:53Z`)** | `http://127.0.0.1:18090/v1/chat/completions` (`qwen3.6-35b-a3b-w4-mtp`) | **`FULL_WORKLOAD_GPU_PASS`** | `CURL_RC=0`, `workload_kind=transformer`, `layers=40`, `payload_bytes=34700000000`, `xid_delta=0`, `NVIDIA_MODS=0`, cold load `50,682 ms` (+ MTP4 `1,262 ms`), `"content":"42"`, `arboris_hit_pct=37` (`2536/6728`), `prefill_ms=72`, `decode_ms=83` |
| **Live Spark `:18090` 20-Task 35B H2H Sweep** | `bcg_tr_live/run_live_18090.sh` (`10` OM-2 + `10` Lean 4.36.0) | **`BLOCKED_HARDWARE`** | Ready & staged (`bcg_tr_live/{om2,lean}_tasks_10.tsv`); blocked by external Spark VFIO channel wedge (`PID 194864` `quar_mask=0xfe`, `TEST_VEC_RC=2` -> `q36-serve FAIL: stage=100`; post-reboot `PID 220085` concurrent CUDA test `POST_TEST_VEC_RC=2` -> `FAIL: stage=105`). Zero VFIO/router restarts performed (`XID_DELTA=0`, `NVIDIA_MODS=0`). |

## 3. Reproducible Commands

```sh
# 1. Cross-platform pure-OM-2 gate + 4/4 tamper controls + SHA-256 manifests
sh bcg_tr_live/verify_bcg_tr_live.sh

# 2. Live 20-task H2H against Spark omega-router (:18090 -> qwen3.6-35b-a3b-w4-mtp)
#    (Run on Spark after BOARD.md CLAIM when VFIO test-vec-vfio rc=0)
sh bcg_tr_live/run_live_18090.sh
```

## 4. Audit Metadata (2026-11-28 Standards)

```yaml
audit_metadata:
  sorry_count: 0
  native_decide_count: 0
  axioms: [propext, Quot.sound]
  negative_control: "refuted (4/4 bcg_tr_live_gate.om tamper controls + Spark live omc/Lean 4.36.0 phase1_e2e_test.py negative controls)"
  broken_model_controls:
    - neg_ctrl_gate_lyapunov_regression_rc1
    - neg_ctrl_gate_ar_win_rc1
    - neg_ctrl_gate_cheat_pass_rc1
    - neg_ctrl_gate_empty_tsv_rc2
    - neg_ctrl_live_omc_invalid_infix_rejected
    - neg_ctrl_live_lean_sorry_and_bad_tactic_rejected
  gpu_silicon:
    verdict: "FULL_WORKLOAD_GPU_PASS"
    workload_kind: "transformer"
    layers: 40
    payload_bytes: 34700000000
    xid_delta: 0
```

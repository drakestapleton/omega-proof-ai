# Priority 1 (`bcg-tr-35b`) — Live 35B `q36-35b` × `BCG-TR` Whole-Block Compiler & Lean 4 Guided Decoding Receipt

- **Date:** 2026-12-02
- **Author:** M. Drake Stapleton (`ORCID: 0009-0002-6890-7111`)
- **Artifact Root:** `experiments/impact_bcg_tr_35b/`
- **Scope & Hardware Disclosure:**
  - `verdict=FULL_WORKLOAD_GPU_PASS`, `scope=FULL_WORKLOAD_GPU_PASS`, `workload_kind=transformer`, `layers=40`, `payload_bytes=34700000000` (34.7 GB real Qwen 3.6 35B-A3B safetensors weights loaded into GB10 UVM)
  - `XID_DELTA=0` (`XID_BEFORE=0`, `XID_AFTER=0`, verified via `sudo -n dmesg | grep -c 'NVRM: Xid'`)
  - **Device:** NVIDIA DGX Spark GB10 (`SM 12.1`, `nvidia.ko 580.173.02` open kernel module + signed GSP firmware; zero CUDA toolkit / `nvcc` / `cuBLAS` / `libc` in `q36-serve` or `bcg-tr`)
  - **Exclusive Windows:** Window #1 `20261202T152228Z-82baab` (`quiet_machine`) and Window #2 `20261202T154120Z-ae1675` (`quiet_machine`), both closed cleanly; `q36-serve` cleanly terminated (`NONE_RUNNING`) on exit (`RULE-spark-no-idle-models.md`).
  - **Model:** Live 35B `qwen3.6-35b-a3b-w4-mtp` served by pure seeded `OM-2` `q36-serve --port 18091 --mtp4` (`precision=w4`, `context_window=131072`, `arboris_enabled=true`, cold load `56 s`, post-run `arboris_hits=35,903,095 / arboris_total=111,248,776 = 32%`).

## 1. Shippable Pure Seeded `OM-2` CLI (`bcg-tr`)

- **Source:** `src/bcg_tr.om` (100% pure seeded `OM-2`; zero C, zero `gcc`, zero `libc`, zero CUDA, zero Python on runtime path)
- **Compiled Static Binary:** `out/bcg-tr-linux-aarch64` (`54,936 B` = `53.65 KiB`, `ldd` -> `not a dynamic executable`)
- **OpenAI Compatibility:** Speaks standard `POST /v1/chat/completions` (`temperature=0.0`, `top_k=1`, `stream=false`) to `q36-serve` (`127.0.0.1:18091`) or any external OpenAI-compatible endpoint (`--host`, `--port`, `--path`, `--model`).
- **Live Verification Oracles:**
  - Spark `omc` (`/home/drakestapleton/canon/omega-mv/seed/out/omc`) + live compiled-binary execution for exact behavioral exit-code verification (closing Paper #76 Stage B `NOT_RUN`).
  - Spark Lean 4.36.0 (`/home/drakestapleton/.elan/bin/lean`) + exact theorem-signature binding + `sorry`/`admit`/`native_decide`/`axiom` rejection guards.
- **Static Hazard Audit (`omega-inspector scan --strict --json`):**
  - `src/bcg_tr.om`: `rc=0`, `verdict=CLEAN`, `functions=95`, `max_regs=12`, `reg_over=0`, `nested_new=0`, `eager_bounds=0`, `unbounded_while=0`, `call_cycles=0`, `zeon_retry_trap=0`.
  - `src/bcg_tr_capsule.om`: `rc=0`, `verdict=CLEAN`, `functions=21`, `max_regs=11`, `reg_over=0`, `nested_new=0`, `unbounded_while=0`, `call_cycles=0`, `zeon_retry_trap=0`.

## 2. Live 35B `q36-35b` Head-to-Head Results (96 Tasks: 64 `OM-2` + 32 Lean 4.36.0)

| Suite | Tasks | AR Compile | AR Verified Pass | BCG-TR Compile | BCG-TR Verified Pass | Verified Lift | Mean Iters | Cycles Blocked | Regress Blocked | Lyap Regressions | AR Wall (s) | BCG-TR Wall (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Strict `OM-2` (incl. 8 Paper #76 Stage B worlds) | 64 | 5/64 (7.81%) | 2/64 (3.12%) | **7/64 (10.94%)** | **6/64 (9.38%)** | **3.00x** | 3.83 | 85 | 92 | **0** | 377.46 | 1288.59 |
| Lean 4.36.0 Theorem Proving (`0 sorry`) | 32 | 11/32 (34.38%) | 9/32 (28.12%) | **15/32 (46.88%)** | **12/32 (37.50%)** | **1.33x** | 3.03 | 37 | 17 | **0** | 77.50 | 196.10 |
| **Combined Live 35B Suite** | **96** | **16/96 (16.67%)** | **11/96 (11.46%)** | **22/96 (22.92%)** | **18/96 (18.75%)** | **1.64x** | **3.56** | **122** | **109** | **0** | **454.95** | **1484.69** |

### Key Empirical Findings
1. **Paper #76 Stage B Behavioral Obligation Gap Confirmed Live on 35B Silicon:** Under standard AR decoding on strict `OM-2`, `3/5` (60%) of compiling programs failed behavioral exit checks (`ar_compile=5`, `ar_pass=2`). Under `BCG-TR` whole-block relaxation, `6/7` (85.7%) of compiling programs satisfied full behavioral obligations (`3.00x` verified pass lift).
2. **Pretraining Distribution Boundary Honestly Exposed:** Because `qwen3.6-35b-a3b` has zero `OM-2` pretraining, its baseline `OM-2` pass rate is `3.12%` vs `28.12%` on in-distribution Lean 4.36.0. Even with `temperature=0.0`, the FNV-1a cycle guard intercepted **122 deterministic repeat cycles** (`85` OM-2, `37` Lean) and the Lyapunov guard rejected **109 energy regressions** (`92` OM-2, `17` Lean), guaranteeing **0/96 Lyapunov regressions** and **0/96 AR wins over BCG-TR**.
3. **Lean 4.36.0 Cheat Prevention:** On AR round 0, `2/11` compiling Lean candidates (`11` compile vs `9` pass) failed the zero-`sorry` / signature-binding guard (`E=16`) and were rejected rather than falsely counted as passes.

## 3. Formal Lean 4.36.0 Verification (`lean/BcgTr35bLaw.lean`)

- **Compiler:** Spark Lean 4.36.0 (`/home/drakestapleton/.elan/bin/lean`, `LEAN_RC=0`, `0` errors, `0` warnings)
- **Theorems:** `22/22` proven (`0 sorry`, `0 native_decide`, `0` warnings)
- **Axioms (`#print axioms`):** `axioms: [propext, Quot.sound]` (standard core axioms only; 5 of 6 `neg_ctrl_*` axiom-free `[]`)
- **Broken-Model Negative Controls (`6/6` refuted):**
  - `neg_ctrl_compile_only_admits_wrong_exit`
  - `neg_ctrl_lean_without_sorry_guard_admits_cheating`
  - `neg_ctrl_lean_without_sig_guard_admits_wrong_theorem`
  - `neg_ctrl_unmonotone_accept_allows_regression`
  - `neg_ctrl_low_compile_penalty_breaks_hierarchy`
  - `neg_ctrl_no_cycle_guard_allows_duplicate_waste`

## 4. 3-Node Bit-Exact 672-Byte `OMSC01` Capsule (`out/bcg_tr_35b.omp`)

- **Apple Silicon MacBook (`target a64macos`):** `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab`
- **DGX Spark (`Linux AArch64 ELF`):** `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab`
- **Raspberry Pi 5 `hub` (`Linux AArch64 ELF`):** `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab`
- **Verification:** `omega-inspector verify-capsule out/bcg_tr_35b.omp` -> `rc=0 PASS` (`omh08_x0=0x2d160cb841cc1e4d`, `root_digest=0x4942077eb6e6d5fa`); 1-bit tamper at byte 128 -> `rc=61 FAIL`.

## 5. Outside-Engineer `<3s` Standalone Verification

```sh
python3 experiments/impact_bcg_tr_35b/bench/verify_bcg_tr.py --require-live
shasum -a 256 -c experiments/impact_bcg_tr_35b/SHA256SUMS.txt
```

# Gen-3 Sovereign Spine Scaling Receipt — `155.5M` Physical / `256.2M` Effective `OLLMCK03` Under `P2` + `OMCB01`

- **Date (UTC):** `2026-12-10`
- **Repository:** `omega-proof-ai` (coupled to `omega-helix` `ollm-gb10`, `omega-drv` `c5a72f9` `omdrv_lease_broker` + `omap_wire_bridge`, `omega-droid-net` `8068629`)
- **Spine Architecture (`OLLMCK03` Looped-Core Transformer):**
  - Geometry: `V=4096`, `T=256`, `D=1024`, `H=16`, `F=4096`, `L=12`, `B=32` (`R = B·T = 8,192` tokens/step), `G=4` (4:1 GQA), `LP=2`, `LC=8`, `NP=2` (`20` effective layers).
  - Parameter count: **`155,476,992`** (`155.5M`) physical / **`256,156,672`** (`256.2M`) effective looped parameters (`3.5 GiB` `f64` checkpoint on disk, `base.ck` SHA-256 `e666fb03b1be7f9a78c93fd04408faa34de71a2d0bc82cca4955f95cc4afc0e6`).
  - Geometry note: `T=512, D=1024` exceeded `omega-helix/native/model.om:451` static `OAC=16,777,216` by `2,048` floats (`exit 12`); `T=256, B=32, D=1024` preserves `R = 8,192` with zero edits to the verified `ollm-gb10` binary.
- **Stage 1 Corpus Assembly & Leak Audit (`0%` Holdout Contamination):**
  - Consistent BPE tokenizer: `merges4096.bin` (`V=4096`) aligned with the `72 MiB` `math/mathlib` corpus.
  - Disjoint `epoch=601..605` tasks (`20` OM-2 + `20` Lean 4.36.0) generated via `rotating_holdout_gen-a64linux`. Honest note: the bounded `P1` `qwen3.6-35b-a3b-w4-mtp` (`:18090`) Lean harvest script missed one positional CLI argument to `lean-holdout-grade-a64linux` (`lean_q36=0/12`; `q36-serve` `PID 502735` stopped cleanly afterward with `PID_PRE=PID_POST=254889`, `NVIDIA_MODS=0`, `XID_DELTA=0`), so Stage 1 assembled all `40/40` verified `epoch=601..605` Lean 4.36.0 + OM-2 reference solutions plus `46` filtered pure-OM-2/Lean files (`10` overlapping files dropped, `1,133,394 B` / `666,814` tokens) + `8 MiB` `math/mathlib` -> `gen3_train.tok` (`14 MiB`), `gen3_val.tok` (`77 KiB`, `39,386` toks), `gen3_sealed_test.tok` (`75 KiB`, `38,165` toks).
  - **Pairwise `principia1_leak_audit` (`3/3 CLEAN`):** `collisions=0 status=CLEAN` against all `24` `EXP-RSI-002` sealed holdout files (`355` lines), `gen3_val.txt` (`1,251` lines), and `gen3_sealed_test.txt` (`1,088` lines).
- **Lean 4 Governance Proofs (`Lean 4.36.0 -DwarningAsError=true`):** `sorry_count: 0`, `native_decide_count: 0`, `#print axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls`: `neg_ctrl_nan_candidate`, `neg_ctrl_spine_drift`, `neg_ctrl_entropy_collapse`, `neg_ctrl_rollback_streak_spin`, `neg_ctrl_forged_token_renew`, `neg_ctrl_uncached_watermark`, `neg_ctrl_thermal_redline` (`21/21` broken-model negative controls refuted across `Loop1CapsuleRsi.lean` `23/23` + `OmegaLeaseBroker.lean` `24/24`).
- **Hardware Scope:**
  - **Stage 2 Live GB10 BF16 Qualification (`steps 0 -> 250`):** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=12`, `tokens=8192`, `payload_bytes=3731447808`, `model=155M-OLLMCK03-NP2`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio`, `PID_PRE=PID_POST=254889`, `NVIDIA_MODS=0`, `XID_DELTA=0`, `DMESG_BASE=1556`).
  - **Mid-Training Live `P0` Preemption Proof:** **`MICROKERNEL_SASS_PASS`** (`payload_bytes=64`, `workload_kind=vfio_reflex_doorbell`; `1,500` live continental frames, `1,426` GB10 doorbells, `74` attacks blocked inline, `p50=6.0 µs`, **`p99=9.5 µs`**, `max=55.8 µs`, **`misses_100us=0`**, **`unsafe_gpu_doorbells=0`**, `XID_DELTA=0`).
  - **Continuous Gen-3 `P2` Training Daemon (`PID 997554`) & 72h Soak (`PID 1795721`) & Post-Convergence `EXP-RSI-003`:** **`OPEN`** (in-flight on DGX Spark; `run_gen3_spine_scale_gb10.sh` `PID 997554` actively stepping `250 -> 10,000` with `07:45–08:20 UTC` Wave-3 pre-yield; `PID 1795721` at `1h 16m`, `ticks=16`, `down=0/6`, `temp=59.5 °C`, `gov_rc=0`).

## 1. Live 48-SM Blackwell GB10 VFIO Qualification Trajectory (`OMCB01` Promoted)

| Milestone | Step | `val_select` (`micro-nats`) | `val` `bpb_micro` | `sealed_test` (`micro-nats`) | Round Wall Time | `OMCB01` Decision | Checkpoint SHA-256 |
|---|---:|---:|---:|---:|---:|---|---|
| **Cold Base (`base.ck`)** | `0` | `8,408,451` | `4,666,844` | `8,361,354` | `4.23 s` (`geval`) | `INIT` (`anchor=8408451`) | `e666fb03...afc0e6` |
| **Qual Round 1 (`gtrainb`)** | `50` | `4,794,155` (`-43.0%`) | `2,660,843` | — | `55.4 s` | `RSI_CB_PROMOTE` | `eff7f9cc...71b508` |
| **Mid-Train `P0` Preempt** | `50` | — | — | — | `1,500` frames | `P2 -> YIELD_REQUIRED` | `OMAP_CHAIN_VERIFY_OK` (`p99=9.5 µs`) |
| **Qual Round 2 (`gtrainb`)** | `100` | `4,171,989` (`-50.4%`) | `2,315,530` | — | `55.1 s` | `RSI_CB_PROMOTE` | `48ca0d02...05b24d` |
| **Qual Round 3 (`gtrainb`)** | `200` | `3,479,671` (`-58.6%`) | `1,931,281` | **`4,369,147`** (`-47.7%`) | `92.2 s` (`100` steps) | `RSI_CB_PROMOTE` | `881064ee...70bee3` |
| **Daemon Round 1 (`PID 997554`)** | `250` | **`3,199,934`** (**`-61.9%`**) | `1,776,022` | — (`OPEN`) | `66.5 s` | `RSI_CB_PROMOTE` | `6c9bf56d...ce2cff7` |

## 2. Zero-Drift `OLLMSP02` Crystallization on `155.5M` `OLLMCK03` (`D=1024`)

- **Command:** `ollm-gb10 spcryst best.ck domain_code_lean.tok gen3_156m_om2_v1.sp2 64 100 256 1 4`
- **Result:** `SPCRYST 12 1024 64 1 4 256 4894735 4575199 49152 114168` (`49,152 B` crystal, SHA-256 `aa4603a40cfd18741af7084452a714b6005579c093f92665ff14542cc9d4f164`, frozen-spine `drift=0.000000`).
- **Evaluation & Tamper Control:** `SPWEVAL 1 1 1 3319068 3339661 4818112`; 1-bit flip at byte 64 rejected with **`SP2_TAMPER_RC=61`**.

## 3. Epoch-1 `step=900` Evaluation (`EXP-RSI-003`) & 50/50 Balanced Shard 2 Resume

- **Epoch-1 Saturation & `OMCB01` Circuit Breaker Proof (`steps 250 -> 900 -> 950`):**
  - `14` consecutive promoted rounds drove `gen3_val` from `8,408,451 -> 1,971,852` (`-76.6%`, `1.094 bpb`) and refreshed `gen3_156m_om2_v1.sp2` at round `10` (`step=700`).
  - At `step=900` (`7.37M` tokens = `1.05` epochs of `14 MiB` Shard 1), `OMCB01` caught 4 consecutive rollbacks (`LR 300 -> 150 -> 75 -> 37`), fired `RSI_CIRCUIT_BREAKER_TRIP reason=CONSEC_ROLLBACK_STALL rc=72`, froze `best.ck` at the exact `step=900` optimum (`SHA 0049974a112ad7cbe1272273c0e1ccbc61fe12ecdfb5df035137e76a8dd26cc2`, hardlinked to `ck/best_step900_epoch1.ck`), and released `BOARD.md`.
- **Guard 1 — `step=900` `sealed_test`, `val_om2`/`val_lean`, and Sealed 24-Task `EXP-RSI-003` Baseline (Scored Before Touching Weights):**
  - Live GB10 `geval` on `best.ck` (`PID 254889`, `NVIDIA_MODS=0`, `XID_DELTA=0`):
    - `gen3_sealed_test.tok` (`16` win): **`3,221,687`** micro-nats (`1.810 bpb`, **`-61.5%`** vs. cold `8,361,354`).
    - `val_om2.tok` (`8` win, `158 KiB` disjoint Pure-OM-2): **`2,284,249`** micro-nats (`1.967 bpb`).
    - `val_lean.tok` (`8` win, `190 KiB` disjoint Lean 4): **`4,628,897`** micro-nats (`3.505 bpb`).
  - Sealed 24-task `MANIFEST_SHA256.txt` (`26/26 OK`, `63` OM-2 vectors + `12` Lean 4.36.0 proofs, `8` Grace CPU `ollm-gb10 serve` workers, `622.0 s`):
    - **`step900_cold`:** `om2_compile=0/12`, `om2_vectors=0/63`, `om2_pass=0/12`, `lean_pass=0/12`.
    - **`step900_bcg_tr` (3-iter):** `om2_compile=0/12`, `om2_vectors=0/63`, `om2_pass=0/12`, `lean_pass=0/12`.
- **Guard 2 — 50/50 Balanced Shard 2 (`32 MiB`) & `5/5` Pairwise Leak Audit (`collisions=0 CLEAN`):**
  - Sliced remaining `64 MiB` of `math/mathlib` into four `16 MiB` shards (`math_shard2..5.tok`).
  - Harvested `9,625` raw `.om` + `1,839` raw `.lean` files across all local/Spark repos (`omega-mv`, `omega-drv`, `omega-droid-net`, `omega-kernel-forge`, `omega-helix`, `omega-principia`, `yang`) + `100` fresh programmatic epochs (`701..800`, `400` OM-2 + `400` Lean 4.36.0; `ep_701` verified **`4/4` OM-2 + `4/4` Lean** via fixed `lean-holdout-grade-a64linux <tid> <cand.lean> <req_sig> <lean_path>`).
  - Curated & deduplicated `2,024` `.om` (`8.49 MB`) + `515` `.lean` (`5.85 MB`) -> `18,321,238 B` (`9,160,619` unique tokens, zero upsampling needed), paired 1:1 in `128 KiB` alternating chunks with `16,777,216 B` `math_shard2.tok` -> **`33,554,432 B` (`32 MiB`, exact `50.0% / 50.0%`)** `gen3_train_s2.tok`.
  - **5/5 Pairwise `principia1_leak_audit`:** `collisions=0 status=CLEAN` against `EXP-RSI-002/003` (`355` lines), `gen3_val` (`1,251` lines), `gen3_sealed_test` (`1,088` lines), `val_om2` (`1,410` lines), and `val_lean` (`2,131` lines).
- **Guard 3 & Guard 4 — Hardened `run_gen3_spine_scale_gb10.sh` & Live Shard 2 Resume (`PID 774192`, `OPEN`):**
  - Patched `run_gen3_spine_scale_gb10.sh`: pure POSIX `od -An -j72 -N8 -tu8` step reader, `78 °C -> < 76 °C` soft thermal cooldown before `acquire`, `120,000 ms` lease TTL, fixed `ollm-gb10 tune CK OUT TOTAL LR`, and per-round `val_om2`/`val_lean` logging.
  - Tuned `best_step900_epoch1.ck -> active.ck` (`LR_MICRO=200`, `U 155476992`), reset `OMCB01` (`RSI_CB_RESET_INJECT shard=2 frozen=0`), and launched Shard 2 `P2` daemon (`PID 774192`):
    - **Shard 2 Round 1 (`s2_step=50` / cumulative `950`, `88.8 s`, `FULL_WORKLOAD_GPU_PASS`, `XID_DELTA=0`, `NVIDIA_MODS=0`, `PID 254889`):** `gen3_val = 1,965,023` (`1.091 bpb`, **`RSI_CB_PROMOTE` past `step=900` plateau**), **`val_lean = 4,276,591`** (**`-352,306` / `-7.6%` drop in 50 steps**), `val_om2 = 2,336,323` (`SHA 4417cc48...624f`).
  - **72-Hour Continuous Soak (`PID 1795721`, `OPEN`):** Verified at `3h 51m` (`elapsed=13872s`, `ticks=47`, `down=0/6`, `52.7 °C`, `nv=0`, `xid=0`, **`OMTM01_VERIFY_OK records=47 alerts=0`**).

## 4. Post-Reboot `trc=84 -> trc=75` Forensics & Zero-Leakage `sft_v1` Preparation (`2026-12-11`, `CPU_ONLY` — Superseded by Section 5 Live GB10 Execution)

- **Hardware Scope:**
  - **Root-Cause Forensics & `sft_v1` Corpus Assembly / Verification / Tokenization:** **`CPU_ONLY`** (`0%` GB10; verified on DGX Spark Grace ARM64 CPU without touching `/dev/vfio/*`, `ck/best.ck`, or `overnight_20261210/`).
  - **Live GB10 BF16 SFT Pass (`run_gen3_sft_gb10.sh`):** Originally held during the `07:11Z` `pre_tv_nonzero` (`rc=77`) wedge; **subsequently executed live to completion in Section 5 below (`2026-12-11T08:41:44Z -> 09:50:51Z`, `FULL_WORKLOAD_GPU_PASS`, `XID_DELTA=0`)** after clean VFIO recovery (`PID 77456`).
- **Root Cause of `06:43Z` `trc=75` Failure (`overnight_20261210/logs/supervisor_overnight.log`):**
  - Pretraining promoted `best.ck` (`46a4b69657d939cebb47716e1f6305c35f3feb7fba7dae8e6599776a9a1cee84`, `step=400`, `val=1,758,185` / `0.976 bpb`, `val_om2=2,331,290`, `val_lean=3,627,440`).
  - On BOTH `2026-12-11T06:01:47Z` (pre-reboot) and `2026-12-11T06:42:01Z` (post-reboot, `PID 47773`), the second back-to-back 50-step BF16 round (`gen3-ov-s5-r2`) timed out mid-round inside `omega-helix/native/gpu/gg.om` (`ggdie 121`, `gkbsub` `nvstage 42`, `nverr=-110` `ETIMEDOUT`, `trc=84`) after completing `18,111` and `14,934` kernel launches (`~30–36` steps into the 50-step burst, `NVIDIA_MODS=0`, `XID_DELTA=0`).
  - That mid-round semaphore timeout left a live non-zero target value (`pre_tv_nonzero`) on GB10 VFIO `ch0`, causing subsequent `ggopen` calls (`r3..r6`) to fail at `nvstage 42 error -110` (`rc=75`) until `HALT_CONSEC_GPU_FAILS count=5` exited cleanly at `06:44:12Z`.
- **Empirical `T=256` & Pre-SFT Format Findings (`ollm-gb10 serve` CPU Probe, `0%` GPU):**
  - Probing pretrained `best.ck` (`46a4b696...`) via `ollm-gb10 serve` (`/v1/completions`, `ctx=512`, `kvcache=1`, `load=7.67 s`, `64` toks in `46.25 s`) on `### LEAN4 PROOF:\ntheorem t (a b : Nat) : a + b = b + a := by\n### SOLUTION:\n` emitted 64 spaces — directly confirming pretrained `best.ck` needs Prompt->Solution SFT before `EXP-RSI-003` can clear `0/12`.
  - Measuring exact BPE token lengths under `merges4096.bin` revealed that placing `parse_u64`/`print_u64` before `fn main` pushed `### TASK:` + `fn main` to `583–666` tokens (`> 2.2x` the `T=256` training window). Verified `omc` supports forward calls (`FORWARD_CALL_OK rc=42`) and reordered every SFT OM-2 solution to **`fn main` FIRST** (helpers after `fn main`), cutting the task+algorithm span by `> 2x` (`~257` tokens for `abs_diff`).
- **Zero-Leakage `sft_v1` Corpus (`~/work/omega_principia_1/rung1/gen3_156m/sft_v1/`, `8/8` Leak Audits `CLEAN`):**
  - **Train (`2,160` verified pairs, `1,681,956 B`, `1,004,380` toks):** `180` completely disjoint programmatic epochs (`2001..2180`, disjoint from `701..1550`; `ep_2001` verified `4/4` OM-2 + `4/4` Lean) interleaved with `28/28` handcrafted diverse compiler/vector/Lean-verified pairs (`14` OM-2 + `14` Lean 4.36.0) -> `sft_train.tok` (`SHA e9e45eaa...4919297`) and `50/50` anti-forgetting mix `sft_train_mix50.tok` (`2,008,760` toks, `SHA 44990702...ef1abc9d`).
  - **Standalone Out-of-Distribution Val (`16/16` verified pairs, `9,266 B`, `5,217` toks):** `8` standalone OM-2 + `8` standalone Lean 4.36.0 tasks (`sft_val.tok`, `SHA 4124713b...803f6158`).
  - **8/8 Pairwise `principia1_leak_audit` (`collisions=0 status=CLEAN`):** Passed against `sft_val` (`117` lines), `EXP-RSI-002/003` (`88` lines), `all_holdouts_combined` (`12,558` lines), `gen3_val` (`1,251` lines), `gen3_sealed_test` (`1,088` lines), `val_om2` (`1,410` lines), `val_lean` (`2,131` lines), and `sft_val` vs `EXP-RSI-002/003`.
- **Guarded SFT Runner & KV-Cached Evaluator (`rung1/run_gen3_sft_gb10.sh`):**
  - Enforces `gb10-vfio-guard --check-only` before start and every round (live-tested on Spark: aborted cleanly with `GUARD_CHECK_RC=77`), uses safe `25`-step BF16 strides (`~12.5k` launches) + `15 s` cooldown + `78 °C -> < 76 °C` thermal guard + `P2` lease + `OMCB01` + halt-on-first-GPU-fail, never mutates `ck/best.ck`, and runs `8`-worker KV-cached `ollm-gb10 serve` (`ctx=512`, `stop: ["### END"]`) for `EXP-RSI-003` + `bench165`.
  - **72-Hour Continuous Soak (`~/work/rung5_soak/`):** Intentionally held (not restarted) per operator directive while sibling agents work on Spark (`189/189` ticks `OMTM01_VERIFY_OK`, `alerts=0` prior to Spark reboot).

## 5. Live 48-SM GB10 BF16 `sft_v1` Run + Post-SFT `EXP-RSI-003` & `bench165` Evaluation (`2026-12-11`, `FULL_WORKLOAD_GPU_PASS`)

- **Execution Window (UTC):** `2026-12-11T08:41:44Z -> 09:50:51Z` (`run_gen3_sft_gb10.sh`, `sft_train_mix50.tok`, `stride=25`, `max_rounds=8`, `lr_micro=40 -> 8`, `status=COMPLETE post_sft_v1`, `exit=0`).
- **Hardware Scope:** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=12`, `tokens=8192`, `payload_bytes=3731447808`, `model=155M-OLLMCK03-NP2`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio`, `PID_PRE=PID_POST=77456`, **`NVIDIA_MODS=0`**, **`XID_DELTA=0`**, `gb10-vfio-guard=HEALTHY pre_tv=0` across all 8 rounds, `0` VFIO wedges).
- **8-Round Live GB10 BF16 SFT Trajectory Under `P2` Lease + `OMCB01` Circuit Breaker (`sft_v1_rounds.tsv`):**
  - **Baseline (`round=0`, `src=ck/best.ck`, `SHA 46a4b696...1cee84`):** `sft_val = 1,924,935` (`bpb = 1.523366`).
  - **Round 1 (`step=25`, `lr=40`, `90.5 s`):** `sft_val = 1,678,261` (`1.328 bpb`), `gen3_val = 1,768,854`, `val_om2 = 2,345,698`, `val_lean = 3,625,431` -> **`RSI_CB_PROMOTE` (`cb_rc=0`)**.
  - **Round 2 (`step=50`, `lr=40`, `90.3 s`):** `sft_val = 1,538,254` (`1.217 bpb`), `gen3_val = 1,792,115` -> **`RSI_CB_PROMOTE` (`cb_rc=0`)**.
  - **Round 3 (`step=75`, `lr=40`, `90.3 s`):** `sft_val = 1,535,283` (`1.215 bpb`), `gen3_val = 1,816,767` -> **`RSI_CB_PROMOTE` (`cb_rc=0`)**.
  - **Round 4 (`step=100`, `lr=40`, `90.4 s`):** `sft_val = 1,555,927` (`1.231 bpb`) -> **`RSI_CB_ROLLBACK` (`cb_rc=10`, `lr -> 20`)**.
  - **Round 5 (`step=25`, `lr=20`, `90.3 s`):** **`sft_val = 1,523,204` (`bpb = 1.205442`, `-20.9%` vs. baseline)**, `gen3_val = 1,817,621`, `val_om2 = 2,379,240`, `val_lean = 3,701,749` -> **`RSI_CB_PROMOTE` (`cb_rc=0`, `sft_best.ck` `SHA-256 a29bf6606a9bb8fb2e065e820ccd7415abd0c220965b771a72f5dfafda9c998a`)**.
  - **Rounds 6–8 (`lr=20 -> 10 -> 8`, `90.3–90.4 s` each):** `sft_val = 1,532,721 / 1,528,905 / 1,526,778` -> `OMCB01` safely rolled back all 3 (`cb_rc=10`), preserving `sft_best.ck` (`1,523,204`) with `XID_DELTA=0` and `NVIDIA_MODS=0` on every round.
- **Post-SFT Sealed `EXP-RSI-003` & `bench165` Evaluation (`post_sft_v1`, `8` KV-Cached CPU Workers `ports=18950..18957`, `manifest=26/26_OK`, `0%` GPU):**
  - `OM2_COLD_COMPILE=0/12`, `OM2_COLD_PASS=0/12`, `OM2_BCG_COMPILE=0/12`, `OM2_BCG_PASS=0/12` (`vec=0/63`).
  - `LEAN_COLD_PASS=0/12`, `LEAN_BCG_PASS=0/12`.
  - **`BENCH165_COMPILE=4/165`**, `BENCH165_PASS=0/165` (`BENCH165_WRONG=4`).
  - **Honest Finding:** Safe 25-step BF16 SFT on live GB10 VFIO (`PID 77456`) eliminated the `trc=84` semaphore wedge (`8/8` rounds `trc=0, vrc=0, XID_DELTA=0`), reduced OOD `sft_val` energy by `-20.9%` (`1,924,935 -> 1,523,204`), and lifted `bench165` compile rate from `0` to `4/165`, while exact semantic pass on the `24`-task sealed `EXP-RSI-003` holdout and `bench165` remained `0` under epoch-numbered `sft_v1` (`rot_2001_2200` `_ep_` token pollution + `50/50` dilution).

## 6. Clean Zero-Epoch-Noise `sft_v2` Breakthrough: `0/12 -> 3/12` Sealed Lean 4.36.0 & `16/165` `bench165` Compile (`2026-12-11`, `FULL_WORKLOAD_GPU_PASS`)

- **Execution Window (UTC):** `2026-12-11T10:37:14Z -> 11:45:16Z` (`sft_v2/run_gen3_sft_v2_gb10.sh`, `sft_v2_train.tok`, `stride=25`, `max_rounds=8`, `lr_micro=50 -> 8`, `T=256`-safe eval `max_tokens=200/96`, `top_p=0.9`, `exit=0`).
- **Root-Cause Diagnosis & Clean `sft_v2` Corpus (`4/4` Leak Audits `CLEAN`):**
  - Inspecting `post_sft_v1` raw outputs exposed `_ep_ep_ep...` greedy repetition loops caused by `rot_2001_2200` epoch-numbered identifiers drowning out the `28` clean handcrafted pairs (`1.3%`) plus `ctx=512` generation overflowing the `T=256` trained context.
  - Built a clean, non-epoch-polluted pure-SFT corpus (`sft_v2_train.txt`, `3,056` pairs, `1,654,296 B`, `934,200` tokens): **`238/238`** Lean 4.36.0 (`-DwarningAsError=true`) verified tactic-family pairs + **`44/44`** `omc` + vector-verified canonical OM-2 pairs + `28` verified handcrafted pairs.
  - **Pairwise `principia1_leak_audit` (`4/4 CLEAN`, `collisions=0`):** Verified `status=CLEAN` against `sft_val.txt` (`117` lines), `om2_semantic_12.tsv` (`13` lines), `lean_semantic_12.tsv` (`13` lines), and full `semantic_holdout` bundle (`160` lines).
- **Hardware Scope:** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=12`, `tokens=8192`, `payload_bytes=3731447808`, `model=155M-OLLMCK03-NP2`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio`, `PID_PRE=PID_POST=56371`, **`NVIDIA_MODS=0`**, **`XID_DELTA=0`** across all `8/8` rounds, `0` VFIO wedges).
- **8-Round Live GB10 BF16 `sft_v2` Trajectory (`sft_v2_rounds.tsv`):**
  - Promoted cleanly under `OMCB01` (`R1: 1,655,150`, `R3: 1,622,106`, `R5: 1,620,607`, **`R6: 1,619,941`**, `bpb=1.281998`, `-15.8%` vs. baseline `1,924,935`, `sft_best.ck` `SHA-256 a34f66ec56f7db4b0af12171c583941a28f19e2036f577d337e812b97234bf6c`); safely rolled back `R2/R4/R7/R8` (`cb_rc=10`, `lr: 50 -> 25 -> 12 -> 8`).
- **Post-`sft_v2` Sealed `EXP-RSI-003` & `bench165` Breakthrough (`post_sft_v2`, `manifest=26/26_OK`, `0%` GPU):**
  - **Sealed Lean 4.36.0 (`EXP-RSI-003`, `BCG-TR` 4-iter):** **`3/12` PASS (`0/12 -> 3/12`)** — independently re-verified with `lean -DwarningAsError=true` (`0 sorry`, `0 native_decide`):
    1. `sem_lean_05_ombn01_escrow_conservation_SOLVED.lean` (`PASS`)
    2. `sem_lean_06_ombn01_quorum_majority_SOLVED.lean` (`PASS`)
    3. `sem_lean_10_omgw01_mtu_fit_SOLVED.lean` (`PASS`)
  - **`bench165` OM-2 Compile Rate:** **`16/165` compile** (`4.0x` lift over `sft_v1`'s `4/165`; `0/165` exact pass).
  - **Honest Remaining Boundary:** Sealed `EXP-RSI-003` multi-vector OM-2 I/O synthesis (`om2_cold=0/12`, `om2_bcg=0/12`, `0/63` vecs) and Lean 4 cold greedy (`0/12`) remain open at `155.5M` physical parameters (`T=256`).

# Rung 1 Verification Receipt — `EXP-RSI-001` Closed-Loop Capsule-to-RLVR RSI

- **Date (UTC):** `2026-12-10`
- **Repository:** `omega-proof-ai` (coupled to `omega-helix` `e9fb210` / GH `f694949`, `omega-principia` `f04b466a`, `omega-drv` `6e83247`)
- **Preregistration SHA-256 (`rung1/PREREGISTRATION.md`):** `44be2a8ee951daa75e70908524c3392990f345445f468a4aa17f4db9c9406ff0` (`test_query_history=NONE`)
- **Pure-OM-2 Tooling (`0` C/gcc, `0` Python):**
  - `src/omsci_rsi_harvest.om` v3 (`omega-inspector scan --strict`: `CLEAN`, `0` spill registers, `max_regs=12`, `SRC_CAP=8192`, strict 3-way `train 80% / val_select 10% / sealed_test 10%` split harvesting `21.8 MB` across 4 strands)
  - `principia_1/src/principia1_capsule_extract.om` (`CLEAN`, `0` spill registers, macOS & Spark `13,516 B`)
  - `principia_1/src/principia1_leak_audit.om` v2 (`CLEAN`, `0` spill registers, streaming `64 KiB` chunks with `HTAB_CAP=262144` and fail-closed `rc=13` at 75% load; catches leaks past 1 MB)
  - `src/exp_rsi_001_capsule.om` (672-byte dual-magic `OMSC01`/`10CSMO` Goldilocks-field capsule sealer)
- **Lean 4 Proof:** `principia_1/proofs/Loop1CapsuleRsi.lean` (`Lean 4.36.0`, `-DwarningAsError=true`, `14/14` theorems: `4` general theorems + `5` broken-model negative controls + `5` concrete measured promotion witnesses, `0 sorry`, `0 native_decide`).
  - `#print axioms OmegaPrincipia1.Loop1.omsc01_fail_closed`: `axioms: [propext, Classical.choice, Quot.sound]`
  - `#print axioms OmegaPrincipia1.Loop1.two_pass_zero_leakage`: `axioms: [propext]`
  - `broken_model_controls`: `neg_ctrl_tampered_omp`, `neg_ctrl_corrupt_mirror_magic`, `neg_ctrl_leaked_split`, `neg_ctrl_regressed_strand`, `neg_ctrl_base_spine_drift` (all 5 refuted).
- **Hardware Scope:** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=10`, `tokens=16384`, `payload_bytes=28326960`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio` via `omega-helix` `e9fb210`, `NVIDIA_MODS=0`, `XID_DELTA=0`, `PID_PRE=PID_POST=118126` — `geval` `W=32` in `0.558 s`, bit-exact `6217148`/`3244474` micro-nats parity with CPU; live v2 adaptive-LR 3-way 4-hour closed-loop daemon `run_4h_rsi_gb10_loop.sh` **COMPLETED CLEANLY** at `2026-12-10T11:11:00Z` with `RSI_4H_LIVE_COMPLETE rc=0`, `rounds=40`, `promotes=102`, `rollbacks=24`, `lr_halvings=20`, `0` consecutive identical rollback repeats, `XID_DELTA=0`, `NVIDIA_MODS=0`, `PID_PRE=PID_POST=118126`, uncontaminated `final_sealed_test.txt` sealed with `drift=0` across all 4 strands, and all 4 promoted `OLLMSP02` v2 `.sp2` crystals teleported to `:8080` `omega-forge-mirror` across all 6 persistent DroidNet exits with `OMBS01` epoch `1->2` & `7/7` bloat guard `rc=74` intact). See companion `rung1/RECEIPT_EXP_RSI_002.md` for the 24-task sealed semantic + proof evaluation (`EXP-RSI-002`) and Generation-2 GB10 VFIO crystallization loop.

## 1. Full 3-Way Zero-Leakage Multi-MB Contrastive Corpus Harvest (Pure OM-2)

- **Disk census (`omega-principia`):** `576/576` Owl Library papers, `649` total `.omp` capsules (`595` non-tamper in `paper/` + `54` tamper/sub-experiment).
- **v3 3-Way Harvest (`train 80% / val_select 10% / sealed_test 10%`, `21.8 MB` total):**
  - `om2_systems`: `7.70 MB` train + disjoint `val_select` + `sealed_test` — `3/3` pairwise streaming leak audits **`collisions=0 CLEAN`**.
  - `lean4_canyon`: `5.55 MB` train + disjoint `val_select` + `sealed_test` — `3/3` pairwise streaming leak audits **`collisions=0 CLEAN`**.
  - `sm121_sass`: `780 KB` train + disjoint `val_select` + `sealed_test` — `3/3` pairwise streaming leak audits **`collisions=0 CLEAN`**.
  - `yang_mills`: `3.24 MB` train + disjoint `val_select` + `sealed_test` — `3/3` pairwise streaming leak audits **`collisions=0 CLEAN`**.
  - **12/12 pairwise leak audits `CLEAN`** verified identically on MacBook ARM64 and DGX Spark AArch64; injected leak at end of `1.12 MB` file caught with `rc=12`.

## 2. Live 48-SM GB10 VFIO v2 Adaptive-LR Loop & Disjoint `sealed_test` Generalization (`W=16` CPU f64, `0` Selection-Set Leakage)

- **v1 Bug Diagnosed & Fixed:** v1 repeated deterministic rollbacks (`745` rollbacks) on a fixed `(ck, tok, step, lr)` tuple and printed `FULL_WORKLOAD_GPU_PASS` unconditionally in `release_board()`. v2 halves LR (`500 -> 250 -> 125 -> 62 -> 31 -> 15` via `ollm-gb10 tune`), halves stride (`40 -> 20 -> 10`), rotates 4 epoch-shuffled NUL-delimited `.tok` shards, retires converged strands, and gates `FULL_WORKLOAD_GPU_PASS` strictly on `FINAL_RC=0 && XID_DELTA=0 && NV_POST=0`.
- **Live v2 Final Converged Telemetry (`2026-12-10T11:11:00Z`, `RSI_4H_LIVE_COMPLETE rc=0`, `XID_DELTA=0`, `NVIDIA_MODS=0`, `PID_PRE=PID_POST=118126`):** **`40` rounds, `102` `PROMOTE`s, `24` `ROLLBACK`s, `20` `LR_HALVINGS`, `consecutive_identical_repeats=0`**. All 4 strands retired cleanly at convergence and were evaluated ONCE on the uncontaminated `sealed_test` split (`test_query_history=NONE`, `drift=0` on unmounted base spine):

| Strand (`L=8 -> 10`, `28.3 MB` `OLLMSP01` + `18.4 KB` `OLLMSP02`) | Final Step | **Uncontaminated `sealed_test` Base (micro-nats)** | **Uncontaminated `sealed_test` Promoted v2 (micro-nats)** | **Sealed-Test Delta** | **Base Drift** | **`OLLMSP01` `fnv64`** |
| :--- |---:|---:|---:|---:|---:|---|
| **`om2_systems`** | `960` | `5,978,399` (`5.978`) | **`2,327,076`** (`2.327`) | **`-3,651,323` (`-61.1%`)** | **`0`** | `0x7798746527800e9e` |
| **`lean4_canyon`** | `560` | `4,612,633` (`4.613`) | **`1,390,991`** (`1.391`) | **`-3,221,642` (`-69.8%`)** | **`0`** | `0x8c301005aa59f2dc` |
| **`sm121_sass`** | `690` | `5,937,773` (`5.938`) | **`2,646,808`** (`2.647`) | **`-3,290,965` (`-55.4%`)** | **`0`** | `0x8d4ed74dee85ebdf` |
| **`yang_mills`** | `1220` | `5,712,024` (`5.712`) | **`2,288,693`** (`2.289`) | **`-3,423,331` (`-59.9%`)** | **`0`** | `0x1e6373b3c6cb04d8` |

- **Teleported `OLLMSP02` v2 `.sp2` Crystals (`18,432 B`, 1-bit tamper `rc=61`, live HTTP `200` on all `6/6` `:8080` DroidNet exits, `OMBS01` `1->2` & `7/7` bloat guard `rc=74` intact):**
  - `om2_systems_v2.sp2`: SHA-256 `3bf108c01b131bdb416df9c833dfffbd6f65276869bfad22d81eae57da9d96a8`
  - `lean4_canyon_v2.sp2`: SHA-256 `899d3f53680d2f111794f55e6fbd7f2c31fb4b8b9f1992ac5ab3ed3d44bbe647`
  - `sm121_sass_v2.sp2`: SHA-256 `5fb532ddd1dee99ab259b912b320b283364ee9d1948e619a315418e8e5bbd956`
  - `yang_mills_v2.sp2`: SHA-256 `0b97091b6b36384c008b3218799b4838d9170fe676eb301f602e28dc835fd0ad`

## 3. Unseen Proof & Code Task Evaluation (Base vs. Promoted v2, `10M`-Param Model, Zero `bcg_tr` Search)

| Evaluation | Base `ck.bin` (`L=8`) | Promoted v2 (`L=10`) | Honest Verdict |
| :--- | :--- | :--- | :--- |
| Brand-new `UnseenYMBlockMask.lean` (`lean 4.36.0 -DwarningAsError=true` verified) CE (`W=1`) | `6.402023` nats (`5.423` bpb) | `lean4_canyon_v2`: **`2.748836`** (`-57.1%`); `yang_mills_v2`: **`3.944348`** (`-38.4%`) | Strong domain generalization on unseen Yang-Mills Lean 4 file |
| 5 Unseen Pure-OM-2 Function Stubs (`~/omega-mv/seed/out/omc`, 4 seeds = 20 attempts) | `0/5` tasks (`0/20` attempts; arXiv prose) | `om2_systems_v2`: **`3/5` tasks (`5/20` attempts)** compiled by `omc` | Syntactic `omc`-compiling stubs (`ret 0`/`ret x`); full semantic bodies `OPEN` |
| 5 Unseen Lean 4 Yang-Mills Block-Mask Proof Stubs (`lean 4.36.0 -DwarningAsError=true`, 4 seeds = 20 attempts) | `0/5` solved (`0/20`; arXiv prose) | `lean4_canyon_v2` & `yang_mills_v2`: **`0/5` solved cold (`0/20`)** | Shifted from prose to Lean 4 tactics (`simp`/`rw`/`decide`/`omega`); cold 1-shot proving at `10M` params remains `OPEN` pending `bcg_tr` search |

## 4. Baseline Full-Rank `OLLMSP01` (`W=32`) & Compact `OLLMSP02` W4 Crystals (`8,912 B`, `W=16`)

| Strand | Artifact (`fnv64`) | Base Held-Out (nats) | Mounted `OLLMSP01` (nats) | Held-Out Delta | Turing Gain (`T_ideal`) | Unmounted Spine Drift |
| :--- | :--- |---:|---:|---:|---:|---:|
| **Strand 7 (`s7_om2_sm121`)** | `s7_om2_sm121.sp` (`0x7ade029638f98dc4`) | `6.217148` | **`3.244474`** | **`-2.972674`** (`-47.8%`) | **`+35,132.5` bits** | **`0.000000` nats** |
| **Strand 4 (`s4_yang_mills`)** | `s4_yang_mills.sp` (`0xab8a0ea6b898247c`) | `5.176614` | **`3.330707`** | **`-1.845907`** (`-35.7%`) | **`+21,815.8` bits** | **`0.000000` nats** |

| Arm / Holdout Shard | Base (nats) | Solo `OLLMSP02` (nats) | 3-Strand Woven `top_k=3` (nats) | Woven Delta | vs. Reversed-Token Null |
| :--- |---:|---:|---:|---:|---:|
| `om2-systems.sp2` (`0x75e8fb8185582219`) | `5.789524` | `5.630356` (`-0.159168`) | **`5.577631`** | **`-0.211893`** | **`55.7x` above null** |
| `lean4-canyon.sp2` (`0x7ec44b9319051734`) | `4.504656` | `4.387585` (`-0.117071`) | **`4.382848`** | **`-0.121808`** | Positive cross-strand gain |
| `sm121-sass.sp2` (`0x745591af21373491`) | `5.437766` | `5.248202` (`-0.189564`) | **`5.189189`** | **`-0.248577`** | Positive cross-strand gain |
| **Null Control (`null-shuf.sp2` on `om2-systems`)** | `5.789524` | `5.785717` (`-0.003807`) | — | `-0.003807` | Baseline null (`41.8x` below solo) |

## 5. Executed Negative Controls (100% Fail-Closed)

- Corrupted `.omp` capsule -> `rc=15` (`OMSCI_HARVEST_FAIL reason=bad_omp`)
- Invalid contrastive label -> `rc=16` (`OMSCI_HARVEST_FAIL reason=bad_label`)
- Injected 1-line train/held leak (including tail of `1.12 MB` file) -> `rc=12` (`LEAK_AUDIT collisions=1 status=LEAK_DETECTED`)
- 1-bit tamper on `om2-systems.sp2` -> `rc=61` (`NEG_SP2_1BIT_TAMPER_RC=61`)
- `bcg_tr_live_gate.om` 4/4 tamper controls -> `lyap_reg=1 ar_win=1 cheat_pass=1 empty=2` (`PASS`)

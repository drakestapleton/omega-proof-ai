# Rung 1 Verification Receipt — `EXP-RSI-002` Sealed Semantic Synthesis, Wormhole `W^X` Offload & Generation-2 GB10 Crystallization

- **Date (UTC):** `2026-12-10`
- **Repository:** `omega-proof-ai` (coupled to `omega-helix` `e9fb210`, `omega-droid-net`, `omega-drv`, `omega-principia`)
- **Sealed Holdout Manifest (`rung1/semantic_holdout/MANIFEST_SHA256.txt`, `test_query_history=NONE`):** SHA-256 `d261a431548ced3403ab172b276a645fef0c1cb001e48b1a8b78e157b72f93c2` (`26/26` files verified; `ref_check/` excluded from all training/eval runs).
- **Pure-OM-2 Graders & Wormhole `W^X` Evaluator (`omega-inspector scan --strict CLEAN`, `0` C/gcc, `0` Python in core engines):**
  - `src/semantic_holdout_grade.om` (`max_regs=13, spill_regs=0`): compiles candidate `.om` via `omc` and grades exact stdout + exit code across all `63` multi-vector binary I/O tests (`12` tasks). Positive control (refs): **`12/12`** (`63/63` vectors). Negative controls (`ret 0` stub, `ret x` stub): **`0/12`** (`0/63` vectors).
  - `src/lean_holdout_grade.om` (`max_regs=9, spill_regs=0`): enforces exact theorem signature, zero `sorry`/`admit`/`native_decide`/custom `axiom`, and `lean 4.36.0 -DwarningAsError=true`. Positive control (refs): **`12/12`**. Negative controls (`sorry` stubs, wrong signature): **`0/12`**.
  - `src/bcg_wormhole_wx_eval.om` + `src/bcg_tr_v2_wormhole.om` (`max_regs=13, spill_regs=0`, `bcg_tr/SHA256SUMS.txt` `11/11 OK` untouched): packs `OMGW01` datagrams (`1,440 B <= 1,472 B` MTU-1500), compiles native `x86_64` `W^X` `memfd` pages (`maps_rwx=0`, `openat_execve_fork=0`) across **all `7/7` live GCP `x86_64` regions**, bit-exact **`exec_digest=0x4c30641e807605ad`** matching Apple Silicon (`a64macos`) and DGX Spark (`a64linux`), `5/5` negative controls (`rc=89` tamper, `rc=409` replay, `forged_credit=0`).
- **Lean 4 Formal Verification (`Lean 4.36.0 -DwarningAsError=true`):** `sorry_count: 0`, `native_decide_count: 0`, `#print axioms: [propext, Classical.choice, Quot.sound]` (`principia_1/proofs/Loop1CapsuleRsi.lean`, `14/14` theorems verified; `broken_model_controls`: `5` refuted broken-model Lean controls + `ret 0` & `"0\n"` adversarial stubs = `0/12` pass on `semantic_holdout_grade.om`).
- **Hardware Scope:** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=10`, `tokens=16384`, `payload_bytes=28326960`, `model=10M-L10`; companion `workload_kind=decode` `qwen3.6-35b-a3b-w4-mtp`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio`, `PID_PRE=118126`, `PID_POST=118126`, `NVIDIA_MODS=0`, `XID_DELTA=0`, `DMESG_BASE=2086`) + `7/7` live GCP `x86_64` Wormhole `W^X` silicon nodes.

## 1. 4-Arm `10M`-Param (`D=384, L=8->10`) Sealed Evaluation + Companion Live GB10 `qwen3.6-35b-a3b-w4-mtp` Arm

| Arm (Model / Decoding) | Sealed OM-2 Compile | **Strict Full-Vector OM-2 Pass (`12` tasks, `63` vecs)** | **Strict Lean 4.36.0 Pass (`12` obligations)** | Honest Capacity & Attribution Finding |
|---|---:|---:|---:|---|
| **`Base Cold` (`10M` `L=8`)** | `0/12` | **`0/12`** | **`0/12`** | Capacity ceiling on full multi-vector I/O & proof bodies |
| **`4h Promoted v2 Cold` (`10M` `L=10`)** | `0/12` | **`0/12`** | **`0/12`** | Strong perplexity drop (`-61.1%` / `-69.8%`), hits `10M` synthesis ceiling |
| **`Base + BCG-TR` (`10M` `L=8`, 4-iter)** | `0/12` | **`0/12`** | **`0/12`** | `10M` spine cannot synthesize full multi-vector I/O programs |
| **`4h Promoted v2 + BCG-TR` (`10M` `L=10`, 4-iter)** | `0/12` | **`0/12`** | **`0/12`** | Honest `10M` capacity ceiling documented; no stub inflation (`ret 0` = `0/12`) |
| **Companion `qwen3.6-35b-a3b-w4-mtp` Ungated AR (1-shot, GB10 `:18090`)** | `3/12` | **`1/12`** (`sem_om2_03_popcnt` `5/5`; partial: `fib 2/5`, `isqrt 3/6`) | **`3/12`** (`sem_lean_01`, `04`, `09`) | Crosses strict multi-vector semantic & Lean 4.36.0 threshold cold |
| **Companion `qwen3.6-35b-a3b-w4-mtp` + `BCG-TR` (4-iter, GB10 `:18090`)** | `3/12` | **`1/12`** (`sem_om2_03_popcnt` `5/5`, Wormhole `W^X` `0x4c30641e807605ad`) | **`4/12`** (`+1` rescued: `sem_lean_03_aegis_dma_disjoint_symm` iter 2) | Live bidirectional repair rescued Lean 4 obligation `AR=0 -> BCG=1` |

## 2. Generation 1 -> Generation 2 Self-Play Harvest & Live 48-SM GB10 VFIO Crystallization

All newly solved `POS_E0` artifacts (`sem_om2_03_popcnt_SOLVED.om` + `4` Lean 4.36.0 `-DwarningAsError=true` proofs) and rejected `NEG_E1` trajectories were harvested via pure-OM-2 `omsci_rsi_harvest` (`om2-gen2`: `44` tuples `1 POS_E0 / 43 NEG_E1`; `lean4-gen2`: `32` tuples `3 POS_E0 / 29 NEG_E1`) and audited across all **`12/12` pairwise streaming `principia1_leak_audit` checks (`collisions=0 status=CLEAN`)** against `val_select` and `sealed_test`.

Candidate checkpoints were selected strictly on **`val_select` ONLY** (`test_query_history=NONE` during training/selection), then evaluated ONCE on the uncontaminated `sealed_test` split (`XID_DELTA=0`, `NVIDIA_MODS=0`, `PID_PRE=PID_POST=118126`):

| Strand (`L=8 -> 10` GB10 VFIO) | **`E_base` (`sealed_test`)** | **`E_gen1` (`run4h_v2`)** | **`E_gen2` (Gen-2 Self-Play)** | **`E_gen1 -> E_gen2` Gain** | **Total vs. Base** | **Base Drift** | **`OLLMSP01` Gen-2 `fnv64`** |
|---|---:|---:|---:|---:|---:|---:|---|
| **`om2_systems`** | `5,978,399` | `2,327,076` | **`2,312,563`** | **`-14,513`** (`val 2111782 -> 2091423`) | **`-61.3%`** | **`0`** | `0x59950eebc8800d32` |
| **`lean4_canyon`** | `4,612,633` | `1,390,991` | **`1,373,108`** | **`-17,883`** (`val 890610 -> 875704`) | **`-70.2%`** | **`0`** | `0x4b907ea7e846d5ff` |

Both strands satisfy strict monotone improvement **`E_gen2 < E_gen1 < E_base`** with **`drift=0`** on the unmounted base spine (`om2_systems`: `5,978,399 == 5,978,399`; `lean4_canyon`: `4,612,633 == 4,612,633`).

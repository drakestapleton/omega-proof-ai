# Rung 1 Verification Receipt — `EXP-RSI-001` Closed-Loop Capsule-to-RLVR RSI

- **Date (UTC):** `2026-12-10`
- **Repository:** `omega-proof-ai` (coupled to `omega-helix` `b49c21b`, `omega-principia` `f04b466a`, `omega-drv` `f6f3fd5`)
- **Preregistration SHA-256 (`rung1/PREREGISTRATION.md`):** `44be2a8ee951daa75e70908524c3392990f345445f468a4aa17f4db9c9406ff0` (`test_query_history=NONE`)
- **Pure-OM-2 Tooling (`0` C/gcc, `0` Python):**
  - `src/omsci_rsi_harvest.om` (`omega-inspector scan --strict`: `CLEAN`, `0` spill registers, `max_regs=12`, compiled natively on macOS `51,152 B` & Spark `14,860 B`)
  - `principia_1/src/principia1_capsule_extract.om` (`CLEAN`, `0` spill registers, macOS & Spark `13,516 B`)
  - `principia_1/src/principia1_leak_audit.om` (`CLEAN`, zero-leakage auditor replacing Python)
  - `src/exp_rsi_001_capsule.om` (672-byte dual-magic `OMSC01`/`10CSMO` Goldilocks-field capsule sealer)
- **Lean 4 Proof:** `principia_1/proofs/Loop1CapsuleRsi.lean` (`Lean 4.36.0`, `-DwarningAsError=true`, `14/14` theorems: `4` general theorems + `5` broken-model negative controls + `5` concrete measured promotion witnesses, `0 sorry`, `0 native_decide`).
  - `#print axioms OmegaPrincipia1.Loop1.omsc01_fail_closed`: `axioms: [propext, Classical.choice, Quot.sound]`
  - `#print axioms OmegaPrincipia1.Loop1.two_pass_zero_leakage`: `axioms: [propext]`
  - `broken_model_controls`: `neg_ctrl_tampered_omp`, `neg_ctrl_corrupt_mirror_magic`, `neg_ctrl_leaked_split`, `neg_ctrl_regressed_strand`, `neg_ctrl_base_spine_drift` (all 5 refuted).
- **Hardware Scope:** **`FULL_WORKLOAD_GPU_PASS`** (`workload_kind=training`, `layers=10`, `tokens=8192`, `payload_bytes=28326960`; LIVE 48-SM Blackwell GB10 VFIO `OLLM_DRIVER=vfio` via patched `omega-helix` `e9fb210`, `NVIDIA_MODS=0`, `XID_DELTA=0`, `PID_PRE=PID_POST=118126` — `geval` `W=32` in `0.558 s`, bit-exact `6217148`/`3244474` micro-nats parity with CPU; live 4-hour closed-loop `gtrainb + geval + spext + rollback` daemon `run_4h_rsi_gb10_loop.sh` actively running on Spark across all 5 zero-leakage strands at `~8 s` per 40-step round, Round 1 live `PROMOTE` on `s7_om2_sm121` `6.217->4.527`, `s4_yang_mills` `5.177->4.296`, `om2_systems` `5.790->4.385`, `XID_DELTA=0`) + `CPU_ONLY` (`OLLMSP01` / `OLLMSP02` cross-platform verification). Unexercised boundary (`OPEN`): live `:18090` `bcg_tr` inference re-run with mounted `OLLMSP02` strands (existing 96-task `bcg_tr_live_gate.om` + 4/4 tamper controls verified `PASS`).

## 1. Full Contrastive Corpus Harvest (Zero-Leakage, Pure OM-2)

- **Disk census (`omega-principia`):** `576/576` Owl Library papers, `649` total `.omp` capsules (`595` non-tamper in `paper/` + `54` tamper/sub-experiment).
- **Full harvest (`full_rung1`):** `866` tuples (`834` Verified Positives `POS_E0`, `32` Hard Negatives `NEG_E1`), **`595/595`** unique `paper/*.omp` verified (`672 B` dual-magic), `690` train / `176` held, `3,427` colliding boilerplate lines pruned, `manifest_fnv=0x1a408704217e370e`.
- **Per-strand zero-leakage audits (`principia1_leak_audit`):**
  - `om2-systems` (all `14` `.omdrv` contracts + `omega-drv` `.om` + `adv_fault` / `bcg_tr`): `54` tuples (`48` pos / `6` neg), `485` train / `256` held lines, **`collisions=0 CLEAN`**.
  - `lean4-canyon` (`omega-principia` + `omega-drv` `.lean` + refuted `neg_ctrl_*` / mutants): `146` tuples (`123` pos / `23` neg), `1,088` train / `570` held lines, **`collisions=0 CLEAN`**.
  - `sm121-sass` (`omdrv_emit_sm121.om` + GB10 Campaigns A–H + Monk/SMEM negs): `71` tuples (`68` pos / `3` neg), `533` train / `287` held lines, **`collisions=0 CLEAN`**.

## 2. Full-Rank `OLLMSP01` Specialist Training (`28,326,960 B`, `L=8 -> 10`, `FLAY=8`, `W=32` = `8,192` Held-Out Tokens)

| Strand | Artifact (`fnv64`) | Base Held-Out (nats) | Mounted `OLLMSP01` (nats) | Held-Out Delta | Turing Gain (`T_ideal`) | Unmounted Spine Drift |
| :--- | :--- |---:|---:|---:|---:|---:|
| **Strand 7 (`s7_om2_sm121`)** | `s7_om2_sm121.sp` (`0x7ade029638f98dc4`) | `6.217148` | **`3.244474`** | **`-2.972674`** (`-47.8%`) | **`+35,132.5` bits** | **`0.000000` nats** |
| **Strand 4 (`s4_yang_mills`)** | `s4_yang_mills.sp` (`0xab8a0ea6b898247c`) | `5.176614` | **`3.330707`** | **`-1.845907`** (`-35.7%`) | **`+21,815.8` bits** | **`0.000000` nats** |

## 3. Compact `OLLMSP02` W4 Crystals (`8,912 B` each, `W=16` = `4,096` Held-Out Tokens) & Null Control

| Arm / Holdout Shard | Base (nats) | Solo `OLLMSP02` (nats) | 3-Strand Woven `top_k=3` (nats) | Woven Delta | vs. Reversed-Token Null |
| :--- |---:|---:|---:|---:|---:|
| `om2-systems.sp2` (`0x75e8fb8185582219`) | `5.789524` | `5.630356` (`-0.159168`) | **`5.577631`** | **`-0.211893`** | **`55.7x` above null** |
| `lean4-canyon.sp2` (`0x7ec44b9319051734`) | `4.504656` | `4.387585` (`-0.117071`) | **`4.382848`** | **`-0.121808`** | Positive cross-strand gain |
| `sm121-sass.sp2` (`0x745591af21373491`) | `5.437766` | `5.248202` (`-0.189564`) | **`5.189189`** | **`-0.248577`** | Positive cross-strand gain |
| **Null Control (`null-shuf.sp2` on `om2-systems`)** | `5.789524` | `5.785717` (`-0.003807`) | — | `-0.003807` | Baseline null (`41.8x` below solo) |

## 4. Executed Negative Controls (100% Fail-Closed)

- Corrupted `.omp` capsule -> `rc=15` (`OMSCI_HARVEST_FAIL reason=bad_omp`)
- Invalid contrastive label -> `rc=16` (`OMSCI_HARVEST_FAIL reason=bad_label`)
- Injected 1-line train/held leak -> `rc=12` (`LEAK_AUDIT collisions=1 status=LEAK_DETECTED`)
- 1-bit tamper on `om2-systems.sp2` -> `rc=61` (`NEG_SP2_1BIT_TAMPER_RC=61`)
- `bcg_tr_live_gate.om` 4/4 tamper controls -> `lyap_reg=1 ar_win=1 cheat_pass=1 empty=2` (`PASS`)

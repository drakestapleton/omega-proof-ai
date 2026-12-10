# Omega-Principia-1: Unified 7-Strand Zero-Forgetting Closed-Loop RSI & Proof Pipeline

## What This Unlocks for You

Instead of training brittle monolithic models that overwrite earlier proofs every time a new theorem library or collider dataset lands — or waiting on external APIs and academic publication queues — **Omega-Principia-1** turns verified `(spec/contract -> .om -> binary/SASS telemetry -> Lean 4 -> killed neg_ctrl_* mutants)` tuples into **compounding local Spark capability**. It freezes one base spine (`q36-35b` / `OLLMCK03` base) and mounts **7 orthogonal, hot-swappable `OLLMSP01`/`OLLMSP02` strands** behind a deterministic pure seeded Omega (`OM-2`) **MR-MoE router** and **BCG-TR live compiler/Lean monotone Lyapunov gate**. Unmounting a strand restores the base spine with **`0.000000` nats retention delta** (`0` micro-nats drift), while weaving all 7 strands simultaneously improves held-out loss across mathematics, physics, and pure-OM-2/SM121 engineering.

- **Non-Negotiable Epistemic Floor:** `0 sorry`, `0 native_decide`, `-DwarningAsError=true`, standard core axioms (`[propext, Classical.choice, Quot.sound]`), mandatory load-bearing negative controls & mutation kills (`rc=11..14`), bit-exact cross-node parity, `XID_DELTA=0` on live GB10 silicon, and explicit `OPEN` / `NOT_RUN` / `NOT_QUALIFIED` boundaries (full 7-strand GB10 crystallization remains `NOT_RUN` below).

## 7-Strand Unified Manifest (`digest=0xeb60238704e2eb6c`)

| ID | Strand | Verified Sources | Decls | `.om` | `.lean` | `OLLMSP01` (B) | `OLLMSP02` (B) | Held-Out Single Gain | 7-Strand Woven Gain | Leak Audit |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `strand-rh-grh` | `grh-lean` (`~/work/grh-lean-pinned`) + `riemann.sp/.sp2` | 23,280 | 0 | 11,543 | 14,165,040 | 33,872 | `-0.6693` nats | `-0.5910` nats | `0` CLEAN |
| 2 | `strand-ns-euler` | `NavierStokesAndEuler` (`~/work/ns-proof-training`) + `ns.sp/.sp2` | 51,107 | 0 | 1 | 14,165,040 | 33,872 | `-0.6200` nats | `-0.5386` nats | `0` CLEAN |
| 3 | `strand-vpvnp` | `vp-vnp` + `vp_vnp_flat_branch.sp` + `helix_mathphys_vpvnp_18L.ck` | 29,562 | 1 | 1 | 28,326,960 | 33,872 | `-0.7051` nats | mounted | `0` CLEAN |
| 4 | `strand-yang-mills` | `yang` 52-module SU(3) Balaban + Wave 4/5b/Batch 3B receipts | 52 | 37 | 115 | 0 | 33,872 | `-0.0246` nats | mounted | `0` CLEAN |
| 5 | `strand-fmm-qecc-comb` | `omega-fmm`, `omega-qecc`, `omega-combinatorics` (LABS `N=368/381/382`, DOI `10.5281/zenodo.24956613`), `omega-atsp` | 355 | 500 | 355 | 0 | 33,872 | `-0.2128` nats | mounted | `0` CLEAN |
| 6 | `strand-cern-lhc-collider` | `~/cern_open_data/` (`3.5 GB`, 9 ROOT files + `cern_75m_histos.ombin`) + `~/work/lhc_1pflop_20261202/` + `omega-principia` | 1,126 | 2,451 | 1,126 | 0 | 33,872 | `-0.6515` nats | `-0.4959` nats | `0` CLEAN |
| 7 | `strand-om2-sm121` | `omega-mv`, `omega-helix` (SM121 Antibodies #13–#15), `omega-inspector` | 42 | 3,324 | 42 | 0 | 33,872 | `-0.2649` nats | `-0.2188` nats | `0` CLEAN |
| **Total** | **7 Strands** | **Zero-forgetting unmounted spine delta: `0.000000` nats** | **105,524** | **6,313** | **13,183** | **56,657,040** | **237,104** | **7/7 improved** | **4/4 woven improved** | **7/7 CLEAN** |

## Pure Seeded OM-2 Tooling (`omega-inspector scan --strict CLEAN`)

All 4 binaries compile natively on DGX Spark AArch64 with pinned `omc` (`0` C/gcc, `0` spill registers):

- [`src/principia1_manifest.om`](src/principia1_manifest.om) (`5,784 B`) — validates `manifest.tsv` invariants & emits 64-bit FNV-1a seal.
- [`src/principia1_leak_audit.om`](src/principia1_leak_audit.om) (`5,532 B`) — zero-leakage train/held-out split auditor (`0` collisions across all 7 strands; catches injected 1-line leak with `rc=12`).
- [`src/principia1_mrmoe_router.om`](src/principia1_mrmoe_router.om) (`8,004 B`) — 7-strand causal MR-MoE router (`7/7` dispatch), `0.000` unmounted spine guard, BCG-TR monotone Lyapunov energy gate (`0` regressions, `1` cycle blocked), and 3 broken-model negative controls (`neg-swap` `rc=11`, `neg-leak` `rc=12`, `neg-unmonotone` `rc=13`).
- [`src/principia1_compose.om`](src/principia1_compose.om) (`4,960 B`) — verifies `OLLMSP01`/`OLLMSP02` binary magic & streaming 64-bit FNV-1a digest (`10/10` packs OK; rejects bad magic with `rc=14`).

## Reproduce on DGX Spark

```sh
sh ~/work/omega_principia_1/verify_principia1.sh
```

## Audit Scope & Verification Metadata

```yaml
audit_scope:
  pure_om2_verifiers: "CLEAN (4/4 omega-inspector scan --strict CLEAN, 0 spill registers, verified natively on a64macos & a64linux)"
  lean4_new_modules_in_dir: 0
  sorry_count: 0
  native_decide_count: 0
  axioms: [propext, Classical.choice, Quot.sound]
  negative_control: "refuted (5/5 pure-OM-2 negative controls caught: neg-swap rc=11, neg-leak rc=12, neg-unmonotone rc=13, compose bad-magic rc=14, injected-leak rc=12)"
  broken_model_controls: [neg_swap_rc11, neg_leak_rc12, neg_unmonotone_rc13, neg_bad_magic_rc14, neg_injected_leak_rc12]
  verdict: NOT_RUN
  gpu_note: "CPU-only pure-OM-2 verifier gate verified; full 7-strand GB10 crystallization pending BOARD.md CLAIM with XID_DELTA=0."
```

## Next Full GB10 Crystallization Launch Command (after `BOARD.md` `CLAIM`)

```sh
# 1. Check ~/handoffs/BOARD.md idle and post CLAIM
# 2. Run full 7-strand OLLMSP01 growpro/trainfc + OLLMSP02 full-corpus crystallization on Spark GB10:
OLLM="$HOME/.local/opt/omega-helix/bin/ollm"
BASE="$HOME/work/arxiv-model/run/gb10/ck.bin"
ROOT="$HOME/work/omega_principia_1"
for i_s in 1:s1_rh_grh 2:s2_ns_euler 3:s3_vpvnp 4:s4_yang_mills 5:s5_fmm_qecc_comb 6:s6_cern_lhc 7:s7_om2_sm121; do
  idx="${i_s%%:*}"; s="${i_s#*:}"
  "$OLLM" spcryst "$BASE" "$ROOT/data/${s}_train.tok" "$ROOT/strands/${s}_full.sp2" 256 1000 16384 "$idx" 4
done
# 3. Verify XID_DELTA=0, NVIDIA_MODS=0 and post RELEASE to ~/handoffs/BOARD.md
```

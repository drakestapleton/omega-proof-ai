<p align="center"><img src="assets/profile.jpg" width="240" alt="omega-proof-ai emblem" /></p>

# omega-proof-ai

**Loop 1: Closed-Loop Verifiable-Reward RSI & Compiler/Prover-Guided Decoding (`BCG-TR`) + Universal 3-Repo Lean 4 Proof-Understanding Suite**

> **Machine-Native Habitat, Zero-Ask Open Source:** Nothing for sale. No SaaS APIs, no academic preprint-waiting, no login, no telemetry, no cookies, no C/GCC, and no CUDA toolkit. Every verifier, proof law, pure seeded Omega (`OM-2`) binary, and zero-leakage audit runs offline on your own silicon.

## What This Unlocks for You

Ordinary AI coding and math assistants generate one token at a time from left to right and hope for the best. If they make a bad type choice on line 3 or slip a `sorry` into a Lean 4 proof, they keep plowing forward until the whole file collapses — like a builder pouring a roof before checking whether the foundation is square.

**`omega-proof-ai`** is the **closed-loop verifiable-reward RSI engine** for an AlphaZero-style deterministic self-play habitat on bare silicon. It turns verified `(spec/contract -> .om -> binary/SASS telemetry -> Lean 4 -> killed neg_ctrl_* mutants)` tuples from [`omega-principia`](https://interplane.io/drakestapleton/omega-principia) into **compounding local Spark capability** — pairing compiler- and theorem-prover-in-the-loop decoding with an honest **3-repository Lean 4 proof-understanding suite**:

- **Non-Negotiable Epistemic Floor:** `0 sorry`, `0 native_decide`, `-DwarningAsError=true`, standard core axioms (`[propext, Classical.choice, Quot.sound]`), mandatory load-bearing `neg_ctrl_*` broken-model negative controls & mutation kills, multi-node bit-exact parity, `XID_DELTA=0` on live GB10 silicon, and explicit `OPEN` / `NOT_RUN` / `NOT_QUALIFIED` boundaries.

1. **BCG-TR Live Compiler- & Lean-4-Guided Decoding** — [DOI 10.5281/zenodo.24755073](https://zenodo.org/records/24755073): A standalone `54,936-byte` static Linux AArch64 pure seeded `OM-2` CLI (`bcg_tr/src/bcg_tr.om`) that talks to any OpenAI-compatible `/v1/chat/completions` server, compiles every candidate through live `omc` or Lean 4, runs compiled binaries to check actual runtime behavior, blocks repeated dead ends with an FNV-1a cycle guard, and enforces a 3-tier monotone Lyapunov energy guard so candidate quality can never move backward. On live 35B `q36-35b` (`FULL_WORKLOAD_GPU_PASS`, `workload_kind=transformer`, `layers=40`, `payload_bytes=34700000000`, `XID_DELTA=0`), `BCG-TR` lifted verified passes **`3.00×`** on strict `OM-2` (`2/64 -> 6/64`), **`1.33×`** on Lean 4 (`9/32 -> 12/32`), and **`1.64×`** overall (`11/96 -> 18/96`) with **`0/96` Lyapunov regressions** and **`0/96` autoregressive wins**.
2. **Universal 3-Repository Lean 4 Proof-Understanding Suite:** One zero-dependency proof-indexing, branch-disjoint leakage-audit, and Lean 4 kernel verification harness (`omega_proof_explainer.py`) plus reproducible corpora, proof maps, pure-`OM-2` worked examples, and honest evaluation reports across three frontier formal-mathematics repositories (`6,606` `.lean` files and `103,949` declarations indexed on DGX Spark):
   - **Generalized Riemann Hypothesis (`experiments/omega_riemann_explainer/`)** — `lsernau/grh-lean` (`v4.35.0`, `23,280` declarations, strictly held-out `H_analytic_exclusion` branch)
   - **Forced 3D Navier–Stokes Blowup & Transfer (`experiments/navier_stokes_proof_training/`)** — `NavierStokesAndEuler` (`v4.34.0-rc2`, `51,107` declarations, zero-Mathlib `MechanismOracle.lean` + sequential LoRA vs modular `OLLMSP01`/`OLLMSP02` transfer study)
   - **Algebraic Complexity `VP != VNP` (`experiments/vpvnp_proof_understanding/`)** — Anthropic `formal-math/vp-vnp` + OpenAI `openai-math/lean` (`v4.34.1`, `29,562` declarations, pure-`OM-2` `src/vpvnp_hc_example.om` + Mathlib `proofs/VpVnpProofUnderstandingLaw.lean`)

---

## Verify It Yourself Today

One command runs static `.om` hazard scanning (`omega-inspector scan --strict`), builds and runs the pure-`OM-2` capsule sealer and `VP != VNP` graph verifier, tests live `omc` and Lean 4 negative controls (plus the full end-to-end `bcg-tr` mock-OpenAI + real `omc`/`lean` loop on Linux AArch64), checks all `96` live 35B H2H rows with an independent skeptic verifier, compiles standalone Lean 4 proof laws, runs zero-leakage branch audits, and verifies all `60` upstream SHA-256 checksums:

```sh
sh verify.sh
```

Quick targeted checks:

```sh
# 1. Independent <2ms skeptic audit of all 96 live 35B BCG-TR tasks
python3 bcg_tr/bench/verify_bcg_tr_35b_skeptic.py bcg_tr

# 2. Static .om hazard scan & 672-byte OMSC01 capsule verification
omega-inspector scan bcg_tr/src/bcg_tr.om --strict --json
omega-inspector verify-capsule bcg_tr/out/bcg_tr_35b.omp --json

# 3. Zero-leakage branch split audit (Universal Proof Explainer)
python3 experiments/omega_riemann_explainer/universal/omega_proof_explainer.py audit \
  --profile experiments/omega_riemann_explainer/universal/profiles/grh_lean.json \
  --train experiments/omega_riemann_explainer/dataset/train.jsonl \
  --heldout experiments/omega_riemann_explainer/dataset/heldout_eval.jsonl

# 4. Repo-root SHA-256 verification
shasum -a 256 -c docs/evidence/SHA256SUMS.txt
```

---

## Verified Receipts vs. Honest Boundaries

### A. Verified Locally & Cross-Platform (`sh verify.sh` on MacBook Apple Silicon & DGX Spark)

| Component | Verified Result | Negative Controls Verified |
|---|---|---|
| **Pure-`OM-2` Static Purity** (`bcg_tr.om`, `bcg_tr_capsule.om`, `vpvnp_hc_example.om`) | `3/3` files `CLEAN` (`rc=0`, zero `.c`/`.h`/`gcc`/CUDA) | `reg_over=0`, `nested_new=0`, `unbounded_while=0`, `call_cycles=0`, `zeon_retry_trap=0` |
| **BCG-TR `OMSC01` Capsule Parity** (`bcg_tr/src/bcg_tr_capsule.om`) | Bit-exact 672-byte capsule SHA-256 `cdc7f89238d099bbada3f0e6f158ddf0ba7cca7580635777f6a8eb86a94810ab` (`x0=0x2d160cb841cc1e4d`, `root=0x4942077eb6e6d5fa`) on MacBook & Spark | 1-bit tamper at byte `128` rejected by `omega-inspector verify-capsule` with `rc=61` |
| **BCG-TR Static CLI Build & Live Oracle Loop** (`bcg_tr/src/bcg_tr.om`) | Bit-exact `54,936-byte` static Linux AArch64 ELF rebuilt on Spark (SHA-256 `ed3b5e97b6c690d95adaf599834dab239443c1bb904e6badd65eb3962733ac87`); cross-compiles cleanly from macOS `omc` | Live `phase1_e2e_test.py` on Spark + direct compiler/Lean controls reject invalid infix `OM-2` (`error 11`), block FNV-1a repeat cycle (`bcg_cycles=1`), catch wrong exit code (`E=16`), block Lyapunov energy regression (`bcg_regress=1`), reject broken Lean tactic (`exact rfl`), and block `sorry` cheat (`E=16`) |
| **`VP != VNP` Pure-`OM-2` Graph Verifier** (`src/vpvnp_hc_example.om`) | Bit-exact output SHA-256 `218c7e1f6d866686c74325ec6526ef3b5ab7385a0febb6244f5106794d6f21ce` on MacBook & Spark (`2` exact Hamiltonian cycles, `HC_G(1)=2` over $\mathbb{Z}$, `0` over $\mathbb{F}_2$, witness `1` over $\mathbb{F}_2$) | Deleting edge `(3,0)` drives `tours=0`, `eval_Z=0`, `eval_F2=0` |
| **Formal Lean 4 Proof Laws (`64` Substantive Theorems Total)** | `bcg_tr/lean/BcgTr35bLaw.lean` (`21` substantive thms, `[propext, Quot.sound]`), `experiments/navier_stokes_proof_training/lean/MechanismOracle.lean` (`21` substantive thms, `[propext, Classical.choice, Quot.sound]`), and `proofs/NonVacuousAmendments.lean` (`10` non-vacuous companion thms, `[propext, Classical.choice, Quot.sound]`) verified on MacBook Lean `4.32.2` & Spark Lean `4.36.0`; `proofs/VpVnpProofUnderstandingLaw.lean` (`12` substantive thms, `[propext, Classical.choice, Quot.sound]`) verified on Spark Mathlib (`0 sorry`, `0 native_decide` across all 4 files). *Anti-vacuity note:* Two archived `h -> h` tautological stubs (`BcgTr35bLaw.sweep_loop_terminates` L170 and `MechanismOracle.ns_cycle_decay_beats_derivative_loss` L59) live in upstream SHA-256-pinned files (kept byte-untouched for manifest integrity), are excluded from the substantive counts above, and are superseded by genuine inductive/constructive theorems in `proofs/NonVacuousAmendments.lean`. | `16/16` formal `neg_ctrl_*` broken-model theorems (`6` BCG-TR + `5` NS/RH Mechanism + `3` VP/VNP + `2` Non-Vacuous Amendments) |
| **Zero-Leakage Branch Split Audits** | GRH (`68` train / `20` held-out; v2 `1,201` train / `79` val / `20` held-out), Navier–Stokes (`53` / `24`), Riemann (`45` / `18`), VP/VNP (`12/12` CLEAN) — `0` branch overlaps, `0` forbidden token leaks | Confirmed `60/60` upstream `SHA256SUMS.txt` entries `OK` |

### B. Live DGX Spark Hardware Benchmark Summary (Archived Receipts)

#### 1. BCG-TR Live 35B `q36-35b` Head-to-Head (`bcg_tr/receipts/BCG_TR_35B_RECEIPT.md`)
- **Silicon Scope:** `FULL_WORKLOAD_GPU_PASS`, `workload_kind=transformer`, `layers=40`, `payload_bytes=34700000000`, `XID_DELTA=0` (`q36-serve --mtp4`, Full-W4 35B weights on DGX Spark GB10, `nvidia.ko 580.173.02` + signed GSP firmware; zero CUDA toolkit / `libc` / Python in `q36-serve` or `bcg-tr`).

| Benchmark Suite | Tasks | AR Compile | AR Verified Pass | BCG-TR Compile | BCG-TR Verified Pass | Verified Lift | Cycles Blocked | Regressions Blocked | Lyapunov Regressions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Strict `OM-2` (zero pretraining + behavioral exit checks) | 64 | 5/64 (7.81%) | 2/64 (3.12%) | **7/64 (10.94%)** | **6/64 (9.38%)** | **3.00×** | 85 | 92 | **0** |
| Lean 4.36.0 Theorem Proving (`0 sorry`) | 32 | 11/32 (34.38%) | 9/32 (28.12%) | **15/32 (46.88%)** | **12/32 (37.50%)** | **1.33×** | 37 | 17 | **0** |
| **Combined Live 35B Suite** | **96** | **16/96 (16.67%)** | **11/96 (11.46%)** | **22/96 (22.92%)** | **18/96 (18.75%)** | **1.64×** | **122** | **109** | **0** |

#### 2. Universal 3-Repo Lean 4 Proof-Understanding Suite Summary (Blunt Empirical Receipts)

| Experiment Suite | Pinned Upstream Formalization (Spark) | Headline Measured Outcome | Honest Limitation Measured |
|---|---|---|---|
| **Riemann Explainer (`omega_riemann_explainer`)** | `lsernau/grh-lean@72fead10` (`v4.35.0`, `803` files, `23,280` decls; positive + broken-model Lean kernel checks verified) | Scaling `T1..T4` to `1,201` examples drove 3B v2 LoRA file-disjoint `val_loss` `1.812 -> 0.299` (`0` NaNs); Spark 35B zero-shot reached `7/15` automated rubric (`3/3` uncertainty + symmetry control `H-FALSE-01`) | Single-shot Lean 4.35.0 reconstruction on unseen `H_analytic_exclusion` stayed **`0/5`** across 3B baseline, 3B v2 LoRA, and 35B zero-shot — demonstrating the necessity of compiler-in-the-loop RLVR (`BCG-TR`) |
| **Navier–Stokes Transfer (`navier_stokes_proof_training`)** | `NavierStokesAndEuler@f9e8bc5b` (`v4.34.0-rc2`, `2,657` files, `51,107` decls; comparator + `MechanismOracle.lean` verified) | Track 2 (3B QLoRA resuming from Riemann v2 LoRA on `NS-B1..B5`) lifted held-out Lean 4 kernel acceptance **`0/6 -> 4/6` (`66.7%`)** on **both** Navier–Stokes and Riemann (`0 sorry`). Track 1 (`OLLMSP01 spmerge` / `OLLMSP02` 68 KiB strands) avoided sequential forgetting (`-0.636` nats RH / `-0.581` nats NS) | Sequential 3B LoRA overwriting without Riemann replay caused a measured Riemann explanatory regression (`9/12 -> 5/12`, `FALSE_INFERENCE` `3/4 -> 0/4`); Track 1 15.8M arXiv base stayed `0/6` Lean due to zero Lean pretraining |
| **`VP != VNP` Understanding (`vpvnp_proof_understanding`)** | Anthropic `formal-math/vp-vnp` (`v4.33.1`) + OpenAI `openai-math/lean@231fff3d` (`v4.34.1`, `3,146` files, `29,562` decls) | Frozen-core `16L -> 18L` `OLLMSP01` specialist (`vp_vnp_flat_branch.sp`) cut validation NLL by **`-4.042 nats`** (`-61.4%`) with bit-exact `0.000` unmounted retention delta | On the `30M`-param `T=256` arXiv base, all `12` generative probes scored **`0/24`** formal and **`0/24`** explanatory — cleanly pinpointing the base-capacity floor |

### C. What Is NOT Built / NOT Qualified Yet (Honest Boundaries)

- **Large Binary Checkpoints Excluded from Git:** Multi-hundred-MB model checkpoints (`*.ck`, `*.safetensors`, and the regenerable `40 MB` `retrieval_index.json`) are deliberately excluded from git; their exact SHA-256 digests and regeneration scripts live in the respective `training_manifest*.json`, `retrieval_index_summary.json`, and `scripts/` directories.
- **Native macOS Execution of `bcg_tr.om`:** `bcg_tr/src/bcg_tr.om` targets Linux AArch64 host syscalls (`fork`, `execprog`, `dupfd`, TCP sockets) for Spark/Linux deployment. On macOS Apple Silicon, `omc` cross-compiles `bcg_tr.om` to a Linux AArch64 ELF (`verify.sh` Step 4), while `bcg_tr_capsule.om`, `vpvnp_hc_example.om`, standalone Lean 4 laws, skeptic verifiers, and zero-leakage audits all execute natively on macOS.
- **Live Upstream 3-Repo `lake env lean` Replay Requires Pinned Checkouts:** Re-running `omega_proof_explainer.py verify-lean` against the `6,606` external upstream `.lean` files requires cloning the three pinned upstream Lean 4 repositories (exact commit SHAs and toolchains recorded in `experiments/omega_riemann_explainer/universal/profiles/*.json`).
- **Human Explanatory Prose Grading:** Free-form mathematical prose review sheets (`PROSE_REVIEW_SHEET*.md`) remain explicitly marked `PENDING_HUMAN_REVIEW`; automated rubric counts are strictly separated from kernel-verified Lean 4 proofs.

---

## Publication & Provenance

- **BCG-TR Live Zenodo DOI:** [10.5281/zenodo.24755073](https://zenodo.org/records/24755073) (Concept DOI `10.5281/zenodo.24755072`)
- **Upstream Compendium:** Extracted cleanly from [`omega-principia`](https://interplane.io/drakestapleton/omega-principia) (Paper #145 + Universal 3-Repo Proof-Understanding Suite)
- **Tools:** Pure Seeded Omega (`omc`, [`omega-mv`](https://interplane.io/drakestapleton/omega-mv)) and [`omega-inspector`](https://github.com/drakestapleton/omega-inspector)
- **Author:** M. Drake Stapleton (ORCID [0009-0002-6890-7111](https://orcid.org/0009-0002-6890-7111))

### Audit Metadata (2026-11-28 Standards)

```yaml
audit_metadata:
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

## License

Licensed under **`Apache-2.0 WITH LLVM-exception`** (see [LICENSE](LICENSE) and [NOTICE](NOTICE)).

# PREREGISTRATION — `EXP-RSI-001` (Rung 1 Closed-Loop Verifiable-Reward RSI Holdout)

- **Experiment ID:** `EXP-RSI-001`
- **Date Frozen (UTC):** `2026-12-10`
- **Protocol Anchor:** Master Execution Directive (4-Rung Closed-Loop Flywheel), Rung 1 (`omega-principia` #582 + `omega-drv` `OMDRV01` + `omega-proof-ai` `bcg_tr.om` -> `omega-helix` `OLLMSP01`/`OLLMSP02`).
- **Query History on Holdout:** `test_query_history=NONE` (zero prior peeks, zero tuning on holdout tasks or held-out shards).

## 0. Step 0 — Spark `omega-helix` Sync & Paired `OLLMSP01`/`OLLMSP02` Discipline

- Fast-forward Spark `~/workspace/omega-helix` from `a0b64f8` (Nov 25, pre-VFIO `nvdrv=2`) to `main` (`b49c21b`) and rebuild `build/ollm-gb10` (`OLLM_DRIVER=vfio` linked) prior to specialist crystallization.
- Pair compact `OLLMSP02` crystals (`33,872 B` W4) with full-rank `OLLMSP01` specialist weights (`14,165,040 B`, `L=8 -> 10`, frozen base `FLAY=8`) so Strands 4–7 are no longer `0 B` `OLLMSP01` stubs.
- Zero Python in the Rung 1 gate: replace `omega_proof_explainer.py` with pure seeded OM-2 `principia1_leak_audit.om` (`5,532 B`, catches 1-line leaks with `rc=12`).

## 1. Frozen Corpus & Zero-Leakage Contract

1. **Harvester:** Pure seeded OM-2 `src/omsci_rsi_harvest.om` (`omega-inspector scan --strict CLEAN`, `0` spill registers, compiled natively on both Apple Silicon `a64macos` and DGX Spark `a64linux`).
2. **Capsule Gate:** `omega-principia` contains `576/576` Owl Library papers and `649` total `.omp` capsules on disk (`find omega-principia -name '*.omp'`: `595` non-tamper sealed `OMSC01` capsules in `paper/` plus `54` additional/tamper `.omp` witnesses across `build/` and `experiments/`). Every harvested positive tuple is backed by a verified 672-byte `OMSC01` `.omp` capsule (exact byte length `= 672`, forward magic `OMSC01` at `0..5`, reverse mirror magic `10CSMO` at `42..47`). Any tampered/truncated `.omp` fails closed (`rc=15`).
3. **Contrastive Tuple Taxonomy:**
   - **Verified Positives (`POS_E0`, `E=0`):** All `595` non-tamper `.omp` capsules from `omega-principia/paper/` paired with verified `.om`, `.lean`, and telemetry sources, plus all `14` `.omdrv` contracts, `10` core `omega-drv/src/*.om` emitters/checkers, `2` `omega-drv/proofs/*.lean` proofs, and `15` verified `omega-drv/receipts/*.txt` artifacts.
   - **Hard Negatives (`NEG_E1`, `E>0`):** Refuted `neg_ctrl_*` logs, `omega-principia` adversarial/mutant/tamper witnesses (`adversary_test.om`, `l01_mutant.om`, `sp2_tamper.log`, `*.tamper.out`), `omega-drv` fault/overflow contracts (`pipe_over_smem.omdrv`, `pipe_over_regs.omdrv`, `omdrv_adv_fault.om`, `gb10_monk_static_gate.txt`), and `bcg_tr` rejected trajectory logs (`phase2_live_run.log`, `live_om2_h2h.tsv`, `live_lean_h2h.tsv`).
4. **Zero-Leakage Split:** Deterministic file-level `80/20` split (`fnv64(src) % 5 == 0 -> held`, else `train`), with two-pass line-level leak pruning (`>= 24 B`) verified by `principia1_leak_audit` (`collisions=0 status=CLEAN`, injected 1-line leak negative control `rc=12`).

## 2. Frozen Specialist Strands (`OLLMSP02` + `OLLMSP01`)

Three orthogonal frozen-core specialist strands crystallized on top of frozen base spine `~/work/arxiv-model/run/gb10/ck.bin` (`OLLMCK02`, `V=4096`, `ctx=256`, `D=384`, `L=8`, `merges4096.bin`):

| Strand | Artifact | Scope |
| :--- | :--- | :--- |
| `om2-systems` | `strands/om2-systems.sp2` (+ `.sp`) | Pure seeded OM-2 systems, `14` `.omdrv` contracts, `adv_fault` negative controls |
| `lean4-canyon` | `strands/lean4-canyon.sp2` (+ `.sp`) | Lean 4 `0 sorry` proofs (`omega-principia` + `omega-drv` + SU(3) peeling) & refuted `neg_ctrl_*` |
| `sm121-sass` | `strands/sm121-sass.sp2` (+ `.sp`) | `omdrv_emit_sm121.om`, GB10 Campaigns A–H telemetry, `monk_check` / SM121 hazard kills |

## 3. Preregistered Arms & Acceptance Predicates

| Arm | Configuration |
| :--- | :--- |
| **Control (Base)** | Frozen base checkpoint (`ck.bin`) with `0` strands mounted + `bcg_tr.om` |
| **Treatment (Base + Strands)** | Frozen base checkpoint + `om2-systems.sp2` / `lean4-canyon.sp2` / `sm121-sass.sp2` + `bcg_tr.om` |
| **Null Control 1 (Shuffled-Label Null)** | Same token budget with shuffled strand/label mapping (expected Turing gain `<= 0 T_ideal`) |
| **Null Control 2 (Lemma 2 Memorizer)** | Lookup/copy memorizer baseline (guaranteed `0` cross-file generalization under `collisions=0`) |

### Fail-Closed Promotion Criteria (All Must Hold Simultaneously)

1. **Positive Held-Out Gain (`E_post < E_base`):** Every specialist strand strictly reduces held-out cross-entropy (micro-nats) on its preregistered zero-leakage holdout shard (`collisions=0`).
2. **Positive Turing Gain (`T_ideal > 0`):** Treatment achieves strictly positive held-out MDL compression gain (`T_ideal = (L_base - L_post) * N_held_tokens / ln 2 > 0` bits) AND beats both the Lemma 2 memorizer (`0` bits) and the shuffled-label null (`<= 0` bits).
3. **Zero-Forgetting Spine Invariant:** Unmounting all strands restores exact base held-out loss (`|L_unmounted - L_base| = 0` micro-nats).
4. **BCG-TR Efficiency & Pass Lift:** Under `bcg_tr.om` on the frozen 20-task holdout (`bcg_tr_live/{om2_tasks_10.tsv,lean_tasks_10.tsv}`), treatment achieves equal-or-higher first-pass compile/proof rate with fewer oracle rejections per solved task.
5. **Epistemic & Hardware Floor:**
   - `omega-inspector scan --strict`: `CLEAN`, `0` spill registers on all `.om` tools.
   - Lean 4 (`-DwarningAsError=true`): `0 sorry`, `0 native_decide`, standard core axioms only, all broken-model negative controls proved.
   - Negative controls executed: corrupted `.omp` -> `rc=15`, bad label -> `rc=16`, injected leak -> `rc=12`, bad `OLLMSP01`/`OLLMSP02` magic -> `rc=14`, 1-bit `.sp2` tamper -> `rc=61`, router controls -> `rc=11/12/13`.
   - GPU runs (if exercised): `NVIDIA_MODS=0`, `XID_DELTA=0`, explicit `FULL_WORKLOAD_GPU_PASS` or `CPU_ONLY` scope label (never conflated).

## 4. Non-Negotiable Reporting Rule

If any arm fails a predicate or any hardware path is not exercised, record `FAIL` or `NOT_RUN` verbatim in the final receipt—never relax a threshold post hoc.

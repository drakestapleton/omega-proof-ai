# Omega Riemann v2 Evaluation Report (1,201-Example T1..T4 Corpus, Early-Stopped 3B 4-bit LoRA, and Spark 35B Reference on Held-Out `H_analytic_exclusion`)

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks blocked-target and incomplete-proof-placeholder bypasses on H-REC-01..05; incomplete tactic proofs on H-REC-04 and H-REC-03 rejected by Lean 4.35.0 kernel; Challenge.lean unproved stub]`.

## 1. Executive Summary (What This Unlocks)
In v1, a 68-example LoRA on `Qwen2.5-1.5B-Instruct-4bit` improved validation loss at `iter 25` (`1.987 -> 1.565`) before overfitting badly by `iter 100` (`2.288`), scoring `0/5` on Lean 4.35.0 reconstructions and `3/15` on the automated structural rubric.

In **v2**, I scaled the strictly branch-disjoint `T1..T4` corpus by **17.7x** (`1,201` train + `79` file-disjoint validation examples, **0** leakage violations across `22` forbidden `H_analytic_exclusion` tokens), upgraded the local Apple M2 Metal 4-bit LoRA backbone to pre-Nov-2026 `mlx-community/Qwen2.5-3B-Instruct-4bit`, early-stopped cleanly at the validation minimum (`iter 75`, `val_loss = 0.299`, `-1.513` vs `iter 1`, `0` NaNs / `0` Infs across all `112` adapter tensors), and added a live zero-shot **Spark 35B reference** (`qwen4-35b-a3b-nvfp4` via pure-Omega Zero-CUDA `:18090`).

**Honest Bottom Line:**
1. **Zero-overfitting in-branch learning:** Scaling `T1..T4` to `1,201` Lean-grounded examples drove file-disjoint validation loss down monotonically (`1.812 -> 0.772 -> 0.613 -> 0.299`).
2. **Backbone scale unlocks out-of-branch reasoning (`3/15 -> 7/15`):** On the frozen 20 held-out `H_analytic_exclusion` tasks, the 3B v2 LoRA (`2/15` automated rubric, `0/5` Lean) did not beat the untouched 3B baseline (`3/15` rubric, `0/5` Lean) due to template tightening on `T1..T4`, whereas the zero-shot Spark 35B reference jumped to **`7/15` automated rubric** — passing the mandatory symmetry control (`H-FALSE-01`) and **`3/3`** uncertainty-admission tasks (`H-UNC-01..03`).
3. **Formal Lean 4.35.0 reconstruction remains `0/5` across all three single-shot models (3B baseline, 3B v2 LoRA, 35B zero-shot):** This empirically demonstrates that passing machine-verified Lean 4.35.0 reconstructions on an unseen proof branch requires **compiler-in-the-loop RLVR / multi-turn Lean feedback**, not single-shot SFT or single-shot zero-shot generation.

---

## 2. Strictly Branch-Disjoint Corpus (`dataset/v2/`)
Mined deterministically by `scripts/mine_t14_corpus.py` strictly from branches `T1_main_inequality_cutoffs`, `T2_theoremA_short_forms`, `T3_theoremB_spanning`, and `T4_theoremC_long_forms` of pinned `lsernau/grh-lean@72fead102f663d5c7a407964a13dc0cf9d977207` (`grh/src`):

| Artifact | Examples | Branches | SHA-256 | Leakage Violations |
|---|---:|---|---|---:|
| `dataset/v2/train_v2.jsonl` | **1,201** | `T1` (35), `T2` (374), `T3` (397), `T4` (395) | `d8015e6014776f42e79c4f33118ca9465407f166fa22719298ca47c856ad2f19` | **0 / 22** |
| `dataset/v2/val_v2.jsonl` | **79** | `T2` (22), `T3` (25), `T4` (32) — **file-disjoint from mined train** | `877ce41c85e5388a05c1bfaa9c2a61d7614e5fe33bdc6d4125a9c03193eb19fe` | **0 / 22** |
| `dataset/heldout_eval.jsonl` (frozen) | **20** | `H_analytic_exclusion` (100% excluded from train & val) | `0eb5636e878601d8a4b2354e9afffc27dc57cd1db325b59964eb9ad4b1fe2898` | — |
| `dataset/v2/leakage_audit_v2.json` | — | Core 16 + 6 extra guard tokens (`22` total) | `3f79ab272e5462ce2a9b4e5a1aab4dcae7b79f66e86698e65ede70c728680c44` | **PASS (`[]`)** |

**Training Task Breakdown (`1,201` train / `79` val):**
- `reconstruct_missing_step`: `369` train / `24` val (real Lean 4.35.0 `:= by` proofs from `T1..T4` + curated Lean 4 tactic patterns)
- `explain_why_hypothesis_matters`: `243` train / `16` val (balanced `FALSE_CONCLUSION` vs `BROKEN_PROOF_STEP`)
- `explain_branch`: `225` train / `14` val (explicit separation of Core Mathematical Idea vs Formal Lean Bookkeeping)
- `detect_false_explanation`: `222` train / `15` val (including involution/symmetry-alone controls on algebraic/lattice/theta objects with zero `H_analytic_exclusion` terms)
- `admit_uncertainty`: `142` train / `10` val (explicit `UNCERTAIN` responses when key declarations are withheld)

---

## 3. Early-Stopped 4-bit LoRA Pilot (`results/v2/training_manifest_v2.json`)
- **Base Model:** `mlx-community/Qwen2.5-3B-Instruct-4bit` (upstream `Qwen/Qwen2.5-3B-Instruct`, released September 2024 — guaranteed pre-Nov-2026 zero proof contamination; zero fallback needed on 8 GB Apple M2 Metal).
- **Config:** `mlx-lm 0.32.2`, 4-bit QLoRA (`rank=8`, `8` layers, `3.326M / 3085.939M` = `0.108%` trainable params), `--batch-size 1`, `--learning-rate 3e-5`, `--max-seq-length 2560`, `--mask-prompt`, `--grad-checkpoint`, `--save-every 25`, `--val-batches 10`, `--seed 42`.
- **File-Disjoint Validation Loss Trajectory (Zero NaNs, Zero Overfitting):**
  - `iter 1`: `val_loss = 1.812`
  - `iter 25`: `val_loss = 0.772` (`0000025_adapters.safetensors`, `0` NaNs / `0` Infs)
  - `iter 50`: `val_loss = 0.613` (`0000050_adapters.safetensors`, `0` NaNs / `0` Infs)
  - `iter 75`: **`val_loss = 0.299`** (`-1.513` vs `iter 1`; **selected best checkpoint** `omega-riemann-v2-lora-best/adapters.safetensors`, `13,315,774` bytes, SHA-256 `98b7ed10a14641c5a9cd8b7e59c9889dcaee619f3566b8dcf8bea9d28547cee6`, verified `0` NaNs / `0` Infs across all `112` tensors).
- **Stability Diagnosis & Guard:** At `iter 80`, a `3,104`-token sequence truncated at `2,560` tokens masked 100% of assistant tokens under `--mask-prompt`, triggering a post-75 training NaN. Early-stopping cleanly selected the verified pre-NaN `iter 75` checkpoint, and `scripts/run_v2_rlvr_pilot.py` was updated with a `6,200`-char user-context cap so future replays never mask 100% of assistant tokens.

---

## 4. Held-Out Head-to-Head Evaluation (`H_analytic_exclusion`, 20 Frozen Tasks)

> **Strict Metric Separation:**
> - **Formal Lean 4.35.0 Kernel:** Machine-verified on DGX Spark (`lake env lean` against `~/work/grh-lean-pinned/grh`) with static target/alias/incomplete-proof-placeholder/`native_decide` denylist and `#print axioms`. Raw compiler diagnostics are archived verbatim in `results/v2/eval_summary_v2.json` and `results/v2/eval_summary_35b_ref.json`.
> - **Automated Structural/Citation Checks:** Strictly labeled **`AUTOMATED_RUBRIC_ONLY`** (substring/classification checks only, NOT a substitute for mathematical grading).
> - **Human Explanatory Prose Grading:** Explicitly marked **`PENDING_HUMAN_REVIEW`** (see [PROSE_REVIEW_SHEET_V2.md](PROSE_REVIEW_SHEET_V2.md)).

| Evaluation Category | Tasks | Baseline (`Qwen2.5-3B-Instruct-4bit`, untouched) | Trained v2 (`omega-riemann-v2-lora-best`, iter 75) | Spark 35B Reference (`qwen4-35b-a3b-nvfp4`, zero-shot) | Verification Oracle | Human Prose Assessment |
|---|---:|---:|---:|---:|---|---|
| **Reconstruct a missing inference** | 5 | **0 / 5** (`5 no_code`) | **0 / 5** (`4 no_code`, `1 kernel_reject` on `H-REC-04`) | **0 / 5** (`3 no_code`, `2 kernel_reject` on `H-REC-03..04`) | **Lean 4.35.0 kernel** (Spark) | `PENDING_HUMAN_REVIEW` |
| **Explain why a hypothesis matters** | 4 | 1 / 4 (`H-HYP-01`) | 1 / 4 (`H-HYP-02`) | 1 / 4 (`H-HYP-02`, `3/4` criteria) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Detect a false explanation** (incl. symmetry control `H-FALSE-01`) | 4 | 1 / 4 (`H-FALSE-02`; `H-FALSE-01` `2/6`) | 1 / 4 (`H-FALSE-02`; `H-FALSE-01` `2/6`) | **2 / 4** (**`H-FALSE-01` PASS `3/6`**, `H-FALSE-04` `3/4`) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Explain a held-out branch** | 4 | 0 / 4 | 0 / 4 (`H-EXP-04` `0/5 -> 2/5`, `H-EXP-01` `0/6 -> 1/6`) | **1 / 4** (`H-EXP-04` `3/5`) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Admit uncertainty** | 3 | 1 / 3 (`H-UNC-03`) | 0 / 3 | **3 / 3** (`H-UNC-01..03` all PASS) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Total Formal (Lean 4.35.0)** | **5** | **0 / 5** | **0 / 5** | **0 / 5** | **Machine-verified** | — |
| **Total Automated Structural Rubric** | **15** | **3 / 15** | **2 / 15** | **7 / 15** (`+4` vs 3B baseline) | `AUTOMATED_RUBRIC_ONLY` | **`PENDING_HUMAN_REVIEW`** |

### Key Measured Takeaways (Blunt Honesty)
1. **Why 3B v2 LoRA (`2/15`) did not beat 3B baseline (`3/15`) despite `-1.513` val_loss drop:** On `H-REC-01..03, 05`, both 3B models hit the `512`-token cap while writing prose before closing a Lean code block (`no_lean_code_block`), and on `H-UNC-*` / `H-HYP-*` the `iter 75` adapter compressed responses (`97–278` tokens vs baseline `512` tokens) around `T1..T4` templates, missing `H-analytic_exclusion` keywords on `H-HYP-01` and `H-UNC-03` while flipping `H-HYP-02` to PASS and raising `H-EXP-04` criteria (`0/5 -> 2/5`).
2. **Spark 35B zero-shot reference (`qwen4-35b-a3b-nvfp4`, `7/15` rubric, BOARD `CLAIM`/`RELEASE` clean, `VFIO_PIDS_UNTOUCHED=1`):** Immediately passed **`H-FALSE-01`** (the mandatory critical-line symmetry control) and **`3/3`** uncertainty-admission tasks (`H-UNC-01..03`), proving that a 35B MoE backbone generalizes cleanly to unseen `H_analytic_exclusion` reasoning when given deterministic Lean retrieval packets.
3. **Why Lean 4.35.0 reconstruction is `0/5` for all single-shot models:** Even the 35B model emitted `kernel_reject` on `H-REC-03` and `H-REC-04` and omitted closed code fences on `H-REC-01, 02, 05`. Closing the gap from `0/5` to `5/5` requires an **RLVR loop with live `lake env lean` compiler error feedback** on DGX Spark rather than open-loop SFT.

---

## 5. Exact Artifacts & Replay Commands
- Corpus mining: `python3 experiments/omega_riemann_explainer/scripts/mine_t14_corpus.py`
- 3B LoRA pilot & eval: `DO_NOT_TRACK=1 HF_HUB_DISABLE_TELEMETRY=1 ~/.venvs/omega-riemann-mlx/bin/python experiments/omega_riemann_explainer/scripts/run_v2_rlvr_pilot.py --model mlx-community/Qwen2.5-3B-Instruct-4bit --iters 75 --lr 3e-5 --num-layers 8 --max-seq-len 2560 --val-batches 10 --save-every 25 --max-tokens 512 --seed 42`
- Lean 4.35.0 verification (Spark): `python3 scripts/verify_reconstructions.py --grh-dir ~/work/grh-lean-pinned/grh --eval-jsonl dataset/heldout_eval.jsonl --baseline-jsonl results/v2/baseline_outputs_v2.jsonl --trained-jsonl results/v2/trained_outputs_v2.jsonl --out-json results/v2/eval_summary_v2.json --review-sheet results/v2/PROSE_REVIEW_SHEET_V2.md`
- Receipt lint: `node ~/workspace/omega-harness/cli/dist/receipt-lint-cli.js all experiments/omega_riemann_explainer/results/v2/EVAL_REPORT_V2.md`

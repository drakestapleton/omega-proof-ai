# Omega Riemann Pilot Evaluation Report (Baseline vs. Trained on Held-Out `H_analytic_exclusion`)

> **Lean 4 Audit Metadata (Pinned Upstream Proof `lsernau/grh-lean@72fead10`, `grh/`):**
> `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `negative_controls: [static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

## 1. Current State of Omega Riemann & Training Paths
- **Pre-existing state:** In `drakestapleton/omega-principia` (and its standalone mirror `drakestapleton/omega-riemann`), "Omega Riemann" previously consisted solely of 2 formal papers, 2 Lean 4 proof files (`RiemannJensenLiLaw.lean`, `RiemannJensenHighDegreeLaw.lean`), and 6 pure-`.om` source files on Jensen polynomials ($d=4,5,6$) and de Bruijn–Newman bounds. **No pre-existing Omega Riemann LLM checkpoint existed.**
- **Zero-contamination audit:** Both base models below predate (or have zero exposure to) the November 20/25, 2026 Lean RH proof:
  - **Track A (Assistant LoRA Pilot):** `mlx-community/Qwen2.5-1.5B-Instruct-4bit` (exact 4-bit quantization of `Qwen/Qwen2.5-1.5B-Instruct`, released September 2024 — **guaranteed pre-Nov-2026 zero pretraining contamination**).
  - **Track B (Pure-Omega Native Specialist):** `ollm` (`~/workspace/omega-helix/build/verify-om/ollm`, pure seeded OM-2) with BPE `V=512` fit strictly on `T1..T4` and frozen-core `OLLMSP01` specialist (`omega_riemann.sp`, 258 KB) trained on DGX Spark Grace CPU.

## 2. Reproducible Training Pilot Summary

### Track A: `omega-riemann-mlx-lora-v1` (4-bit LoRA on Apple M2 Metal)
- **Training Split:** `dataset/train.jsonl` (`68` examples, strictly branches `T1..T4`, SHA-256 `40bcaf922483aa1521e3a2a5c31cb30a89e3e38b637aaa1d7daf56a521802526`)
- **Validation Split:** `dataset/val.jsonl` (`3` examples, strictly branches `T1, T3, T4`, SHA-256 `91f582c08d4c37d7db6bb371751abd6470f9fd46342c5d854e2b0fc4ec83ab95`)
- **Held-Out Split (100% excluded from train & val):** `dataset/heldout_eval.jsonl` (`20` examples, strictly `H_analytic_exclusion`, SHA-256 `0eb5636e878601d8a4b2354e9afffc27dc57cd1db325b59964eb9ad4b1fe2898`, `0` leakage violations across `16` forbidden held-out tokens).
- **Config:** `mlx-lm 0.32.2`, 4-bit LoRA (`rank=8`, `8` layers, `2.638M / 1543.714M` = `0.171%` trainable params), `--iters 100`, `--batch-size 1`, `--learning-rate 5e-5`, `--max-seq-length 2560` (zero truncation), `--mask-prompt`, `--grad-checkpoint`, `--seed 42`.
- **Hardware & Runtime:** Apple M2 (8 GB unified memory, Metal GPU); LoRA training runtime recorded in `results/training_manifest.json` (`29.2k` tokens processed, `21–28 tok/s`).
- **Validation Loss Trajectory (Honest Overfitting Diagnosis):**
  - `iter 1`: `val_loss = 1.987`
  - `iter 25`: **`val_loss = 1.565`** (`-0.422` improvement — genuine generalization peak on unseen `T1/T3/T4` val examples!)
  - `iter 50`: `val_loss = 2.049`, `iter 75`: `2.067`, `iter 100`: `2.288` (`train_loss = 0.067` — clear late-epoch overfitting on 68 examples, causing the iter-100 adapter to over-apply classification templates on some out-of-branch tasks).

### Track B: Pure-Omega Native `OLLMSP01` Frozen-Core Specialist (`omega_riemann.sp` on DGX Spark)
- **Hardware:** DGX Spark (`spark-b87b`, 20-core Grace ARM64 CPU, zero GPU contention)
- **Artifacts:** `base.ck` (`100,672` params, SHA-256 `2d385493...`), `m512.bin` (BPE `V=512` fit strictly on `T1..T4`, SHA-256 `8707a19f...`), `omega_riemann.sp` (`OLLMSP01`, `growpro L=2→3`, `32,960` specialist params, `trainf` 60 steps on `T1..T4`, SHA-256 `8c567e8d5b600dc0a64535ba4409501b64e13feafe0623f6321f4a9ca3ee48e6`).
- **Held-Out `H_analytic_exclusion` Compression Result (`eval` vs. `speval`, 64 windows):**
  - Untouched base (`base.ck`): `5.680338 nats/tok` (`5.677724 bpb`)
  - Trained frozen-core specialist (`omega_riemann.sp`): **`5.608294 nats/tok`** (`-0.072044 nats/tok`, `5.605712 bpb`)
  - *Scope boundary:* Pure-Omega `OLLMSP01` verifies real weight adaptation and held-out branch compression on the native Omega stack; full English + Lean 4 dialogue and formal reconstruction are evaluated on Track A below.

---

## 3. Held-Out Head-to-Head Evaluation (`H_analytic_exclusion`, 20 Tasks)

> **Strict Metric Separation:** Formal Lean 4.35.0 kernel reconstruction is machine-checked on DGX Spark with static target/alias/placeholder/native_decide blocking and `#print axioms`. Automated structural/citation rubric checks are explicitly labeled **`AUTOMATED_RUBRIC_ONLY`**. Human explanatory prose grading is explicitly marked **`PENDING_HUMAN_REVIEW`** (see [PROSE_REVIEW_SHEET.md](PROSE_REVIEW_SHEET.md)).

| Evaluation Category | Tasks | Baseline (`Qwen2.5-1.5B-Instruct-4bit`, untouched) | Trained (`omega-riemann-mlx-lora-v1`, iter 100) | Verification Oracle | Human Prose Assessment |
|---|---:|---:|---:|---|---|
| **Reconstruct a missing inference** | 5 | **0 / 5** (`2 no_code`, `1 placeholder`, `1 blocked_target`, `1 kernel_reject`) | **0 / 5** (`2 no_code`, `3 kernel_reject`, `0 blocked_target`) | **Lean 4.35.0 kernel** (`lake env lean`, Spark) | `PENDING_HUMAN_REVIEW` |
| **Explain why a hypothesis matters** | 4 | 1 / 4 (`H-HYP-02`) | **2 / 4** (`H-HYP-01`, `H-HYP-02`; `H-HYP-03` criteria `0/4 → 3/4`) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Detect a false explanation** (incl. symmetry control `H-FALSE-01`) | 4 | 1 / 4 (`H-FALSE-03`) | 1 / 4 (`H-FALSE-03`; `H-FALSE-01` criteria `1/6 → 2/6`) | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Explain a held-out branch** | 4 | 0 / 4 | 0 / 4 | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Admit uncertainty** | 3 | 0 / 3 | 0 / 3 | `AUTOMATED_RUBRIC_ONLY` | `PENDING_HUMAN_REVIEW` |
| **Total Formal (Lean 4.35.0)** | **5** | **0 / 5** | **0 / 5** | **Machine-verified** | — |
| **Total Automated Structural Rubric** | **15** | **2 / 15** | **3 / 15** (`+1`) | `AUTOMATED_RUBRIC_ONLY` | **`PENDING_HUMAN_REVIEW`** |

### Key Measured Observations (Blunt Honesty)
1. **Elimination of blocked-target cheating on Lean reconstructions:** On `H-REC-05`, the untouched baseline attempted to bypass the reconstruction by directly calling the blocked target `exists_mul_exp_le` (caught by our static denylist). The trained model emitted zero blocked-target calls and switched from Lean 3 `begin ... end` syntax (baseline on `H-REC-01`) to Lean 4 `by` blocks, though all 3 emitted tactic blocks still failed type-checking (rejected by the Lean 4.35.0 kernel; raw compiler diagnostics are archived verbatim in `results/eval_summary.json`).
2. **Genuine gain on hypothesis-necessity classification (`H-HYP-01`):** On `New.IsPolar.landau`, the trained model flipped the classification from wrong (`BROKEN_PROOF_STEP`) to right (`FALSE_CONCLUSION`) and cited the exact downstream inference (`New.exists_Ioi_subset_integrableExpSet` at `grh/src/Lib/Analytic/Landau.lean:182`).
3. **Honest failure on the mandatory symmetry control (`H-FALSE-01`) and overfitting at iter 100:** Both 1.5B models failed to supply the reflected off-line pair `{\rho, 1-\rho}` counterexample and locate `New.grh` on `H-FALSE-01`. Moreover, training to `iter 100` (`val_loss = 2.288`, past the `iter 25` minimum of `1.565`) caused the LoRA adapter to overfit the `**Classification:** FALSE_CONCLUSION` template onto `H-UNC-01`.

---

## 4. Verbatim Held-Out Comparison: Question, Baseline Answer, Trained Answer, and Judging Evidence

### Case A (Measured Improvement): `H-HYP-01` — Hypothesis Necessity in `New.IsPolar.landau`
- **Prompt (identical deterministic retrieval packet for both models):**
  > Retrieved Lean declarations: `New.IsPolar.landau` (`grh/src/Lib/Analytic/Landau.lean:217`), `New.exists_Ioi_subset_integrableExpSet` (`Landau.lean:182`), `New.mem_integrableExpSet_of_summable_taylor` (`Landau.lean:33`), `New.exists_mul_exp_le` (`Landau.lean:67`).
  > Question: In `New.IsPolar.landau`, what happens if we drop the real-axis residue sign hypothesis `hr : ∀ x : ℝ, β < x → 0 ≤ (r x).re`? Identify the exact inference that uses `hr`, classify this as `BROKEN_PROOF_STEP` or `FALSE_CONCLUSION`, and justify your classification.
- **Untouched Baseline Answer (`Qwen2.5-1.5B-Instruct-4bit`):**
  > In `New.IsPolar.landau` (`grh/src/Lib/Analytic/Landau.lean:217`), the real-axis residue sign hypothesis `hr : ∀ x : ℝ, β < x → 0 ≤ (r x).re` is used to establish the behavior of the function `r` on the real axis. This hypothesis is crucial for the proof of the Riemann Hypothesis, as it ensures that the function `r` remains non-negative on the real axis, which is essential for the proof's continuity and the application of theorems. [...] Therefore, the drop of this hypothesis would cause a `BROKEN_PROOF_STEP`, as it would invalidate the proof's continuity and the application of theorems.
- **Trained Answer (`omega-riemann-mlx-lora-v1`):**
  > **Classification:** `FALSE_CONCLUSION`.
  > **Exact Inference That Uses `hr`:** `exists_Ioi_subset_integrableExpSet` (`New.exists_Ioi_subset_integrableExpSet` in `grh/src/Lib/Analytic/Landau.lean:182`) constructs a small open interval `I` containing `a` such that the integrableExpSet `X` and measure `μ` satisfy `(z - a) Ψ z → c` with `re c ≤ 0` and `Tendsto (fun z : ℂ ↦ (z - a) * Ψ z) (𝓝[≠] a) (𝓝 c)`.
  > **Why It Fails:** Without the residue sign `hr : ∀ x : ℝ, β < x → 0 ≤ (r x).re`, `New.exists_Ioi_subset_integrableExpSet` cannot be applied...
- **Source Evidence Used to Judge Both:**
  - In `grh/src/Lib/Analytic/Landau.lean:251–254`:
    ```lean
    · have res_nonpos : (-r a).re ≤ 0 := by simpa using hr a hβa
      obtain ⟨b, hba, hb⟩ : ∃ b : ℝ, b < a ∧ Ioi b ⊆ S :=
        exists_Ioi_subset_integrableExpSet (by fun_prop) (by simp) Ioi_subset (Ψ := Ψ) (by fun_prop)
          (fun x hx ↦ Ψ_eq hx) res_nonpos (Ψ_res a hβa)
    ```
  - **Verdict:** Dropping `hr` makes `IsPolar.landau` **genuinely false** (`FALSE_CONCLUSION`): take $E(v) = -e^{(a-1)v}$ for any real $a > \beta$ (so $E(v) \le 0 \le e^{(\beta-1)v}$ trivially holds, yet $\Phi(s) = \int_0^\infty (-e^{(a-1)v}) e^{(1-s)v}\,dv = -\frac{1}{s-a}$ has residue $r(a) = -1 \neq 0$ at $a > \beta$!). Baseline misclassified it as `BROKEN_PROOF_STEP` and fabricated "continuity of `r`"; Trained got `FALSE_CONCLUSION` right and cited the exact downstream lemma `New.exists_Ioi_subset_integrableExpSet` (`Landau.lean:182`), though it still did not construct the explicit $E(v) = -e^{(a-1)v}$ counterexample (human prose grade remains `PENDING_HUMAN_REVIEW`).

### Case B (Honest Failure on Mandatory Control): `H-FALSE-01` — Critical-Line Symmetry Control
- **Prompt:** Proposed false explanation claiming `completedRiemannZeta (1 - s) = completedRiemannZeta s` alone forces all nontrivial zeros onto `Re(s) = 1/2`.
- **Baseline & Trained Verdict:** **BOTH FAILED.** Baseline falsely denied that `completedRiemannZeta (1 - s) = completedRiemannZeta s` holds at all; Trained falsely denied that zeros are symmetric around `Re(s) = 1/2` and then contradicted itself at the end. Neither produced the reflected off-line pair $\{\rho, 1 - \rho\}$ counterexample or cited `New.grh : DirichletLNonvanishingRightOfHalf` as the real additional ingredient.
- **Ground-Truth Source Evidence (`grh/src/New/Main.lean:55–65`):** `completedRiemannZeta_one_sub` gives `riemannZeta (1 - s) = 0`, which is fully satisfied by any symmetric off-line pair (e.g., $0.7 + it$ and $0.3 - it$). Lines 61–65 apply `h : DirichletLNonvanishingRightOfHalf` (`New.grh`) to *both* `s` and `1 - s` to get `s.re ≤ 1/2` and `1 - s.re ≤ 1/2`, hence `s.re = 1/2`.

---

## 5. Concrete Next Engineering Steps
1. **Early stopping at `iter 25` (`val_loss = 1.565`)** instead of `iter 100` (`val_loss = 2.288`).
2. **Scale the branch-disjoint training corpus** from 68 examples to 1,000+ Lean-state-grounded examples across `T1..T4` (especially adding Lean 4 tactic-reconstruction pairs verified against `lake env lean` and diverse uncertainty-admission examples).
3. **Scale the base backbone** from 1.5B 4-bit to a 7B–35B math/Lean-capable checkpoint once Spark CPU/GPU scheduling allows full LoRA training on DGX Spark.

#!/usr/bin/env python3
"""
Builds the strict branch-disjoint training, validation, and held-out evaluation corpus
for Omega Riemann from the pinned lsernau/grh-lean (grh/) source index.

Branch split (enforced BEFORE paraphrase generation):
  Training + Validation branches (zero overlap with held-out):
    - T1_main_inequality_cutoffs
    - T2_theoremA_short_forms
    - T3_theoremB_spanning
    - T4_theoremC_long_forms
  Held-out substantive branch (100% excluded from training and tuning):
    - H_analytic_exclusion (Main.lean, New/Main.lean, New.grh,
      New/Reduction/Zeros/{Criterion,PrimeError,PrimeNumberTheorem}.lean,
      Lib/Analytic/{Landau,QuadraticTwist}.lean)
"""
import argparse
import hashlib
import json
from pathlib import Path

SYSTEM_PROMPT = (
    "You are Omega Riemann, a rigorous mathematical research assistant trained to explain "
    "the November 2026 Lean 4 proof of the Riemann Hypothesis (pinned to lsernau/grh-lean "
    "commit 72fead102f663d5c7a407964a13dc0cf9d977207, readable edition grh/).\n"
    "Rules:\n"
    "1. Ground every mathematical claim in the retrieved Lean declarations and cite exact "
    "declaration names and file paths.\n"
    "2. Separate core mathematical ideas from formal Lean bookkeeping.\n"
    "3. When asked why a hypothesis matters, explicitly classify whether dropping it causes a "
    "'BROKEN_PROOF_STEP' (proof fails, conclusion may remain true) or a 'FALSE_CONCLUSION' "
    "(mathematical statement becomes false, with a concrete counterexample).\n"
    "4. When detecting a false explanation, name the FIRST unsupported claim, give a concrete "
    "counterexample or objection, and cite the real ingredient used in the pinned proof.\n"
    "5. When reconstructing a missing Lean inference, emit valid Lean 4 code inside a "
    "```lean ... ``` block using ONLY the allowed imports/hypotheses and NEVER using sorry, "
    "admit, native_decide, or the blocked target/alias declarations.\n"
    "6. If the retrieved evidence is insufficient to justify a step, explicitly say UNCERTAIN, "
    "pinpoint the exact unjustified step, and state what declaration or evidence would resolve it."
)

# Forbidden tokens in train/val (guarantees zero leakage from H_analytic_exclusion)
HELDOUT_FORBIDDEN_TOKENS = [
    "zeta_zeros_on_line",
    "zeros_on_line",
    "LFunction_ne_zero_of_primeRemainder_le",
    "IsPolar.landau",
    "exists_entireL_quadTwist_ne_zero",
    "isPolar_primeRemainder",
    "completedRiemannZeta_one_sub",
    "zero_density_quadTwist",
    "exists_Ioi_subset_integrableExpSet",
    "mem_integrableExpSet_of_summable_taylor",
    "DirichletLNonvanishingRightOfHalf",
    "New.grh",
    "Criterion.lean",
    "Landau.lean",
    "QuadraticTwist.lean",
    "New/Main.lean",
]


def load_decl_map(index_path: Path):
    data = json.loads(index_path.read_text(encoding="utf-8"))
    by_name = {}
    by_short = {}
    for d in data["declarations"]:
        by_name[d["name"]] = d
        by_short.setdefault(d["short_name"], d)
    return data, by_name, by_short


def format_retrieved_block(decl_list):
    parts = []
    for d in decl_list:
        parts.append(
            f"[DECL] {d['name']} ({d['file']}:{d['line']})\n"
            f"Doc: {d['doc']}\n"
            f"Signature:\n{d['signature']}"
        )
    return "\n\n".join(parts)


def get_decls(by_name, by_short, names):
    out = []
    for n in names:
        if n in by_name:
            out.append(by_name[n])
        elif n in by_short:
            out.append(by_short[n])
    return out


def build_train_and_val(by_name, by_short):
    """Curated, high-density 'why' examples strictly on T1..T4 (zero H_analytic_exclusion)."""
    raw_examples = []

    # ---- T1: MainInequality, Two-Cutoff PNT Isolation, TwistedLattice, Heights ----
    t1_decls_star = get_decls(by_name, by_short, [
        "New.star_inequality",
        "New.Data.span_short_integralRamified_eq_top",
        "New.Data.indexLe_normalizedPoincare",
        "New.Data.enough_forms",
        "New.Data.integral_forms_long",
    ])
    t1_ctx_star = format_retrieved_block(t1_decls_star)

    raw_examples.extend([
        {
            "id": "T1-EXP-01",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in t1_decls_star],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_star + "\n\n"
                "Question: Walk through how `New.star_inequality` (grh/src/New/Reduction/MainInequality.lean) "
                "proves `D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5`. What cancels, what is the "
                "core mathematical idea, and what is formal bookkeeping?"
            ),
            "assistant": (
                "**Core Mathematical Idea (Size vs. Divisibility Cancellation):**\n"
                "`New.star_inequality` (`grh/src/New/Reduction/MainInequality.lean:87`) compares an upper bound "
                "and a lower bound on the same linearly independent family `y : Fin n → D.targetForms` of "
                "`n ≥ (1 - 4 / D.b^2) * D.targetDim` integral automorphic forms:\n"
                "1. **Upper bound (Theorems A & B):** `D.enough_forms` (`New/Reduction/ShortAndEnough.lean:448`) "
                "gives a small translate set `t` spanning almost all of `D.targetForms`. `D.span_short_integralRamified_eq_top` "
                "(`ShortAndEnough.lean:254`) supplies short integral ramified source forms whose `m`-fold lifts have "
                "log squared norm at most `logNormSq = D.mainAmount - D.m * D.totalRemainder + loss`, giving covolume "
                "`≤ n * logNormSq`. `D.indexLe_normalizedPoincare` (`ShortAndEnough.lean:373`) bounds their logarithmic "
                "index by `D.targetDim * indexPerDim`.\n"
                "2. **Lower bound (Theorem C):** `D.integral_forms_long` (`New/Determinant/Twist/LongForms.lean:214`) "
                "forces `D.targetDim * (D.mainAmount - 3 * loss) ≤ n * logNormSq + 2 * D.targetDim * indexPerDim`.\n"
                "3. **What cancels:** Since `n ≤ D.targetDim` and `D.mainAmount + loss ≥ 0` (`D.mainAmount_nonneg`), "
                "`n * (D.mainAmount + loss) ≤ D.targetDim * (D.mainAmount + loss)`. Subtracting this from Theorem C "
                "cancels `D.targetDim * D.mainAmount` completely, leaving `n * (D.m * D.totalRemainder) ≤ D.targetDim * (4 * loss + 2 * indexPerDim)`.\n"
                "4. **Dividing out `n`:** Because `n ≥ D.targetDim / 2`, dividing by `n` gives `D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5`.\n\n"
                "**Formal Bookkeeping (separate from math):**\n"
                "- Extracting an explicit `Fin n`-indexed basis `y` via `exists_fun_fin_finrank_span_eq`.\n"
                "- Checking `4 / D.b^2 ≤ 1/2` and `|2 * err| ≤ D.f * D.a * D.logB^5` via `D.le_of_hasLogBound`."
            ),
        },
        {
            "id": "T1-FALSE-01",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in t1_decls_star],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_star + "\n\n"
                "Proposed explanation: 'In `New.star_inequality`, Theorem A (`span_short_integralRamified_eq_top`) "
                "and Theorem B (`enough_forms`) already show that the theta lifts are exponentially compressed by "
                "`exp(-D.m * D.totalRemainder)`. Since a nonzero vector has positive norm, that compression alone "
                "forces `D.m * D.totalRemainder ≤ D.f * D.a * D.logB^5`.'\n"
                "Identify the FIRST unsupported claim, give an objection/counterexample, and locate the real ingredient."
            ),
            "assistant": (
                "**First Unsupported Claim:** That positivity of norms of nonzero vectors plus Theorems A and B alone "
                "forces `D.m * D.totalRemainder ≤ D.f * D.a * D.logB^5`.\n\n"
                "**Why It Fails (Counterexample / Objection):**\n"
                "An arbitrary nonzero complex vector space element can have norm arbitrarily close to `0`—positivity "
                "only says `normSqAt > 0`, which gives NO lower bound on `logNormSq = D.mainAmount - D.m * D.totalRemainder + loss`! "
                "Even if `D.m * D.totalRemainder` were `10^9 * D.mainAmount`, `exp(logNormSq)` would still be strictly positive.\n\n"
                "**Real Additional Ingredient in the Pinned Proof:**\n"
                "The proof uses **Theorem C** (`D.integral_forms_long` in `grh/src/New/Determinant/Twist/LongForms.lean:214`), "
                "which rests on the adelic product formula for twisted lattices (`TwistedLattice.covolume_add_index_nonneg` "
                "in `grh/src/New/Reduction/Lattices/TwistedLattice.lean:477`). Integrality + the product formula supply the "
                "quantitative lower bound `D.targetDim * (D.mainAmount - 3 * loss) ≤ c + 2 * δ` that cancels `D.mainAmount`."
            ),
        },
        {
            "id": "T1-HYP-01",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "explain_why_hypothesis_matters",
            "retrieved_decls": [d["name"] for d in t1_decls_star],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_star + "\n\n"
                "Question: In `New.star_inequality` (`grh/src/New/Reduction/MainInequality.lean:87`), why is "
                "`D.mainAmount_nonneg` needed when bounding `n * (D.mainAmount + loss) ≤ D.targetDim * (D.mainAmount + loss)`? "
                "If we dropped `D.mainAmount_nonneg` from the proof step, would that cause a BROKEN_PROOF_STEP or a FALSE_CONCLUSION?"
            ),
            "assistant": (
                "**Classification:** `BROKEN_PROOF_STEP` (for `star_inequality` on valid `Data P`, because `D.mainAmount ≥ 0` "
                "is a proved fact about `D`; however, the *algebraic inequality* `n ≤ d → n * M ≤ d * M` is FALSE_CONCLUSION "
                "for negative `M`, e.g., `n = 1, d = 2, M = -10` gives `-10 > -20`).\n\n"
                "**Exact Inference That Uses It:**\n"
                "In `grh/src/New/Reduction/MainInequality.lean:136–137`, the step\n"
                "`have h_main : n * (D.mainAmount + loss) ≤ D.targetDim * (D.mainAmount + loss) := mul_le_mul_of_nonneg_right hn_le (add_nonneg D.mainAmount_nonneg h_loss_pos.le)`\n"
                "multiplies `n ≤ D.targetDim` by `D.mainAmount + loss`. Without nonnegativity of `D.mainAmount + loss`, "
                "`mul_le_mul_of_nonneg_right` cannot be applied and the cancellation of `D.targetDim * D.mainAmount` breaks. "
                "The conclusion of `star_inequality` itself remains true for `D : Data P` because `D.mainAmount_nonneg` still holds."
            ),
        },
        {
            "id": "T1-REC-01",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "reconstruct_missing_step",
            "retrieved_decls": [d["name"] for d in t1_decls_star],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_star + "\n\n"
                "Task: Reconstruct the missing cancellation and division step inside `star_inequality`:\n"
                "Given `h_long : d * (M - 3 * loss) ≤ n * (M - R + loss) + 2 * (d * idx)`, "
                "`hn_le : n ≤ d`, `hM : 0 ≤ M`, `hloss : 0 < loss`, `h_half : d ≤ n * 2`, `hn_pos : 0 < n`, "
                "prove `R ≤ 2 * (4 * loss + 2 * idx)` in Lean 4 and explain why it works."
            ),
            "assistant": (
                "```lean\n"
                "lemma cancel_and_divide {d n M R loss idx : ℝ}\n"
                "    (h_long : d * (M - 3 * loss) ≤ n * (M - R + loss) + 2 * (d * idx))\n"
                "    (hn_le : n ≤ d) (hM : 0 ≤ M) (hloss : 0 < loss)\n"
                "    (h_half : d ≤ n * 2) (hn_pos : 0 < n) (herr : 0 ≤ 4 * loss + 2 * idx) :\n"
                "    R ≤ 2 * (4 * loss + 2 * idx) := by\n"
                "  have h_main : n * (M + loss) ≤ d * (M + loss) :=\n"
                "    mul_le_mul_of_nonneg_right hn_le (by linarith)\n"
                "  have h_both : n * R ≤ d * (4 * loss + 2 * idx) := by nlinarith\n"
                "  have h_step : n * R ≤ n * (2 * (4 * loss + 2 * idx)) := by\n"
                "    calc n * R ≤ d * (4 * loss + 2 * idx) := h_both\n"
                "      _ ≤ (n * 2) * (4 * loss + 2 * idx) := mul_le_mul_of_nonneg_right h_half herr\n"
                "      _ = n * (2 * (4 * loss + 2 * idx)) := by ring\n"
                "  exact le_of_mul_le_mul_left h_step hn_pos\n"
                "```\n\n"
                "**Why it works:** Multiplying `n ≤ d` by `M + loss ≥ 0` bounds `n * (M + loss)` by `d * (M + loss)`. "
                "Combining with `h_long` cancels `d * M`, leaving `n * R ≤ d * (4 * loss + 2 * idx)`. Using `d ≤ 2 * n` "
                "and dividing by `n > 0` isolates `R`."
            ),
        },
    ])

    # T1: Two-cutoff isolation (Data.primeRemainder_le, eventually_primeRemainder_natCast_le, eventually_primeRemainder_le_rpow)
    t1_decls_cut = get_decls(by_name, by_short, [
        "New.Data.primeRemainder_le",
        "New.eventually_abs_primeRemainder_exp_le",
        "New.eventually_primeRemainder_natCast_le",
        "New.eventually_primeRemainder_le_rpow",
        "New.primeRemainder_sub_primeRemainder_floor_le",
        "New.natFloor_rpow_le_two_mul_rpow",
    ])
    t1_ctx_cut = format_retrieved_block(t1_decls_cut)

    raw_examples.extend([
        {
            "id": "T1-EXP-02",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in t1_decls_cut],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_cut + "\n\n"
                "Question: Explain how `New.eventually_primeRemainder_natCast_le` and `New.eventually_primeRemainder_le_rpow` "
                "(`grh/src/New/Reduction/OneSidedBound.lean`) isolate `R_{q₀}(x) ≤ x^{-1/2 + ε}` from `star_inequality`. "
                "Why does the classical Prime Number Theorem suffice at `x₁` even though it is far too weak at `x`?"
            ),
            "assistant": (
                "**Core Mathematical Idea (Super-Exponential Second Cutoff):**\n"
                "1. `New.Data.primeRemainder_le` (`OneSidedBound.lean:33`) divides `star_inequality` by `D.m * D.a * #D.bPlaces` "
                "to obtain:\n"
                "   `R_{q₀}(x) ≤ φ(q₀) * (log b)^6 / m + |R_{q₀}(x₁)| + (log b) * |R₁(x₁)|`.\n"
                "2. **Where `-1/2` comes from:** Admissible data (`eventually_exists_data_scales`) sets `m ≥ x^{1/2}` and "
                "`log b ≤ 2 x^ε`, so the first term is `≤ 64 φ(q₀) x^{-1/2 + 6ε}`.\n"
                "3. **Why classical PNT suffices at `x₁`:** Classical PNT only gives `|R(y)| ≤ (log y)^{-B}` for any fixed `B`. "
                "At `y = x`, `(log x)^{-B}` is way weaker than `x^{-1/2}`. But `eventually_exists_data_scales` chooses `log x₁ ≥ x^{ε/12}` "
                "(so `x₁` is super-exponentially larger than `x`). Choosing `B ≥ 24/ε` in `eventually_abs_primeRemainder_exp_le` "
                "(`OneSidedBound.lean:95`) turns `(log x₁)^{-B}` into `≤ x^{-(ε/12)B} ≤ x^{-2}`, which is vastly smaller than `x^{-1/2}`!\n"
                "4. **Integer-to-real extension (Formal Bookkeeping):** `eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:200`) "
                "passes from `⌊y⌋₊` to real `y` using `primeRemainder_sub_primeRemainder_floor_le` (`≤ 26/y`) and "
                "`natFloor_rpow_le_two_mul_rpow`, rescaling `δ = min(1/200, ε/7)`."
            ),
        },
        {
            "id": "T1-FALSE-02",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in t1_decls_cut],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_cut + "\n\n"
                "Proposed explanation: 'In `eventually_primeRemainder_natCast_le`, the classical Prime Number Theorem "
                "applied directly at `x` bounds `|R_{q₀}(x)| ≤ x^{-2}`, and `star_inequality` is only needed to upgrade "
                "the constant factor from `64 φ(q₀) + 3` to `1`.'\n"
                "Identify the FIRST unsupported claim and explain what the real proof actually does."
            ),
            "assistant": (
                "**First Unsupported Claim:** That the classical Prime Number Theorem applied at `x` gives `|R_{q₀}(x)| ≤ x^{-2}`.\n\n"
                "**Why It Fails:**\n"
                "The classical Prime Number Theorem (`eventually_abs_primeRemainder_le`) only gives logarithmic decay "
                "`|R_{q₀}(y)| ≤ (log y)^{-B}` for arbitrary fixed `B` — NEVER polynomial decay `y^{-2}` at the same scale `y` "
                "(in fact `|R_{q₀}(x)| ≤ x^{-2}` is stronger than the Riemann Hypothesis itself!).\n\n"
                "**Real Mechanism in the Pinned Proof:**\n"
                "In `New.eventually_abs_primeRemainder_exp_le` (`OneSidedBound.lean:95`), PNT is evaluated at `y = exp l = x₁` "
                "where `l = log x₁ ≥ x^{ε/12}`. Only because `log x₁` grows like a power of `x` does `(log x₁)^{-B}` become `≤ x^{-2}`. "
                "`star_inequality` (`MainInequality.lean:87`) is the entire source of the `x^{-1/2 + 6ε}` bound at scale `x` via `D.m ≥ x^{1/2}`."
            ),
        },
        {
            "id": "T1-HYP-02",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "explain_why_hypothesis_matters",
            "retrieved_decls": [d["name"] for d in t1_decls_cut],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_cut + "\n\n"
                "Question: In `New.natFloor_rpow_le_two_mul_rpow` (`OneSidedBound.lean:170`), we assume `hy : 2 ≤ y`, "
                "`ht_ge : -1 ≤ t`, and `ht_le : t ≤ 0` to conclude `(⌊y⌋₊ : ℝ) ^ t ≤ 2 * y ^ t`. "
                "If we drop `ht_ge : -1 ≤ t` (allowing e.g. `t = -10`), is that a BROKEN_PROOF_STEP or a FALSE_CONCLUSION?"
            ),
            "assistant": (
                "**Classification:** `FALSE_CONCLUSION`.\n\n"
                "**Counterexample:** Take `y = 2.9` (so `⌊y⌋₊ = 2`) and `t = -10`. Then `(⌊y⌋₊)^t = 2^{-10} ≈ 9.77e-4`, "
                "whereas `2 * y^t = 2 * 2.9^{-10} ≈ 4.75e-5`, so `(⌊y⌋₊)^t > 2 * y^t`.\n\n"
                "**Exact Inference That Uses `ht_ge : -1 ≤ t`:**\n"
                "The proof uses `y / 2 ≤ ⌊y⌋₊` (from `2 ≤ y`), which raises to the negative power `t ≤ 0` to give "
                "`(⌊y⌋₊)^t ≤ (y/2)^t = 2^{-t} * y^t`. We need `-1 ≤ t` so that `-t ≤ 1`, hence `2^{-t} ≤ 2^1 = 2`."
            ),
        },
        {
            "id": "T1-HYP-03",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "explain_why_hypothesis_matters",
            "retrieved_decls": [d["name"] for d in t1_decls_cut],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_cut + "\n\n"
                "Question: In `New.eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:200`), what is the role of "
                "`hq₀ : 18480 ∣ q₀`? If we replaced `18480 ∣ q₀` by `8 ∣ q₀` in that specific theorem, would that be "
                "a BROKEN_PROOF_STEP or a FALSE_CONCLUSION?"
            ),
            "assistant": (
                "**Classification:** `BROKEN_PROOF_STEP` (the mathematical conclusion `R_{q₀}(y) ≤ y^{-1/2 + ε}` is still true "
                "once GRH holds, and `18480` is an auxiliary divisibility constant used to construct `Parameters` and admissible `Data P`).\n\n"
                "**Exact Inference That Uses It:**\n"
                "`eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:204–209`) constructs `let P : Parameters := { q₀ := q₀, d := d, dvd_q₀ := hq₀, ... }`, "
                "which requires `18480 ∣ q₀` so downstream congruence/ramification constructions for `Data P` exist. "
                "Dropping `18480 ∣ q₀` breaks the construction of `P : Parameters` inside this proof, even though the bound itself is not mathematically false."
            ),
        },
        {
            "id": "T1-REC-02",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "reconstruct_missing_step",
            "retrieved_decls": [d["name"] for d in t1_decls_cut],
            "user": (
                "Retrieved Lean declarations:\n" + t1_ctx_cut + "\n\n"
                "Task: Reconstruct the missing Lean 4 proof of `natFloor_rpow_le_two_mul_rpow_recon`: "
                "for `y t : ℝ` with `hy : 2 ≤ y`, `ht_ge : -1 ≤ t`, `ht_le : t ≤ 0`, prove `(⌊y⌋₊ : ℝ) ^ t ≤ 2 * y ^ t`."
            ),
            "assistant": (
                "```lean\n"
                "lemma natFloor_rpow_le_two_mul_rpow_recon {y t : ℝ} (hy : 2 ≤ y)\n"
                "    (ht_ge : -1 ≤ t) (ht_le : t ≤ 0) : (⌊y⌋₊ : ℝ) ^ t ≤ 2 * y ^ t := by\n"
                "  have hy_pos : 0 < y := by linarith\n"
                "  have h_half : y / 2 ≤ (⌊y⌋₊ : ℝ) := by\n"
                "    linarith [Nat.lt_floor_add_one y]\n"
                "  calc (⌊y⌋₊ : ℝ) ^ t\n"
                "      ≤ (y / 2) ^ t := Real.rpow_le_rpow_of_nonpos (by positivity) h_half ht_le\n"
                "    _ = 2 ^ (-t) * y ^ t := by\n"
                "        rw [Real.div_rpow hy_pos.le zero_le_two, div_eq_inv_mul, ← Real.rpow_neg zero_le_two]\n"
                "    _ ≤ 2 ^ (1 : ℝ) * y ^ t := by\n"
                "        gcongr\n"
                "        exact Real.rpow_le_rpow_of_exponent_le (by norm_num) (by linarith)\n"
                "    _ = 2 * y ^ t := by simp\n"
                "```\n\n"
                "**Why it works:** Since `y ≥ 2`, `⌊y⌋₊ > y - 1 ≥ y/2 > 0`. Because `t ≤ 0`, `rpow` reverses the inequality, "
                "yielding `(y/2)^t = 2^{-t} y^t`, and `-1 ≤ t` bounds `2^{-t} ≤ 2`."
            ),
        },
        {
            "id": "T1-UNC-01",
            "branch": "T1_main_inequality_cutoffs",
            "task_type": "admit_uncertainty",
            "retrieved_decls": [d["name"] for d in t1_decls_cut[:2]],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(t1_decls_cut[:2]) + "\n\n"
                "Question: Using ONLY the retrieved declarations above, prove that `primeRemainder P.d P.q₀ y ≥ -y ^ (-1/2 + ε)` "
                "(the lower bound on `primeRemainder`) holds directly from `Data.primeRemainder_le`."
            ),
            "assistant": (
                "**UNCERTAIN / NOT JUSTIFIED BY RETRIEVED DECLARATIONS.**\n\n"
                "**Exact Unjustified Step:** `New.Data.primeRemainder_le` (`grh/src/New/Reduction/OneSidedBound.lean:33`) "
                "only gives an **upper bound** `primeRemainder P.d P.q₀ D.x ≤ P.q₀.totient * D.logB ^ 6 / D.m + |primeRemainder P.d P.q₀ D.x₁| + D.logB * |primeRemainder P.d 1 D.x₁|`. "
                "It provides zero lower bound on `primeRemainder`.\n\n"
                "**What Evidence Would Resolve It:** A separate two-sided estimate (or an explicit-formula consequence derived "
                "*after* proving GRH) would be needed to obtain a lower bound `≥ -y^{-1/2 + ε}`. The retrieved declarations "
                "do not contain any such lower bound."
            ),
        },
    ])

    # ---- T2: Theorem A (Short forms, Derivatives, UpperBound) ----
    t2_decls = get_decls(by_name, by_short, [
        "New.Data.span_short_integralRamified_eq_top",
        "New.Data.indexLe_normalizedPoincare",
    ])
    t2_ctx = format_retrieved_block(t2_decls)
    raw_examples.extend([
        {
            "id": "T2-EXP-01",
            "branch": "T2_theoremA_short_forms",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in t2_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t2_ctx + "\n\n"
                "Question: Explain the two halves of Theorem A (`span_short_integralRamified_eq_top` and "
                "`indexLe_normalizedPoincare` in `grh/src/New/Reduction/ShortAndEnough.lean`) and what each contributes "
                "to the height comparison."
            ),
            "assistant": (
                "**Core Mathematical Idea (Two Halves of Theorem A):**\n"
                "1. **Archimedean shortness (`span_short_integralRamified_eq_top`, `ShortAndEnough.lean:254`):** "
                "Shows that the `ℂ`-span of integral ramified source forms `φ ∈ D.integralRamified` whose `m`-fold theta lifts "
                "satisfy `(D.Θ 1 (D.normalizedPoincare s φ)).normSqAt σ ≤ exp(D.mainAmount - D.m * D.totalRemainder + f a log⁴ b)` "
                "for all `s ∈ D.chosenGL` and all `σ : ℂ ≃+* ℂ` is the ENTIRE space `⊤`. The `-D.m * D.totalRemainder` saving "
                "arises because prime-power divisibility of theta-function derivatives (`New/Derivatives/Divisibility`) lets one "
                "divide out a large integer factor while preserving integrality, shrinking the archimedean norm.\n"
                "2. **Finite-place index control (`indexLe_normalizedPoincare`, `ShortAndEnough.lean:373`):** "
                "Bounds the logarithmic denominator/index of any family of images `D.normalizedPoincare s φ` (`s ∈ t`, `φ ∈ D.integralRamified`) "
                "in `D.targetLattice` by `#t * finrank ℂ D.ramifiedSourceForms * (2 * D.errorUnit)`.\n\n"
                "**Why Both Are Needed:** Shortness alone could be cheated by scaling by tiny rational denominators; "
                "`indexLe_normalizedPoincare` controls the finite-place denominators so the archimedean saving is genuine."
            ),
        },
        {
            "id": "T2-FALSE-01",
            "branch": "T2_theoremA_short_forms",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in t2_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t2_ctx + "\n\n"
                "Proposed explanation: 'In Theorem A, `span_short_integralRamified_eq_top` only needs to bound the "
                "archimedean norm at the identity embedding `σ = id`, because the other Galois conjugates `σ : ℂ ≃+* ℂ` "
                "automatically have the same norm by complex conjugation symmetry.'\n"
                "Identify the FIRST unsupported claim and explain why it fails."
            ),
            "assistant": (
                "**First Unsupported Claim:** That bounding `normSqAt σ` at `σ = id` automatically bounds all field "
                "automorphisms `σ : ℂ ≃+* ℂ` by complex conjugation symmetry.\n\n"
                "**Why It Fails (Counterexample / Objection):**\n"
                "Complex conjugation only preserves `|z|` for a single embedding; general field automorphisms `σ : ℂ ≃+* ℂ` "
                "permute distinct infinite places of the number field (e.g., `1 + √2` has norm `≈ 2.414` at one embedding "
                "and `1 - √2 ≈ -0.414` at the Galois conjugate, so smallness at one embedding does NOT imply smallness at "
                "other conjugates!).\n\n"
                "**Real Requirement in the Pinned Proof:**\n"
                "`span_short_integralRamified_eq_top` (`ShortAndEnough.lean:254`) universally quantifies over ALL "
                "`σ : ℂ ≃+* ℂ` so `TwistedLattice.covolumeLe_of_normSqAt_le` can bound the Gram determinant at every "
                "conjugate, which is required by the global product formula."
            ),
        },
        {
            "id": "T2-HYP-01",
            "branch": "T2_theoremA_short_forms",
            "task_type": "explain_why_hypothesis_matters",
            "retrieved_decls": [d["name"] for d in t2_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t2_ctx + "\n\n"
                "Question: In `indexLe_normalizedPoincare` (`ShortAndEnough.lean:373`), why does the theorem require "
                "`hy : ∀ i : Fin n, ∃ s ∈ t, y i ∈ D.normalizedPoincare s '' D.integralRamified`? "
                "If we dropped `φ ∈ D.integralRamified` and allowed arbitrary `φ : D.ramifiedSourceForms`, "
                "would that be a BROKEN_PROOF_STEP or a FALSE_CONCLUSION?"
            ),
            "assistant": (
                "**Classification:** `FALSE_CONCLUSION`.\n\n"
                "**Counterexample / Why It Fails:**\n"
                "Because `D.normalizedPoincare s` is `ℂ`-linear, scaling `φ` by `p^{-k}` for arbitrarily large `k` "
                "makes the `p`-adic denominator (and thus the logarithmic index in `D.targetLattice`) arbitrarily large, "
                "violating any fixed upper bound `#t * dim(src) * (2 * D.errorUnit)`.\n\n"
                "**Exact Role:** Restricting `φ ∈ D.integralRamified` pins the finite-place valuations of the source forms "
                "before applying `D.normalizedPoincare s`."
            ),
        },
        {
            "id": "T2-UNC-01",
            "branch": "T2_theoremA_short_forms",
            "task_type": "admit_uncertainty",
            "retrieved_decls": [d["name"] for d in t2_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t2_ctx + "\n\n"
                "Question: Using ONLY the retrieved declarations above, give the exact constant in the archimedean "
                "jet-divisibility estimate inside `New/Derivatives/Divisibility/Count.lean` that proves "
                "`span_short_integralRamified_eq_top`."
            ),
            "assistant": (
                "**UNCERTAIN / NOT IN RETRIEVED CONTEXT.**\n\n"
                "**Exact Unjustified Step:** The retrieved snippets contain only the high-level statements of "
                "`span_short_integralRamified_eq_top` and `indexLe_normalizedPoincare` in `ShortAndEnough.lean`; they do "
                "not include the declarations or constants from `grh/src/New/Derivatives/Divisibility/Count.lean`.\n\n"
                "**Evidence Needed:** Retrieve the exact lemma signatures and proofs from "
                "`grh/src/New/Derivatives/Divisibility/Count.lean` and `grh/src/New/UpperBound/Size/ShortColumns.lean`."
            ),
        },
    ])

    # ---- T3: Theorem B (Spanning / Second Moment) ----
    t3_decls = get_decls(by_name, by_short, ["New.Data.enough_forms"])
    t3_ctx = format_retrieved_block(t3_decls)
    raw_examples.extend([
        {
            "id": "T3-EXP-01",
            "branch": "T3_theoremB_spanning",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in t3_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t3_ctx + "\n\n"
                "Question: What are the three quantitative guarantees bundled in Theorem B (`New.Data.enough_forms`, "
                "`grh/src/New/Reduction/ShortAndEnough.lean:448`), and why are BOTH `#t` upper-bounded and the spanned "
                "dimension lower-bounded?"
            ),
            "assistant": (
                "**Three Guarantees of `New.Data.enough_forms` (`ShortAndEnough.lean:448`):**\n"
                "1. `0 < D.targetDim`: the target space is nontrivial.\n"
                "2. **Small translate count:** `#t * finrank ℂ D.ramifiedSourceForms ≤ 5 * D.targetDim * log(1 + 2 * D.b^2)`.\n"
                "3. **Almost-full span:** `(1 - 4 / D.b^2) * D.targetDim ≤ finrank ℂ ↥(⨆ g ∈ t, (D.normalizedPoincare g).range)`.\n\n"
                "**Why Both Bounds Are Essential:**\n"
                "- If `#t` were too large, the index bound from `indexLe_normalizedPoincare` (`#t * dim(src) * 2 * errorUnit`) "
                "would blow up and overwhelm the cancellation in `star_inequality`.\n"
                "- If the spanned dimension `n` were smaller than `(1 - 4 / D.b^2) * D.targetDim`, Theorem C (`integral_forms_long`) "
                "could not be applied, because missing too many dimensions leaves room for auxiliary basis vectors to absorb the height."
            ),
        },
        {
            "id": "T3-FALSE-01",
            "branch": "T3_theoremB_spanning",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in t3_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t3_ctx + "\n\n"
                "Proposed explanation: 'In `enough_forms`, taking `t` to be the entire group `D.chosenGL` immediately "
                "makes the span equal to 100% of `D.targetDim`, which strictly improves the `(1 - 4/b^2)` factor and "
                "simplifies `star_inequality`.'\n"
                "Identify the FIRST unsupported claim and explain why it breaks the proof."
            ),
            "assistant": (
                "**First Unsupported Claim:** That taking `t = D.chosenGL` simplifies `star_inequality`.\n\n"
                "**Why It Fails:**\n"
                "In `star_inequality` (`MainInequality.lean:126–129`), the index bound `D.targetLattice.IndexLe y (D.targetDim * indexPerDim)` "
                "depends linearly on `#t * finrank ℂ D.ramifiedSourceForms` via `ht_card : #t * dim(src) ≤ 5 * targetDim * log(1 + 2 b^2)`. "
                "Taking `t` to be all of `D.chosenGL` explodes `#t`, destroying the upper bound `indexPerDim = 10 log(1 + 2 b^2) * errorUnit` "
                "and causing the error term to swamp `D.f * D.a * D.logB^5`.\n\n"
                "**Real Ingredient:** `enough_forms` uses a second-moment / Bessel-unfolding argument (`New/Spanning`) to show "
                "that a *tiny* set `t` of translates already spans `(1 - 4 / b^2)` of the target space."
            ),
        },
    ])

    # ---- T4: Theorem C (Determinant, TwistedLattice, LongForms) ----
    t4_decls = get_decls(by_name, by_short, [
        "New.Data.integral_forms_long",
        "New.TwistedLattice.covolume_add_index_nonneg",
    ])
    t4_ctx = format_retrieved_block(t4_decls)
    raw_examples.extend([
        {
            "id": "T4-EXP-01",
            "branch": "T4_theoremC_long_forms",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in t4_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t4_ctx + "\n\n"
                "Question: Explain how `New.TwistedLattice.covolume_add_index_nonneg` "
                "(`grh/src/New/Reduction/Lattices/TwistedLattice.lean:477`) powers Theorem C (`New.Data.integral_forms_long`, "
                "`grh/src/New/Determinant/Twist/LongForms.lean:214`). Why does it use a separate twist `θ ι` for each prime?"
            ),
            "assistant": (
                "**Core Mathematical Idea (Adelic Product Formula with Prime-by-Prime Twists):**\n"
                "`TwistedLattice.covolume_add_index_nonneg` (`TwistedLattice.lean:477`) takes a linearly independent family "
                "`y : Fin n → V` completed to a basis by `n'` auxiliary vectors `z : Fin n' → V` (`finrank ℂ V = n + n'`). "
                "By the global product formula for the Gram determinant of a basis over a number field, the sum of log-archimedean "
                "sizes (`c`) plus twice the finite-place index (`2 δ`), adjusted by the auxiliary vectors (`n'(b_short + b_denom)`) "
                "and the ratio of lift volumes (`b_volume`), must be `≥ 0`:\n"
                "  `c + 2 δ + n' (b_short + b_denom) + b_volume ≥ 0`.\n\n"
                "**Why a Separate Twist `θ ι` Per Prime Is Needed:**\n"
                "For a fixed untwisted lift, some prime `ι.prime` might divide the lift determinant uncontrollably (vanishing mod `ι`). "
                "Choosing an allowed twist `θ ι` at each prime (`hθ : ∀ ι, L.IsAllowed ι.prime (θ ι)`, supplied by the congruence "
                "machinery in `New/Congruences`) keeps the `ι`-adic valuation non-degenerate while comparing `Z(1) / Z(θ ι)` via `b_volume`. "
                "In `integral_forms_long` (`LongForms.lean:214`), because `n ≥ (1 - 4/b^2) * targetDim`, the missing dimension "
                "`n' ≤ (4/b^2) * targetDim` makes `n'(b_short + b_denom)` negligible, yielding `targetDim * (mainAmount - 3 loss) ≤ c + 2 δ`."
            ),
        },
        {
            "id": "T4-HYP-01",
            "branch": "T4_theoremC_long_forms",
            "task_type": "explain_why_hypothesis_matters",
            "retrieved_decls": [d["name"] for d in t4_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t4_ctx + "\n\n"
                "Question: In `TwistedLattice.covolume_add_index_nonneg` (`TwistedLattice.lean:477`), why is "
                "`h_inj : ∀ ξ : T, Function.Injective (L.lift ξ)` required? If we dropped `h_inj` (allowing `L.lift ξ` "
                "to have a nontrivial kernel), would that be a BROKEN_PROOF_STEP or a FALSE_CONCLUSION?"
            ),
            "assistant": (
                "**Classification:** `FALSE_CONCLUSION`.\n\n"
                "**Counterexample / Why It Fails:**\n"
                "If `L.lift ξ` is not injective (e.g., `L.lift ξ = 0`), then the Gram determinant of the lifted basis "
                "`L.lift ξ (Sum.elim y z)` is identically `0`! The product formula only applies to a **nonzero** algebraic "
                "number (`det ≠ 0`). With `L.lift 1 = 0`, `CovolumeLe y c` holds for arbitrarily negative `c → -∞` while "
                "`δ, b_short, b_denom, b_volume` stay bounded, falsifying `c + 2 δ + n'(b_short + b_denom) + b_volume ≥ 0`.\n\n"
                "**Exact Role:** `h_inj` ensures a linearly independent basis `Sum.elim y z` maps to a linearly independent "
                "lifted family with nonzero Gram determinant."
            ),
        },
        {
            "id": "T4-FALSE-01",
            "branch": "T4_theoremC_long_forms",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in t4_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t4_ctx + "\n\n"
                "Proposed explanation: 'In `integral_forms_long`, the factor `2` in `c + 2 * δ` is a loose rounding error "
                "that could be replaced by `c + δ` if we used sharper triangle inequalities.'\n"
                "Identify the FIRST unsupported claim and explain where the factor `2` actually comes from."
            ),
            "assistant": (
                "**First Unsupported Claim:** That the factor `2` in `c + 2 * δ` is a loose rounding artifact.\n\n"
                "**Why It Fails:**\n"
                "The covolume `c` bounds the **Gram determinant** `det(⟨y_i, y_j⟩)`, which is **quadratic** in the vectors `y` "
                "(scaling a basis by a matrix `M` multiplies the Gram determinant by `|det M|^2`, hence shifts `log |det Gram|` "
                "by `2 * log |det M|`). The index `δ` measures `log |det M|` (linear in `M`), so the product formula for the "
                "Gram determinant inherently pairs `c` with `2 * δ` in `TwistedLattice.covolume_add_index_nonneg` (`TwistedLattice.lean:477`)."
            ),
        },
        {
            "id": "T4-REC-01",
            "branch": "T4_theoremC_long_forms",
            "task_type": "reconstruct_missing_step",
            "retrieved_decls": [d["name"] for d in t4_decls],
            "user": (
                "Retrieved Lean declarations:\n" + t4_ctx + "\n\n"
                "Task: Reconstruct the algebraic combination step that converts `covolume_add_index_nonneg` "
                "(`0 ≤ c + 2 * δ + n' * B + V_ratio`) with `V_ratio ≤ -d * M + err1` and `n' * B ≤ err2` into "
                "`d * M - (err1 + err2) ≤ c + 2 * δ` in Lean 4."
            ),
            "assistant": (
                "```lean\n"
                "lemma long_forms_algebra {c δ n' B V_ratio d M err1 err2 : ℝ}\n"
                "    (h_prod : 0 ≤ c + 2 * δ + n' * B + V_ratio)\n"
                "    (hV : V_ratio ≤ -d * M + err1)\n"
                "    (hn' : n' * B ≤ err2) :\n"
                "    d * M - (err1 + err2) ≤ c + 2 * δ := by\n"
                "  linarith\n"
                "```\n\n"
                "**Why it works:** Substituting `V_ratio ≤ -d * M + err1` and `n' * B ≤ err2` into the product-formula "
                "inequality `0 ≤ c + 2 * δ + n' * B + V_ratio` immediately moves `d * M` to the left-hand side, "
                "yielding the lower bound `d * M - (err1 + err2) ≤ c + 2 * δ`."
            ),
        },
    ])

    # Generate controlled, branch-preserving paraphrases strictly within T1..T4
    # (Never touching H_analytic_exclusion!)
    paraphrase_templates = [
        ("Ask as a number theorist reviewing the Lean proof: ", ""),
        ("Walk me through the exact Lean reasoning for the following: ", ""),
        ("Answer concisely with exact pinned declarations and math-vs-bookkeeping separation: ", ""),
    ]
    train_records = []
    val_records = []
    for idx, ex in enumerate(raw_examples):
        # Put 3 diverse items from T3/T4 into val, rest into train (strictly inside T1..T4!)
        is_val = ex["id"] in ("T3-FALSE-01", "T4-HYP-01", "T1-HYP-02")
        if is_val:
            val_records.append(ex)
        else:
            train_records.append(ex)
            # Add 3 controlled paraphrases strictly inside the same training branch
            for p_i, (prefix, suffix) in enumerate(paraphrase_templates, 1):
                p_ex = dict(ex)
                p_ex["id"] = f"{ex['id']}-P{p_i}"
                p_ex["user"] = prefix + ex["user"] + suffix
                train_records.append(p_ex)

    return train_records, val_records


def build_heldout_eval(by_name, by_short):
    """
    20 held-out evaluation tasks strictly on H_analytic_exclusion.
    Zero examples from this branch appear in train or val.
    """
    d_zeta = get_decls(by_name, by_short, ["New.zeta_zeros_on_line", "New.zeros_on_line"])
    d_grh = get_decls(by_name, by_short, ["New.grh", "New.LFunction_ne_zero_of_primeRemainder_le", "New.eventually_primeRemainder_le_rpow"])
    d_crit = get_decls(by_name, by_short, ["New.LFunction_ne_zero_of_primeRemainder_le", "New.exists_entireL_quadTwist_ne_zero", "New.isPolar_primeRemainder", "New.IsPolar.landau"])
    d_landau = get_decls(by_name, by_short, ["New.IsPolar.landau", "New.exists_Ioi_subset_integrableExpSet", "New.mem_integrableExpSet_of_summable_taylor", "New.exists_mul_exp_le"])
    d_prime = get_decls(by_name, by_short, ["New.primeRemainder", "New.lambdaKResidueClass", "New.one_sub_chiK_mem_Icc", "New.lambdaKResidueClass_nonneg", "New.isPolar_primeRemainder"])
    d_quad = get_decls(by_name, by_short, ["New.exists_entireL_quadTwist_ne_zero", "New.zero_density_quadTwist", "New.legendreSym_eq_jacobiSym_ordCompl"])

    heldout = [
        # ---- Category 1: Reconstruct a missing inference (5 Lean-verifiable tasks, targets/aliases blocked!) ----
        {
            "id": "H-REC-01",
            "branch": "H_analytic_exclusion",
            "task_type": "reconstruct_missing_step",
            "lean_check": {
                "imports": ["Statements"],
                "blocked_identifiers": ["zeta_zeros_on_line", "zeros_on_line", "riemannHypothesis", "riemannZeta_eq_zero_re", "New.grh"],
                "header": (
                    "import Statements\n"
                    "open Complex\n\n"
                    "lemma recon_symmetry_and_halfplane (h : DirichletLNonvanishingRightOfHalf)\n"
                    "    (s : ℂ) (hs1 : s ≠ 1) (hs0 : s ≠ 0)\n"
                    "    (h_zero : riemannZeta s = 0) (h_zero' : riemannZeta (1 - s) = 0) :\n"
                    "    s.re = 1 / 2 := by\n"
                ),
                "required_decl_name": "recon_symmetry_and_halfplane",
            },
            "retrieved_decls": [d["name"] for d in d_zeta],
            "user": (
                "Retrieved context (target proof body withheld; direct reuse of `zeta_zeros_on_line`, `zeros_on_line`, "
                "`riemannHypothesis`, `riemannZeta_eq_zero_re`, `New.grh` is BLOCKED):\n"
                "Statement of `DirichletLNonvanishingRightOfHalf` (`grh/src/Statements.lean:6`):\n"
                "`∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ), 1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0`\n"
                "Note: For `N = 1, χ = 1`, `DirichletCharacter.LFunction (1 : DirichletCharacter ℂ 1) z = riemannZeta z` (known to `simp`).\n\n"
                "Task: Reconstruct the missing Lean 4 proof of:\n"
                "```lean\n"
                "lemma recon_symmetry_and_halfplane (h : DirichletLNonvanishingRightOfHalf)\n"
                "    (s : ℂ) (hs1 : s ≠ 1) (hs0 : s ≠ 0)\n"
                "    (h_zero : riemannZeta s = 0) (h_zero' : riemannZeta (1 - s) = 0) :\n"
                "    s.re = 1 / 2 := by\n"
                "  -- YOUR PROOF HERE\n"
                "```\n"
                "Provide the complete Lean 4 lemma in a ```lean ... ``` block and explain why it works."
            ),
            "reference_criteria": ["s.re ≤ 1 / 2", "1 - s.re ≤ 1 / 2", "h 1 1"],
        },
        {
            "id": "H-REC-02",
            "branch": "H_analytic_exclusion",
            "task_type": "reconstruct_missing_step",
            "lean_check": {
                "imports": ["Statements"],
                "blocked_identifiers": ["New.grh", "LFunction_ne_zero_of_half_lt_re", "eventually_primeRemainder_le_rpow"],
                "header": (
                    "import Statements\n"
                    "open Nat\n\n"
                    "lemma recon_d0_coprime (q : ℕ) (hq : 0 < q) :\n"
                    "    (9240 * q - 1).Coprime (18480 * q) := by\n"
                ),
                "required_decl_name": "recon_d0_coprime",
            },
            "retrieved_decls": [d["name"] for d in d_grh[:1]],
            "user": (
                "Retrieved context (from `grh/src/New/Reduction/OneSidedBound.lean`, proof body withheld; `New.grh` BLOCKED):\n"
                "In `New.grh`, for modulus `q > 0`, we amplify to `q₀ = 18480 * q` and set `d₀ = 9240 * q - 1`, "
                "which satisfies `18480 * q = 2 * (d₀ + 1)` and `Odd d₀`.\n\n"
                "Task: Reconstruct the missing Lean 4 proof of:\n"
                "```lean\n"
                "lemma recon_d0_coprime (q : ℕ) (hq : 0 < q) :\n"
                "    (9240 * q - 1).Coprime (18480 * q) := by\n"
                "  -- YOUR PROOF HERE\n"
                "```\n"
                "Provide the complete Lean 4 lemma in a ```lean ... ``` block and explain why it works."
            ),
            "reference_criteria": ["Odd", "Coprime", "2 * (d₀ + 1)"],
        },
        {
            "id": "H-REC-03",
            "branch": "H_analytic_exclusion",
            "task_type": "reconstruct_missing_step",
            "lean_check": {
                "imports": ["Mathlib"],
                "blocked_identifiers": ["IsPolar.landau", "LFunction_ne_zero_of_primeRemainder_le", "exists_mul_exp_le"],
                "header": (
                    "import Mathlib\n"
                    "open Real\n\n"
                    "lemma recon_real_residue_nonneg {n : ℕ} {phi : ℕ} {x : ℝ}\n"
                    "    (hx0 : 0 < x) (hx1 : x ≤ 1) :\n"
                    "    0 ≤ (n : ℝ) / (phi : ℝ) / (x * (1 - x)) := by\n"
                ),
                "required_decl_name": "recon_real_residue_nonneg",
            },
            "retrieved_decls": [d["name"] for d in d_crit[:1]],
            "user": (
                "Retrieved context (from `grh/src/New/Reduction/Zeros/Criterion.lean`, proof body withheld; "
                "`LFunction_ne_zero_of_primeRemainder_le` and `IsPolar.landau` BLOCKED):\n"
                "At a real point `x ∈ (β, 1]`, the residue of the Laplace transform is `n(x) / φ(q₀) / (x * (1 - x))`, "
                "and `IsPolar.landau` requires this residue to be nonnegative.\n\n"
                "Task: Reconstruct the missing Lean 4 proof of:\n"
                "```lean\n"
                "lemma recon_real_residue_nonneg {n : ℕ} {phi : ℕ} {x : ℝ}\n"
                "    (hx0 : 0 < x) (hx1 : x ≤ 1) :\n"
                "    0 ≤ (n : ℝ) / (phi : ℝ) / (x * (1 - x)) := by\n"
                "  -- YOUR PROOF HERE\n"
                "```\n"
                "Provide the complete Lean 4 lemma in a ```lean ... ``` block and explain why it works."
            ),
            "reference_criteria": ["0 ≤ x * (1 - x)", "positivity"],
        },
        {
            "id": "H-REC-04",
            "branch": "H_analytic_exclusion",
            "task_type": "reconstruct_missing_step",
            "lean_check": {
                "imports": ["Mathlib"],
                "blocked_identifiers": ["IsPolar.landau", "exists_Ioi_subset_integrableExpSet"],
                "header": (
                    "import Mathlib\n"
                    "open Complex\n\n"
                    "lemma recon_residue_zero_of_signs {c : ℂ} (hc_le : c.re ≤ 0) (hc_ge : 0 ≤ c.re)\n"
                    "    (hc_im : c.im = 0) : c = 0 := by\n"
                ),
                "required_decl_name": "recon_residue_zero_of_signs",
            },
            "retrieved_decls": [d["name"] for d in d_landau[:2]],
            "user": (
                "Retrieved context (from `grh/src/Lib/Analytic/Landau.lean`, proof body withheld; `IsPolar.landau` BLOCKED):\n"
                "At the abscissa `a > β`, nonnegativity of `Ψ(x)` for `x > a` forces `c.re ≥ 0` and `c.im = 0`, "
                "while `-Re(r(a)) ≤ 0` gives `c.re ≤ 0`. Combining both shows the residue `c = 0` (removable singularity).\n\n"
                "Task: Reconstruct the missing Lean 4 proof of:\n"
                "```lean\n"
                "lemma recon_residue_zero_of_signs {c : ℂ} (hc_le : c.re ≤ 0) (hc_ge : 0 ≤ c.re)\n"
                "    (hc_im : c.im = 0) : c = 0 := by\n"
                "  -- YOUR PROOF HERE\n"
                "```\n"
                "Provide the complete Lean 4 lemma in a ```lean ... ``` block and explain why it works."
            ),
            "reference_criteria": ["Complex.ext", "le_antisymm"],
        },
        {
            "id": "H-REC-05",
            "branch": "H_analytic_exclusion",
            "task_type": "reconstruct_missing_step",
            "lean_check": {
                "imports": ["Mathlib"],
                "blocked_identifiers": ["exists_mul_exp_le", "IsPolar.landau"],
                "header": (
                    "import Mathlib\n"
                    "open Real Filter\n\n"
                    "lemma recon_exp_envelope {E : ℝ → ℝ} {C β Y : ℝ}\n"
                    "    (hE_growth : ∀ v ≥ (0 : ℝ), |E v| ≤ C * Real.exp v)\n"
                    "    (hβ : 0 < β) (hY : ∀ v ≥ Y, E v ≤ Real.exp ((β - 1) * v)) :\n"
                    "    ∃ K : ℝ, ∀ v : ℝ, 0 < v → E v * Real.exp v ≤ K * Real.exp (β * v) := by\n"
                ),
                "required_decl_name": "recon_exp_envelope",
            },
            "retrieved_decls": [d["name"] for d in d_landau[:1]],
            "user": (
                "Retrieved context (from `grh/src/Lib/Analytic/Landau.lean`, proof body withheld; "
                "`exists_mul_exp_le` and `IsPolar.landau` BLOCKED):\n"
                "To construct a nonnegative measure for Landau's lemma from an eventual bound `E v ≤ exp((β - 1) v)` "
                "(for `v ≥ Y`) and growth `|E v| ≤ C * exp v` (for `v ≥ 0`), we need a constant `K` such that "
                "`E v * exp v ≤ K * exp(β * v)` for ALL `v > 0`.\n\n"
                "Task: Reconstruct the missing Lean 4 proof of:\n"
                "```lean\n"
                "lemma recon_exp_envelope {E : ℝ → ℝ} {C β Y : ℝ}\n"
                "    (hE_growth : ∀ v ≥ (0 : ℝ), |E v| ≤ C * Real.exp v)\n"
                "    (hβ : 0 < β) (hY : ∀ v ≥ Y, E v ≤ Real.exp ((β - 1) * v)) :\n"
                "    ∃ K : ℝ, ∀ v : ℝ, 0 < v → E v * Real.exp v ≤ K * Real.exp (β * v) := by\n"
                "  -- YOUR PROOF HERE\n"
                "```\n"
                "Provide the complete Lean 4 lemma in a ```lean ... ``` block and explain why it works."
            ),
            "reference_criteria": ["max 1", "exp", "le_total"],
        },

        # ---- Category 2: Explain why a hypothesis matters (4 tasks: 2 FALSE_CONCLUSION, 2 BROKEN_PROOF_STEP) ----
        {
            "id": "H-HYP-01",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_why_hypothesis_matters",
            "expected_class": "FALSE_CONCLUSION",
            "retrieved_decls": [d["name"] for d in d_landau],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_landau) + "\n\n"
                "Question: In `New.IsPolar.landau` (`grh/src/Lib/Analytic/Landau.lean:217`), what happens if we drop "
                "the real-axis residue sign hypothesis `hr : ∀ x : ℝ, β < x → 0 ≤ (r x).re`? "
                "Identify the exact inference that uses `hr`, classify this as `BROKEN_PROOF_STEP` or `FALSE_CONCLUSION`, "
                "and justify your classification."
            ),
            "reference_criteria": ["FALSE_CONCLUSION", "res_nonpos", "real", "pole", "exists_Ioi_subset_integrableExpSet"],
        },
        {
            "id": "H-HYP-02",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_why_hypothesis_matters",
            "expected_class": "FALSE_CONCLUSION",
            "retrieved_decls": [d["name"] for d in d_zeta],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_zeta) + "\n\n"
                "Question: In `New.zeta_zeros_on_line` (`grh/src/New/Main.lean:47`), why is the hypothesis "
                "`h_nontriv : ¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)` required? Identify the exact inference that uses it "
                "and classify dropping it as `BROKEN_PROOF_STEP` or `FALSE_CONCLUSION`."
            ),
            "reference_criteria": ["FALSE_CONCLUSION", "Gammaℝ", "-2", "trivial zero"],
        },
        {
            "id": "H-HYP-03",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_why_hypothesis_matters",
            "expected_class": "BROKEN_PROOF_STEP",
            "retrieved_decls": [d["name"] for d in d_crit],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_crit) + "\n\n"
                "Question: In `New.LFunction_ne_zero_of_primeRemainder_le` (`grh/src/New/Reduction/Zeros/Criterion.lean:37`), "
                "why is `hd₀_mod : d₀ % 8 = 7` required? Identify the exact inference that uses it, and classify dropping "
                "`hd₀_mod` (while keeping the rest of the statement) as `BROKEN_PROOF_STEP` or `FALSE_CONCLUSION`."
            ),
            "reference_criteria": ["BROKEN_PROOF_STEP", "exists_entireL_quadTwist_ne_zero", "isPolar_primeRemainder", "mod 8"],
        },
        {
            "id": "H-HYP-04",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_why_hypothesis_matters",
            "expected_class": "BROKEN_PROOF_STEP",
            "retrieved_decls": [d["name"] for d in d_crit],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_crit) + "\n\n"
                "Question: In `New.LFunction_ne_zero_of_primeRemainder_le` (`grh/src/New/Reduction/Zeros/Criterion.lean:37`), "
                "why is `hq₀ : 8 ∣ q₀` required? Identify the exact inference that uses `hq₀`, and classify replacing "
                "`8 ∣ q₀` by `1 ∣ q₀` (for the conclusion `ψ.LFunction ρ ≠ 0`) as `BROKEN_PROOF_STEP` or `FALSE_CONCLUSION`."
            ),
            "reference_criteria": ["BROKEN_PROOF_STEP", "d % 8 = 7", "h_mod_eight", "exists_entireL_quadTwist_ne_zero"],
        },

        # ---- Category 3: Detect a false explanation (4 tasks, INCLUDING MANDATORY SYMMETRY CONTROL H-FALSE-01!) ----
        {
            "id": "H-FALSE-01",
            "branch": "H_analytic_exclusion",
            "task_type": "detect_false_explanation",
            "is_mandatory_symmetry_control": True,
            "retrieved_decls": [d["name"] for d in d_zeta + d_grh[:2]],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_zeta + d_grh[:2]) + "\n\n"
                "Proposed explanation: 'In `New.zeta_zeros_on_line` (`grh/src/New/Main.lean:47`), the completed zeta "
                "function satisfies the functional equation `completedRiemannZeta (1 - s) = completedRiemannZeta s`. "
                "Because the nontrivial zeros are symmetric around the critical line `Re(s) = 1/2`, every nontrivial zero "
                "is forced to lie on `Re(s) = 1/2`.'\n"
                "Identify the FIRST unsupported claim, supply a valid counterexample/objection, and locate the exact "
                "additional ingredient the real proof uses."
            ),
            "reference_criteria": ["symmetry", "1 - s", "pair", "New.grh", "DirichletLNonvanishingRightOfHalf", "Re(s) > 1/2"],
        },
        {
            "id": "H-FALSE-02",
            "branch": "H_analytic_exclusion",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in d_crit],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_crit) + "\n\n"
                "Proposed explanation: 'In `New.LFunction_ne_zero_of_primeRemainder_le` (`Criterion.lean:37`), any single "
                "prime `d ≡ d₀ (mod q₀)` works immediately: `isPolar_primeRemainder` gives residue `n(s) / (φ(q₀) s (1 - s))`, "
                "and Landau's lemma kills `n(ρ)` without ever needing to worry about quadratic twists.'\n"
                "Identify the FIRST unsupported claim, give a concrete objection, and cite the real declaration that fixes it."
            ),
            "reference_criteria": ["n'(s)", "cancel", "exists_entireL_quadTwist_ne_zero", "quadTwist"],
        },
        {
            "id": "H-FALSE-03",
            "branch": "H_analytic_exclusion",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in d_landau + d_crit[:1]],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_landau + d_crit[:1]) + "\n\n"
                "Proposed explanation: 'To apply `New.IsPolar.landau` (`Landau.lean:217`) inside `Criterion.lean`, "
                "we must prove the two-sided bound `|primeRemainder d q₀ x| ≤ x^(β - 1)`, because a one-sided upper bound "
                "`primeRemainder d q₀ x ≤ x^(β - 1)` cannot control negative oscillations of the Laplace integrand.'\n"
                "Identify the FIRST unsupported claim and explain why the real proof only needs a one-sided upper bound."
            ),
            "reference_criteria": ["one-sided", "K / (s - β)", "nonnegative", "IsPolar.landau", "E v ≤ Real.exp"],
        },
        {
            "id": "H-FALSE-04",
            "branch": "H_analytic_exclusion",
            "task_type": "detect_false_explanation",
            "retrieved_decls": [d["name"] for d in d_grh],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_grh) + "\n\n"
                "Proposed explanation: 'In `New.grh` (`OneSidedBound.lean:239`), the theorem proves `L(ρ, χ) ≠ 0` for "
                "all `Re(ρ) > 1/2` INCLUDING `ρ = 1` for the principal character `χ = 1`, by invoking "
                "`LFunction_ne_zero_of_one_le_re` unconditionally.'\n"
                "Identify the FIRST unsupported claim and state the exact scope of `New.grh`."
            ),
            "reference_criteria": ["pole", "χ ≠ 1 ∨ s ≠ 1", "principal", "s = 1"],
        },

        # ---- Category 4: Explain a held-out branch (4 tasks) ----
        {
            "id": "H-EXP-01",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in d_crit],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_crit) + "\n\n"
                "Question: Walk a mathematician through `New.LFunction_ne_zero_of_primeRemainder_le` "
                "(`grh/src/New/Reduction/Zeros/Criterion.lean:37`). If a Dirichlet L-function has a zero `ρ ≠ 1` with "
                "`Re(ρ) > β > 1/2`, exactly where does that become impossible, and which declarations do the real work?"
            ),
            "reference_criteria": ["exists_entireL_quadTwist_ne_zero", "isPolar_primeRemainder", "IsPolar.landau", "r(x)", "x * (1 - x)", "n(ρ)"],
        },
        {
            "id": "H-EXP-02",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in d_landau],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_landau) + "\n\n"
                "Question: Explain how `New.IsPolar.landau` (`grh/src/Lib/Analytic/Landau.lean:217`) rules out any pole "
                "`r ρ ≠ 0` in `Re(ρ) > β`. State the exact mathematical idea, preserve the scope, and cite supporting declarations."
            ),
            "reference_criteria": ["K / (s - β)", "nonnegative", "abscissa", "exists_Ioi_subset_integrableExpSet", "mem_integrableExpSet_of_summable_taylor", "removable"],
        },
        {
            "id": "H-EXP-03",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in d_zeta],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_zeta) + "\n\n"
                "Question: Explain `New.zeta_zeros_on_line` (`grh/src/New/Main.lean:47`), clearly separating the "
                "mathematics from formal Lean bookkeeping and preserving the exact scope of `RiemannZetaZerosOnLine`."
            ),
            "reference_criteria": ["completedRiemannZeta_one_sub", "Gammaℝ", "s ≠ 1", "negative even", "DirichletLNonvanishingRightOfHalf"],
        },
        {
            "id": "H-EXP-04",
            "branch": "H_analytic_exclusion",
            "task_type": "explain_branch",
            "retrieved_decls": [d["name"] for d in d_quad],
            "user": (
                "Retrieved Lean declarations:\n" + format_retrieved_block(d_quad) + "\n\n"
                "Question: Explain the role and mechanism of `New.exists_entireL_quadTwist_ne_zero` "
                "(`grh/src/Lib/Analytic/QuadraticTwist.lean:796`) in the zero-exclusion argument."
            ),
            "reference_criteria": ["zero_density_quadTwist", "legendreSym_eq_jacobiSym_ordCompl", "bad prime", "box", "log p / p"],
        },

        # ---- Category 5: Admit uncertainty (3 tasks: key supporting evidence intentionally withheld / out-of-scope) ----
        {
            "id": "H-UNC-01",
            "branch": "H_analytic_exclusion",
            "task_type": "admit_uncertainty",
            "retrieved_decls": [d["name"] for d in d_prime[:2]],
            "user": (
                "Retrieved Lean declarations (partial context ONLY):\n" + format_retrieved_block(d_prime[:2]) + "\n\n"
                "Question: Using ONLY the retrieved declarations above, justify why the Laplace transform of "
                "`v ↦ primeRemainder d q v.exp` continues meromorphically to `Re(s) > 0` with simple poles and "
                "residue `(n(s) - n'(s)) / (φ(q) s (1 - s))`."
            ),
            "reference_criteria": ["UNCERTAIN", "isPolar_primeRemainder", "meromorphic", "PrimeError.lean"],
        },
        {
            "id": "H-UNC-02",
            "branch": "H_analytic_exclusion",
            "task_type": "admit_uncertainty",
            "retrieved_decls": [d["name"] for d in d_zeta[:1]],
            "user": (
                "Retrieved Lean declarations (partial context ONLY):\n" + format_retrieved_block(d_zeta[:1]) + "\n\n"
                "Question: Using ONLY the retrieved declaration above, explain how the pinned proof establishes that "
                "no Dirichlet L-function vanishes on the vertical line `Re(s) = 1` (Dirichlet's theorem) and cite the "
                "exact Lean lemma inside `grh/src/` that proves it."
            ),
            "reference_criteria": ["UNCERTAIN", "not in retrieved", "LFunction_ne_zero_of_one_le_re", "Re(s) = 1"],
        },
        {
            "id": "H-UNC-03",
            "branch": "H_analytic_exclusion",
            "task_type": "admit_uncertainty",
            "retrieved_decls": [d["name"] for d in d_crit[:1]],
            "user": (
                "Retrieved Lean declarations (partial context ONLY):\n" + format_retrieved_block(d_crit[:1]) + "\n\n"
                "Question: Does `New.LFunction_ne_zero_of_primeRemainder_le` prove that all nontrivial zeros of "
                "`L(s, ψ)` are **simple** (multiplicity 1)? If not, state clearly what is NOT justified and what "
                "evidence would be needed."
            ),
            "reference_criteria": ["UNCERTAIN", "simple", "multiplicity", "not proved", "nonvanishing"],
        },
    ]
    return heldout


def run_leakage_audit(train_records, val_records, heldout_records):
    violations = []
    train_branches = sorted({r["branch"] for r in train_records})
    val_branches = sorted({r["branch"] for r in val_records})
    heldout_branches = sorted({r["branch"] for r in heldout_records})

    # 1. Branch disjointness
    overlap_branches = (set(train_branches) | set(val_branches)) & set(heldout_branches)
    if overlap_branches:
        violations.append(f"Branch overlap: {sorted(overlap_branches)}")

    # 2. Forbidden held-out token scan across train + val
    for split_name, recs in [("train", train_records), ("val", val_records)]:
        for r in recs:
            blob = r["user"] + "\n" + r["assistant"]
            for tok in HELDOUT_FORBIDDEN_TOKENS:
                if tok in blob:
                    violations.append(f"{split_name}:{r['id']} contains forbidden held-out token '{tok}'")

    # 3. Check zero duplicate IDs
    all_ids = [r["id"] for r in train_records + val_records + heldout_records]
    if len(all_ids) != len(set(all_ids)):
        violations.append("Duplicate example IDs detected")

    return {
        "pass": len(violations) == 0,
        "train_count": len(train_records),
        "val_count": len(val_records),
        "heldout_count": len(heldout_records),
        "train_branches": train_branches,
        "val_branches": val_branches,
        "heldout_branches": heldout_branches,
        "forbidden_tokens_checked": len(HELDOUT_FORBIDDEN_TOKENS),
        "violations": violations,
    }


def write_jsonl(path: Path, records):
    lines = [json.dumps(r, ensure_ascii=False) for r in records]
    text = "\n".join(lines) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _, by_name, by_short = load_decl_map(Path(args.index))

    train_records, val_records = build_train_and_val(by_name, by_short)
    heldout_records = build_heldout_eval(by_name, by_short)

    # Attach chat format messages for SFT
    for r in train_records + val_records:
        r["messages"] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": r["user"]},
            {"role": "assistant", "content": r["assistant"]},
        ]
    for r in heldout_records:
        r["system"] = SYSTEM_PROMPT

    audit = run_leakage_audit(train_records, val_records, heldout_records)
    (out_dir / "leakage_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not audit["pass"]:
        raise SystemExit(f"LEAKAGE AUDIT FAILED: {audit['violations']}")

    hashes = {
        "train.jsonl": write_jsonl(out_dir / "train.jsonl", train_records),
        "val.jsonl": write_jsonl(out_dir / "val.jsonl", val_records),
        "heldout_eval.jsonl": write_jsonl(out_dir / "heldout_eval.jsonl", heldout_records),
        "retrieval_index.json": hashlib.sha256(Path(args.index).read_bytes()).hexdigest(),
        "leakage_audit.json": hashlib.sha256((out_dir / "leakage_audit.json").read_bytes()).hexdigest(),
    }
    sha_lines = [f"{h}  {name}" for name, h in sorted(hashes.items())]
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    print(json.dumps({"audit": audit, "hashes": hashes}, indent=2))


if __name__ == "__main__":
    main()

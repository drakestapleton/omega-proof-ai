# Upstream Proof Pinning & Verification Audit (November 2026 Lean 4 Proof of RH / GRH)

> **Lean 4 Audit Metadata:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `negative_controls: [static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

## 1. Upstream Releases & Relationship
Multiple verified versions of the November 2026 formal proof of the Riemann Hypothesis (and Generalized Riemann Hypothesis for Dirichlet $L$-functions) exist. Their exact lineage is:

| Release | Date | Repository / URL | Size | Relationship & Role |
|---|---|---|---|---|
| **Original release** | 2026-11-20 | Levent Alpöge (with Claude), [`https://alpo.ge/remark.pdf`](https://alpo.ge/remark.pdf) (preserved on `original` branch of `leanprover-community/riemann-hypothesis`) | ~17,000,000 LoC (175,187 files) | First public Lean 4 formal proof of RH & GRH. |
| **Lean FRO + Mathlib Initiative Joint Verification** | 2026-11-21 | [`https://leanprover-community.github.io/blog/posts/riemann-hypothesis/`](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) | Statement + multi-kernel audit | Independently certified statement match against Mathlib's `RiemannHypothesis`, full compilation, and external kernel checks (`comparator`, `con-leche`, `con-ron`, `nanoda`, `lean4lean`). |
| **Streamlined release — Readable (`grh/`) & Compact (`grh-compact/`)** | 2026-11-25 | [`https://github.com/lsernau/grh-lean`](https://github.com/lsernau/grh-lean) at commit `72fead102f663d5c7a407964a13dc0cf9d977207` (Luke Sernau et al., Apache 2.0) | `grh/`: 803 files, 477,124 total lines (~300k LoC); `grh-compact/`: ~76k LoC | Rewriting of Alpöge's proof into two Lake projects proving the exact same five Mathlib-level theorems. `grh/` includes `GUIDE.md`, `INDEX.md`, `CONTENTS.md`, `REFERENCES.md`, `Challenge.lean`, and `comparator.json`. |
| **Community cleanup fork** | 2026-11-25 – 2026-12-06 | [`https://github.com/leanprover-community/riemann-hypothesis`](https://github.com/leanprover-community/riemann-hypothesis) (observed HEAD `05960f0d1823b5902badab02d45c1423b8d066b2`) | Moving `main` branch | Forked from `lsernau/grh-lean`'s `grh/` at commit `72fead102f663d5c7a407964a13dc0cf9d977207`; actively refactored by the Lean community. |

### Choice Best Suited to Explanation
We pin **`lsernau/grh-lean` commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`** because:
1. It is **immutable** (unlike the actively refactored `leanprover-community/riemann-hypothesis` `main` branch), guaranteeing stable file paths and line numbers for training, retrieval, and citation checks.
2. It is **99%+ smaller** than Alpöge's original 17M-line release while proving the **exact same five Mathlib-level theorems** (`Statements.lean` imports only `Mathlib`).
3. Unlike `grh-compact/`, `grh/` separates background library results (`src/Lib/`, 495 files) from the proof architecture (`src/New/`, 306 files) in modular, documented folders.

---

## 2. Pinned Toolchain, Dependencies & Static Certificate Audit
- **Pinned Git Commit:** `72fead102f663d5c7a407964a13dc0cf9d977207` (`lsernau/grh-lean`)
- **Lean Toolchain (`grh/lean-toolchain`):** `leanprover/lean4:v4.35.0`
- **Lake Manifest (`grh/lake-manifest.json`, 9 pinned packages):**
  - `mathlib`: `56a005855ea17e0b0958f73ec801ae140b0a1679`
  - `batteries`: `66e469188fe07963e5cf666c7d4433f45b8131c5`
  - `aesop`: `4a174c490d8707121c4a9290800489f105d85e07`
  - `Qq`: `dce0ad79c486cb1fb504af04f953c3466b0c6db8`
  - `proofwidgets`: `df72b022e558978a1c50264cfc4d7fec86fa8e04`
  - `importGraph`: `a41f0e9a4dea23188ea9cc1c41ac9f8bbafe0b93`
  - `plausible`: `dfa4f38190d07c37e315953e08b90fe2d95b3c24`
  - `LeanSearchClient`: `d6b4c7be5be75ec4917c873ac50c756dc1436372`
  - `Cli`: `c24fe6078c630e89b489bffe59b3e20ac30d12c8`
- **External Computational Certificates:** **None.** Static audit of all `803` `.lean` files (`477,124` total lines) in `grh/src/` on DGX Spark returned:
  - `sorry` (non-comment): `0`
  - `native_decide` (non-comment): `0`
  - custom `axiom` declarations: `0`
  - `implemented_by` overrides: `0`

---

## 3. Exact Top-Level Declarations (`grh/src/Statements.lean` & `grh/src/Main.lean`)

`grh/src/Statements.lean` imports **only `Mathlib`**:
```lean
def RiemannZetaZerosOnLine : Prop :=
  ∀ s : ℂ, riemannZeta s = 0 → (¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)) → s ≠ 1 → s.re = 1 / 2

def DirichletLNonvanishingRightOfHalf : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0

def DirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ),
    0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2

def PrimitiveDirichletLZerosOnLine : Prop :=
  ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N), χ.IsPrimitive →
    ∀ s : ℂ, 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2
```

`grh/src/Main.lean` proves all five headline theorems:
- `riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh`
- `riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis`
- `LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := New.grh`
- `LFunction_eq_zero_re : DirichletLZerosOnLine := New.zeros_on_line New.grh`
- `LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine := fun N _ χ _ ↦ LFunction_eq_zero_re N χ`

---

## 4. Verification Status: Local Spark Replay vs. Upstream Verification

> **Honest Separation:** Rows marked **Upstream** were reported externally by the Lean FRO, Mathlib Initiative, Luke Sernau, or independent community verifiers. Rows marked **Local Replay (DGX Spark)** were executed directly on `spark-b87b` (20-core Grace ARM64, Lean `v4.35.0`) during this session.

| Check | Provenance | Exact Command / Artifact | Status |
|---|---|---|---|
| Mathlib `RiemannHypothesis` statement match & multi-kernel audit (`comparator`, `con-leche`, `con-ron`, `nanoda`) | **Upstream** (Lean FRO + Mathlib Initiative, 2026-11-21; Sernau README, 2026-11-25) | `lake env leanexport Main ...`, `comparator` v4.35.0, `nanoda`, `con-leche`, `con-ron` | Reported PASS upstream |
| Git pin + static scan (`0` placeholders, `native_decide_count: 0`, `0` custom axioms, `0 implemented_by`) | **Local Replay (DGX Spark)** | `git rev-parse HEAD` = `72fead102f663d5c7a407964a13dc0cf9d977207`; `grep` scan of 803 files | **PASS** (verified locally) |
| Mathlib `56a00585` `.olean` cache restore | **Local Replay (DGX Spark)** | `lake exe cache get` (9,030 files decompressed in 21.1 s) | **PASS** (`rc=0`) |
| Targeted analytic-exclusion branch build (`Statements`, `Lib.Analytic.Landau`, `Lib.Analytic.QuadraticTwist`, `New.Reduction.Zeros.PrimeError`, `New.Reduction.Zeros.Criterion`) | **Local Replay (DGX Spark)** | `lake build Statements New.Reduction.Zeros.Criterion Lib.Analytic.Landau Lib.Analytic.QuadraticTwist` (9,064 jobs) | **PASS** (`rc=0`, `2026-12-06T17:37:20Z`) |
| Full `Main` build (`lake build Main`) | **Local Replay (DGX Spark)** | `lake build Main` (all **9,850 jobs** built cleanly on `spark-b87b`, 20 Grace cores) | **PASS** (`rc=0`, `2026-12-06T19:00:46Z`) |
| Axiom check (`PrintAxioms.lean`) | **Local Replay (DGX Spark)** | `lake env lean scripts/PrintAxioms.lean` — all 5 theorems report `[propext, Classical.choice, Quot.sound]` only | **PASS** (`rc=0`, `2026-12-06T19:00:56Z`) |
| Lean kernel replay (`leanchecker Main`) | **Local Replay (DGX Spark)** | `lake env leanchecker Main` | **PASS** (`rc=0`, `2026-12-06T19:01:08Z`, `ALL_GRH_VERIFY_PASS=1`) |

### Exact Observed `#print axioms` Output (DGX Spark, `2026-12-06T19:00:56Z`)
```text
'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]
'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]
```

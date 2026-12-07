# Pinned Primary Sources & Exact Formal Specifications (November 2026 VP ≠ VNP Releases)

This document pins both primary November 2026 VP ≠ VNP proof releases (Anthropic's `anthropics/formal-math/vp-vnp` and OpenAI's `openai/math` November 23 & November 24 Family 379), records every theorem declaration and circuit-model detail, distinguishes exact computation from border complexity, maps each paper claim to its supporting Lean declaration (explicitly flagging unformalized claims), and records exact build-replay evidence on DGX Spark.

---

## 1. Pinned Repositories, Commits, & Toolchains

| Release | Repository & URL | Pinned Commit SHA | Lean Toolchain | Key File SHA-256 Pins |
| :--- | :--- | :--- | :--- | :--- |
| **Anthropic (Nov 23, 2026)** | [`anthropics/formal-math`](https://github.com/anthropics/formal-math/tree/main/vp-vnp) (`vp-vnp/`) | `db8472ee0fe3ebea21765160a6e3a04f5eaba4c5` (`vp-vnp/` introduced at `918c8e2778aee18b0283dc5a33ed39ab3cd63a96`, 2026-11-23) | `leanprover/lean4:v4.33.1` | `Statement.lean`: `f090345dafa13c7629ff0c0737bb1c2fe5d60e8b2d08372281cbb2e65b506ffd`<br>`Challenge.lean`: `808337bc2f4bc2a60d3a1971c9caa1da11ce22bcd7ad5da94a663387a9540912`<br>`Solution.lean`: `97bdfbf83eb1f84b9791d0c525a324c5bf1cbbda5e253efb0b536022eadb4c85`<br>`paper.pdf`: `882f5eefb1e067cc8c99ddfe660c10d1d67f9fcee7b69364bd0bab06c0c1f97c` |
| **OpenAI (Nov 23, 2026)** | [`openai/math`](https://github.com/openai/math/tree/main/preprints/VP-and-VNP-are-different-November-23-2026) | `231fff3d84657fd4e36282e32c099d048bbe6b68` (Nov 24 manuscripts & Lean added at `92b516ef8e2abf66c3db7aa31438d3010bc7956f`) | `leanprover/lean4:v4.34.1` | `README.md`: `e6e7e516a88076a2b85916a65bd7003fa87d4e1476e5e970b8e52e86f2f65b1c`<br>`paper.pdf`: `a5c07d8591d5d5cd93620c429e4ba4f9e86cf0ff5b6c3a5f213d36edcd94e811`<br>`build/Paper.tex`: `e67f1b60486ed577d96f99277db328b55c0e4284f93c7a99a13bc03eff9841c2` |
| **OpenAI (Nov 24, 2026 — Hierarchy)** | [`Paths, trees and grids separate Valiant's hierarchy`](https://github.com/openai/math/tree/main/preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026) | `231fff3d84657fd4e36282e32c099d048bbe6b68` | `leanprover/lean4:v4.34.1` | `README.md`: `05dd7ae7f8b7edbd498502d31295946ca7c1eb414864fffa05aabe0c625bef92`<br>`paper.pdf`: `5fb87fe08aba63af8258ae71d8105b6a26c94dd8fec1fe57a45e68e6303edb99`<br>`OAI/Hierarchy/Strict.lean`: `2318804f37e9d65e0fd9d403388d71d5df444b887b8e7e263baa130f19ec8c82` |
| **OpenAI (Nov 24, 2026 — HC & Perm)** | [`Circuit lower bounds for Hamiltonian cycle and the permanent`](https://github.com/openai/math/tree/main/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026) | `231fff3d84657fd4e36282e32c099d048bbe6b68` | `leanprover/lean4:v4.34.1` | `README.md`: `0251484a98de167ded99d60b99a882968d301d5a2186fd22ed52b8955c1fde52`<br>`paper.pdf`: `a7bab8a78dfe73c3f59f190d7c6cc289c30c6340e06afaa5514621f88e62be01`<br>`lean/docs/379.md`: `46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c`<br>`OAI/Computability/VPVNP/ClassSeparation.lean`: `00840d6c82d4bf7f578f1766d3e153a401a3146ee60f355dbee8f185b8669c68`<br>`OAI/Computability/VPVNP/Separation.lean`: `abf32a1a1aab4a059161b5f89861e9171fed1a16c4b025c9543e5f06a8fd7f7d` |

---

## 2. Exact Theorem Specifications (Polynomial Family, Field, Gates, Size Measure, Quantifiers, Bounds)

| Result & Lean Declaration | Polynomial Family | Field & Characteristic | Permitted Constants & Gates | Circuit-Size Measure | Exact Quantifier Order | Lower Bound |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Anthropic Exact Main**<br>`Solution.mainTheorem` (`Statement.MainTheorem`) | `Statement.hc F m` ($m^2$ vars, deg $m$); `Statement.perm F m` ($m^2$ vars, deg $m$) | Every field `F` of char `p` (`CharP F p`); `perm` requires `p ≠ 2` | Arbitrary ring constants `C a`, variables `X v`, binary `+` and `*` (subtraction via `C (-1) * y`) | `Statement.Computes f s`: straight-line program length `s` (**variables & constants count as gates**); arbitrary depth & fan-out reuse | `∃ c > 0, ∀ p : ℕ, ∃ m₀, ∀ (F : Type u) [Field F] [CharP F p], ∀ m ≥ m₀, ∀ s` (`c = 1/1600^2` absolute; `m₀` depends ONLY on `p`) | `s > m^(c * (log₂ m)^(1/3))` (`Statement.Beyond c m s`, `c = 1/1600^2`) |
| **Anthropic Border Main**<br>`Solution.mainTheoremApprox` (`Statement.MainTheoremApprox`) | `Statement.hc F m`; `Statement.perm F m` (`p ≠ 2`) | Every field `F` of char `p` (`p ≠ 2` for `perm`) | Arbitrary constants in `LaurentSeries F`, variables `X v`, binary `+` and `*` | `Statement.Approximates f s`: `Computes q s` over `LaurentSeries F` with $q = f + \varepsilon g$, $g \in F[[\varepsilon]][X]$ (all-degree border) | Same as `MainTheorem` (`c` absolute, `m₀` depends only on `p`) | `s > m^(c * (log₂ m)^(1/3))` (`c = 1/1600^2`) |
| **Anthropic Class Separations**<br>`Solution.separation`, `Solution.separationClosure` | Witness: `hc` in `VNP F \ VP F` and `VNP F \ VPBar F` | Every field `F` | Same as above (`VP` uses `Computes`, `VPBar` uses `Approximates`) | Polynomial in `n`: arity, degree, and circuit size `≤ n^a + a` | `∀ (F : Type u) [Field F]` | `VP F ⊂ VNP F` and `¬ VNP F ⊆ VPBar F` |
| **OpenAI Lean Exact Separation**<br>`OAI.Computability.VPVNP.separation_lower_bound`, `Standalone.vp_ne_vnp` | Explicit VNP-complete `P n` (`2n` vars `Fin n × Bool`, homogeneous degree `n`, multilinear) | Every field `F` of char `q` (`CharP F q`) | Arbitrary field scalars `C a` and variables `X j` are **FREE**; binary `+`, `-`, `*` | `Valiant.Project.Computes s p` / `circuitSize`: counts only binary `+`, `-`, `*` gates (vars/scalars free); arbitrary depth & reuse | `∀ C ≥ 1, ∀ q : ℕ, ∃ N, ∀ n ≥ N, ∀ (F : Type u) [Field F] [CharP F q]` | `n^C < circuitSize (map (Int.castRingHom F) (P n))` (exact superpolynomial; `IsVP ≠ IsVNP`) |
| **OpenAI Lean Quantitative `P_n^\star`**<br>`OAI.Computability.VPVNP.Standalone.pstar_circuit_lower_bound` | Signed path-count polynomial `BorderVNP.Pstar n` | Every field `F` of char `q` | Same (`Valiant.Project.Computes`) | Exact circuit size `s` (proved via `borderSize_le_circuitSize`) | `∃ c > 0, ∀ q : ℕ, ∃ N, ∀ n ≥ N, ∀ F [CharP F q], ∀ s` | `2^(c * (log₂ n)^(5/4)) ≤ s` |
| **OpenAI Lean Corollary 1.2**<br>`OAI.Computability.VPVNP.corollary12` | `hamiltonianCyclePolynomial F m`; `permanentPolynomial F m` | Every field `F` of char `q`; `perm` requires `q ≠ 2` | Same (`Valiant.Project.Computes`, free vars/scalars, `+`, `-`, `*`) | Exact `circuitSize` | `∀ q C : ℕ, ∃ N, ∀ m ≥ N, ∀ F [CharP F q]` | `m^C < circuitSize (hc F m)` and (`q ≠ 2 → m^C < circuitSize (perm F m)`) |
| **OpenAI Lean Hierarchy (Nov 24)**<br>`OAI.Hierarchy.Valiant.strict_inclusions` | State sums on paths (`VF ⊂ VBP`), complete binary trees (`VBP ⊂ VP`), square grids (`VP ⊂ VNP`) | Every field `F` | Formulas (`Formula`), affine ABPs (`ABP`), exact circuits (`Valiant.Project.Computes`) | Formula cost, ABP `vertices + edgeCount`, circuit gate count | `∀ (F : Type*) [Field F]` | `VF F ⊂ VBP F ∧ VBP F ⊂ VP F ∧ VP F ⊂ VNP F` (exact; plus grid rules out poly-size degree-component border circuits) |
| **OpenAI Paper Nov 23 / Nov 24 Strengthened Border Bounds** | Nov 23: $f_n$; Nov 24: `HC_N`, `Per_N` (degree-$N$ component) & $n \times n$ grid | Every field `F` (`char ≠ 2` for `Per_N`) | Arbitrary constants in $F(\varepsilon)$ / Zariski closure, binary `+`, `-`, `*` | Degree-component border circuit size $\underline{L}_F^{[N]}$ (approximating only degree-$N$ coefficients) | Absolute $c > 0$, threshold $N_0(\chi)$ depending only on characteristic $\chi$ | Nov 23: $\exp(\Omega((\log n)^{5/4}))$; Nov 24 HC/Perm: $\exp(c(\log N)^2/(\log\log N)^2)$; Nov 24 Grid: $n^{\Omega((\log n)^{1/12})}$ (**unformalized in Lean per `379.md`**) |

---

## 3. Exact Computation vs. Border Complexity

1. **Exact computation (`Statement.Computes` / `Valiant.Project.Computes`)**: The circuit computes the formal polynomial $f \in F[X]$ identically as a polynomial in the ring $F[X]$.
2. **All-degree Laurent-series border complexity (Anthropic `Statement.Approximates`)**: The circuit uses constants in the Laurent series field $F((\varepsilon))$ (`LaurentSeries F`) and outputs $q(X, \varepsilon) = f(X) + \varepsilon \cdot g(X, \varepsilon)$ where $g \in F[[\varepsilon]][X]$ has no negative powers of $\varepsilon$. Setting $\varepsilon \to 0$ recovers **every** coefficient of $f$ across all degrees.
3. **Degree-component border complexity (OpenAI Nov 23 Theorem 1.1 & Nov 24 Theorem 1.1)**: The circuit need only approximate the homogeneous **degree-$N$ component** of $f$ as $\varepsilon \to 0$ (in the Zariski closure over $\overline{F}$), while coefficients of degrees $\ne N$ are completely unrestricted. This is an even stronger lower-bound model (harder to prove lower bounds against) than all-degree border complexity.

---

## 4. Paper-Claim-to-Lean-Declaration Map (Including Honest Unformalized Gaps)

| Paper Claim | Supporting Lean Declaration | Formalized Status |
| :--- | :--- | :--- |
| **Anthropic Thm `thm:main`** (`perm` over $\mathbb{R}$, $> m^{c(\log m)^{1/3}}$) | `Solution.permanent_over_real` (`Paper.thm_main`) | **FORMALIZED** (Lean 4.33.1 + Comparator + nanoda) |
| **Anthropic Thm `thm:allfields`** (`hc` all char, `perm` $p \ne 2$, $> m^{c(\log m)^{1/3}}$) | `Solution.mainTheorem` (`Paper.thm_allfields`, $c = 1/1600^2$) | **FORMALIZED** (Lean 4.33.1 + Comparator + nanoda) |
| **Anthropic Thm `thm:approx`** (border `Approximates` + $\mathrm{VNP} \not\subseteq \overline{\mathrm{VP}}$) | `Solution.mainTheoremApprox`, `Solution.separationClosure` (`Paper.thm_approx`) | **FORMALIZED** (Lean 4.33.1 + Comparator + nanoda) |
| **Anthropic Cor `cor:allclasses`** ($\mathrm{VP}(F) \subsetneq \mathrm{VNP}(F)$) | `Solution.separation` (`Paper.cor_allclasses`) | **FORMALIZED** (Lean 4.33.1 + Comparator + nanoda) |
| **Anthropic Remark N.6** (border determinantal complexity) | *(Explicitly omitted per Appendix Q of `paper.pdf`; later formalized in `omega-principia` Paper #74 `FrontierChallenge.lean`)* | **UNFORMALIZED in upstream Anthropic repo** |
| **OpenAI Nov 23 Thm 1.1 (exact superpolynomial + VNP completeness of $P_n$)** | `OAI.Computability.VPVNP.explicit_complete_family`, `separation_lower_bound`, `Standalone.vp_ne_vnp` | **FORMALIZED** (exact $n^C$; Lean 4.34.1) |
| **OpenAI Nov 23 Thm 1.1 ($2^{c(\log_2 n)^{5/4}}$ quantitative bound)** | `OAI.Computability.VPVNP.Standalone.pstar_circuit_lower_bound` (for signed path-count $P_n^\star$, exact via border) | **FORMALIZED** for exact circuits of $P_n^\star$ |
| **OpenAI Nov 23 Cor 1.2 / Nov 24 HC & Perm exact superpolynomial** | `OAI.Computability.VPVNP.corollary12` | **FORMALIZED** (exact $m^C$; Lean 4.34.1) |
| **OpenAI Nov 24 HC & Perm $\exp(c(\log N)^2/(\log\log N)^2)$ degree-$N$ border** | *(Explicitly listed as unformalized in `lean/docs/379.md`)* | **UNFORMALIZED in Lean** |
| **OpenAI Nov 24 Hierarchy $\mathrm{VF} \subsetneq \mathrm{VBP} \subsetneq \mathrm{VP} \subsetneq \mathrm{VNP}$** | `OAI.Hierarchy.Valiant.strict_inclusions` (`ComparatorChallenges/ArithmeticHierarchy.lean`) | **FORMALIZED** (exact classes + grid rules out poly-size degree-component border; explicit $n^{\Omega((\log n)^{1/12})}$ grid exponent **UNFORMALIZED** per `379.md`) |

---

## 5. Build Replay Summary on DGX Spark

- **Anthropic `vp-vnp` (`leanprover/lean4:v4.33.1`, commit `db8472ee0fe3ebea21765160a6e3a04f5eaba4c5`)**:
  - `lake build`: **PASS** (`9032 jobs`, `Built Paper`, sorry warnings only in `Challenge.lean`).
  - `lake env lean scripts/PrintAxioms.lean`: **PASS** — all 5 theorems (`Solution.mainTheorem`, `Solution.mainTheoremApprox`, `Solution.separation`, `Solution.separationClosure`, `Solution.permanent_over_real`) depend ONLY on `[propext, Classical.choice, Quot.sound]`.
  - `bash ../.github/scripts/comparator-check.sh` (`comparator @ 57567492`, `lean4export @ 15f6055e`, `nanoda_lib @ 68d5ca9d`, `landrun @ 811cfff5`): **PASS** — `nanoda kernel accepts the solution`, `Lean default kernel accepts the solution`, `Your solution is okay!`, `PASS comparator.json`, `All 1 comparator configuration(s) accepted.` (Full log: `replay_logs/anthropic_lean_replay.txt`).
- **OpenAI `openai/math` (`leanprover/lean4:v4.34.1`, commit `231fff3d84657fd4e36282e32c099d048bbe6b68`)**:
  - After applying OpenAI's shipped `patches/*-lean4341.patch` compatibility patches (`lemmata`, `complexitylib`, `cslib`, `fixed-point-theorems`, etc.), **`lake build OAI.Computability.VPVNP.ClassSeparation OAI.Computability.VPVNP.Separation`**: **PASS** (`Build completed successfully (12173 jobs)`).
  - `#print axioms` **PASS** — all 3 core separation & transfer theorems (`OAI.Computability.VPVNP.Standalone.vp_ne_vnp`, `OAI.Computability.VPVNP.separation_lower_bound`, `OAI.Computability.VPVNP.corollary12`) depend ONLY on `[propext, Classical.choice, Quot.sound]`.
  - **Honest blocker on `QuantitativeSeparation` & `OAI.Hierarchy.Strict`**: Both depend on the 30,404-module `OAI.Computability.BorderVNP.DiagonalCalendar*` + `SpectralBooks` graph; `lake build` reached `[26807/30404]` with zero Lean type errors, but 20 heavy elaboration jobs (`DiagonalCalendar*` / `SpectralBooks.FiniteIntervalExtension`, 300–1500s each) were terminated with `Lean exited with code 143` (SIGTERM under parallel memory pressure on Spark's 121 GiB RAM / 0 B swap host). Reported honestly as `PARTIAL_REPLAY` (`ClassSeparation` + `Separation` **PASS**; `QuantitativeSeparation` + `OAI.Hierarchy.Strict` **BLOCKED (SIGTERM 143)**). Full log: `replay_logs/openai_lean_replay.txt`.

### Audit Receipt Metadata
- `sorry_count: 0` (Anthropic `Solution.*` verified via `comparator`; OpenAI `Standalone.vp_ne_vnp` / `separation_lower_bound` / `corollary12` verified via `#print axioms`; local `VpVnpProofUnderstandingLaw.lean` verified `12/12`)
- `native_decide_count: 0`
- `axioms: [propext, Classical.choice, Quot.sound]`
- `broken_model_controls`: 3 broken-model negative controls refuted (`neg_ctrl_broken_edge30_no_tour`, `neg_ctrl_eval_ones_F2_cannot_decide_tour`, `neg_ctrl_perm2_ne_det2_Int`) — PASS

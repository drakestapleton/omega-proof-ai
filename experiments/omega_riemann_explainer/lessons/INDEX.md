# Complete 5-Lesson Reading Guide to the November 2026 Lean 4 Proof of the Riemann Hypothesis

*Self-contained mathematical monograph tracing every decisive step of [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean) at pinned commit `72fead102f663d5c7a407964a13dc0cf9d977207` (readable edition `grh/`, Lean `v4.35.0`, Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. How the 5 lessons combine to kill an off-line zero

Suppose $\zeta(\rho) = 0$ with $\operatorname{Re}(\rho) \neq 1/2$. The five lessons trace the complete backward dependency chain from `riemannHypothesis` (`grh/src/Main.lean:5`) down to the automorphic, $p$-adic, harmonic-analytic, and Galois-theoretic engines that make $\rho$ impossible:

| Lesson | Core Question Answered | Key Pinned Lean 4 Theorems (commit `72fead102f663d5c7a407964a13dc0cf9d977207`) |
|---|---|---|
| **[Lesson 1: Where an Off-Line Zero Becomes Impossible](../lesson_01_off_line_zero.md)** | Why functional-equation symmetry alone fails, and how quadratic-twist avoidance + Landau's nonnegativity trap turn a one-sided bound $R_{q_0}(x) \le x^{\beta - 1}$ into $L(\rho, \psi) \neq 0$. | `New.zeta_zeros_on_line` (`New/Main.lean:47`), `New.grh` (`OneSidedBound.lean:239`), `New.LFunction_ne_zero_of_primeRemainder_le` (`Criterion.lean:37`), `New.IsPolar.landau` (`Landau.lean:217`) |
| **[Lesson 2: Two-Cutoff PNT Isolation](lesson_02_two_cutoff_pnt.md)** | How the *classical* PNT at a super-exponential second cutoff $x_1 = \exp(x^{\varepsilon/12})$ erases the tail, and why $m \asymp \sqrt{x}$ pins the exponent sharply at $-1/2 + \varepsilon$. | `New.Data.primeRemainder_le` (`OneSidedBound.lean:33`), `New.eventually_exists_data_scales` (`OneSidedBound.lean:74`), `New.eventually_abs_primeRemainder_exp_le` (`OneSidedBound.lean:95`), `New.eventually_primeRemainder_natCast_le` (`OneSidedBound.lean:125`), `New.eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:200`) |
| **[Lesson 3: Theorem A — Short Integral Forms & Theta-Jet Divisibility](lesson_03_theorem_a_jets.md)** | How $p$-adic divisibility of Schur differential operators on theta series compresses the archimedean norm of $m$-fold lifts by $\exp(-m \cdot \mathrm{totalRemainder})$ while keeping logarithmic index small. | `New.Data.span_short_integralRamified_eq_top` (`ShortAndEnough.lean:254`), `New.Data.indexLe_normalizedPoincare` (`ShortAndEnough.lean:373`), `norm_jet_minorProd_le_of_hasNormalForm` (`Count.lean:707`), `span_isShort_ramifiedSourceForms_eq_top` (`ShortColumns.lean:1002`) |
| **[Lesson 4: Theorem B — Enough Forms via Second Moment & Bessel Unfolding](lesson_04_theorem_b_spanning.md)** | How a Welch-style second-moment bound on unfolded Bessel periods + greedy covering spans $(1 - 4/b^2)\,d_T$ of the target space with only $O(\frac{d_T}{D_X} \log b)$ translates. | `New.Data.enough_forms` (`ShortAndEnough.lean:448`), `isNearIsometry_e₀_comp_scaledPoincare` (`SpanningTheorem.lean:257`), `isSpread_goodPoincare` (`SpanningTheorem.lean:339`), `isSpread_of_second_moment` (`FewTranslates.lean:320`), `IsSpread.exists_few_le_finrank_iSup_range` (`FewTranslates.lean:479`) |
| **[Lesson 5: Theorem C — Integral Forms Are Long via Prime-by-Prime Twists & Adelic Product Formula](lesson_05_theorem_c_twisted_lattice.md)** | How choosing a fresh Selmer-tame $m$-fold twist $\xi_\iota$ at every prime $\ell$ lets the global product formula force $c + 2\delta \ge d_T(\mathrm{mainAmount} - 3 f a \log^4 b)$, cancelling `mainAmount` in `star_inequality`. | `New.Data.integral_forms_long` (`LongForms.lean:214`), `New.TwistedLattice.covolume_add_index_nonneg` (`TwistedLattice.lean:477`), `New.exists_isRegularFamily` (`FitTwistsExist.lean:517`), `New.star_inequality` (`MainInequality.lean:87`) |

---

## 2. Answering Lesson 1's hardest question: Why $m \asymp \sqrt{x}$ gives $-1/2 + \varepsilon$

Lesson 1 asked: *Why does the automorphic height comparison in `New.star_inequality` achieve the exact square-root lift count $m \asymp \sqrt{x}$—pinning the prime-remainder exponent sharply at $-1/2 + \varepsilon$ rather than stalling at $-1/4$ or $-1/2 + c$?*

Putting Lessons 2–5 together gives the exact mechanistic answer verified in the pinned Lean source:
1. **Cancellation of the leading term (`MainInequality.lean:87–156`):** Theorems A, B, and C cancel `targetDim * D.mainAmount` identically, leaving `D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5`.
2. **Two-cutoff isolation (`OneSidedBound.lean:33–155`):** Dividing by $m \cdot a \cdot \#\Phi_b$ produces
   $$R_{q_0}(x) \le \frac{\varphi(q_0)\,(\log b)^6}{m} + |R_{q_0}(x_1)| + (\log b)\,|R_1(x_1)|.$$
   Because $x_1 = \exp(x^{\varepsilon/12})$ is super-exponentially larger than $x$, the classical PNT (`eventually_abs_primeRemainder_exp_le`) crushes both $x_1$-terms below $x^{-2}$, while $\log b \le 2 x^\varepsilon$ keeps $(\log b)^6 = O(x^{6\varepsilon})$.
3. **Why $m \in [\sqrt{x}, 2\sqrt{x}]$ (`AdmissibleData.lean:114`, `Sizes.lean:69`, `Existence.lean:559, 903`, `ShortColumns.lean:96`):** The exponent on $R_{q_0}(x)$ is therefore directly $-\log_x(m) + O(\varepsilon)$. Choosing $m$ as the least power of $2$ with $m \ge \sqrt{x}$ delivers $-1/2 + \varepsilon$, while keeping $m \le 2\sqrt{x}$ balances the tower degree $2^s = m^{22}$, the local divisibility loss at primes $p \equiv \pm 1 \pmod m$ (`ShortColumns.lean:91, 96`), and the $1/(m^2 f)$ collision budget (`LocalDivisibility.lean:296`).

> **`[Interpretation]`:** Pushing $m$ past $\sqrt{x}$ with the same error budget is impossible for a fundamental reason: $\zeta(s)$ *actually has* zeros on the critical line $\operatorname{Re}(s) = 1/2$, which force $R_{q_0}(x)$ to oscillate at scale $\Omega(x^{-1/2})$. The $m \asymp \sqrt{x}$ scale in `Data/Sizes.lean` sits right on the razor's edge of the true prime-counting oscillation.

---

## 3. Verification & Companion Reference

- Full backward proof map: [`PROOF_MAP.md`](../PROOF_MAP.md)
- Pinned upstream repository: [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207/grh)
- All citations verified against Spark's pinned checkout `~/work/grh-lean-pinned/grh/src/` at commit `72fead102f663d5c7a407964a13dc0cf9d977207`.

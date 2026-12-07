# Where the proof rules out an off-line zero

*First lesson for a mathematician reading the November 2026 Lean 4 proof of the Riemann Hypothesis (`lsernau/grh-lean`, commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. Begin with a hypothetical off-line zero

Suppose $\rho \in \mathbb{C}$ is a nontrivial zero of the Riemann zeta function $\zeta(s)$—that is, $\zeta(\rho) = 0$, $\rho \neq 1$, and $\rho \notin \{-2, -4, -6, \dots\}$—and suppose for contradiction that its real part is **not** $1/2$:
$$\operatorname{Re}(\rho) \neq \frac{1}{2}.$$

Where in the actual verified Lean proof does this zero become impossible, and why?

---

## 2. Step 1: Symmetry only moves the zero to the right half-plane (`New.zeta_zeros_on_line`)

In [`grh/src/New/Main.lean:47–65`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Main.lean), the proof first clears formal bookkeeping: $\rho \neq 0$ (since $\zeta(0) = -1/2 \neq 0$), and because $\rho$ is not a negative even integer, the real Gamma factor $\Gamma_{\mathbb{R}}(\rho) \neq 0$. Therefore $\rho$ is a zero of the completed zeta function $\xi(s) = \mathrm{completedRiemannZeta}(s)$.

By the functional equation `completedRiemannZeta_one_sub` ($\xi(1 - s) = \xi(s)$), the reflected point $1 - \rho$ is **also** a zero of $\zeta(s)$ with $1 - \rho \neq 1$.

**Crucial warning — symmetry alone does NOT rule out $\rho$:**
A reflected off-line pair such as $\{0.7 + it,\; 0.3 - it\}$ satisfies the functional equation $\xi(1 - s) = \xi(s)$ without any contradiction.

> **`[Interpretation]`:** Symmetry is a mirror at $\operatorname{Re}(s) = 1/2$. It cannot forbid off-line zeros; it only guarantees that if a zero sits on the left ($\operatorname{Re}(\rho) < 1/2$), its mirror image sits strictly on the right ($\operatorname{Re}(1 - \rho) > 1/2$).

So replacing $\rho$ by $1 - \rho$ if necessary, we now have a zero (still called $\rho$, with $\rho \neq 1$) strictly in the right half-plane:
$$\operatorname{Re}(\rho) > \frac{1}{2}.$$

The additional ingredient that kills $\rho$ is **`New.grh : DirichletLNonvanishingRightOfHalf`** (`grh/src/New/Reduction/OneSidedBound.lean:239`), which proves that **no** Dirichlet $L$-function $L(s, \chi)$ vanishes anywhere in $\operatorname{Re}(s) > 1/2$ (except the principal pole at $s = 1$).

---

## 3. Step 2: Amplify the modulus and open a strict gap $\beta$ (`New.grh`)

View $\zeta(s)$ as the Dirichlet $L$-function of the trivial character modulo $q = 1$. Since $\operatorname{Re}(\rho) > 1/2$, pick a real number $\beta$ strictly in between:
$$\frac{1}{2} < \beta < \operatorname{Re}(\rho).$$
(The edge case $\rho = 1$ is already excluded by Dirichlet's theorem `LFunction_ne_zero_of_one_le_re`.)

Now amplify the modulus from $q$ to $q_0 = 18480\,q$ (`χ.changeLevel`), which multiplies $L(s, \chi)$ by finitely many nonzero Euler factors $1 - \chi(p) p^{-s}$, so $\rho$ remains a zero of the induced character $\psi \pmod{q_0}$. Fix the residue class
$$d_0 = 9240\,q - 1 = \frac{q_0}{2} - 1 \equiv 7 \pmod{8}, \qquad \gcd(d_0, q_0) = 1.$$

For every prime $d \equiv d_0 \pmod{q_0}$, define the nonnegative prime-power weight
$$\lambda(n) = \begin{cases} \Lambda(n)\!\left(1 - \left(\frac{n}{d}\right)\right) & \text{if } n \equiv 1 \pmod{q_0}, \\ 0 & \text{otherwise,} \end{cases}$$
and the smoothed prime-counting remainder (`New.primeRemainder` in `New/Reduction/Zeros/PrimeError.lean:65`):
$$R_{q_0}(x) = \sum_{n \le x} \lambda(n)\!\left(\frac{1}{n} - \frac{1}{x}\right) - \frac{\log x}{\varphi(q_0)} - c_{q_0}.$$

The automorphic engine of the proof (`New.eventually_primeRemainder_le_rpow`, Step 5 below) supplies a **one-sided upper bound** for every prime $d \equiv d_0 \pmod{q_0}$:
$$R_{q_0}(x) \le x^{\beta - 1} \qquad \text{for all sufficiently large } x.$$

---

## 4. Step 3 (THE DECISIVE STEP): Where $\operatorname{Re}(\rho) > \beta$ becomes impossible

Here is the exact point in the proof where our hypothetical zero $\rho$ with $\operatorname{Re}(\rho) > \beta > 1/2$ hits a contradiction: **`New.LFunction_ne_zero_of_primeRemainder_le`** (`grh/src/New/Reduction/Zeros/Criterion.lean:37–91`), combining quadratic-twist avoidance (`exists_entireL_quadTwist_ne_zero`) with Landau's theorem (`IsPolar.landau`).

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (`grh/`, commit `72fead10`) |
|---|---|---|
| **1. Dodge twisted zeros so $\rho$ cannot hide.** The Laplace transform of $R_{q_0}(e^v)$ sees zeros of $L(s, \chi)$ with a $+$ sign and zeros of the quadratic twist $L(s, \chi \cdot (\cdot/d))$ with a $-$ sign. If a twisted $L$-function also vanished at $\rho$, the two could cancel. Using a zero-density estimate for quadratic twists (Jacobi theta series + three-lines + Pólya–Vinogradov), the proof picks a good prime $d \equiv d_0 \pmod{q_0}$ whose twists have **no** zeros in the box $\operatorname{Re}(s) \ge \beta,\; |\operatorname{Im}(s)| \le |\operatorname{Im}(\rho)|$. | $\exists\, d \in \mathbb{P},\; d \equiv d_0 \pmod{q_0}$ such that $\forall \chi \pmod{q_0}$ and $\forall s$ with $\operatorname{Re}(s) \ge \beta$, $|\operatorname{Im}(s)| \le |\operatorname{Im}(\rho)|$: $\mathrm{entireL}(\chi \cdot (\cdot/d))(s) \neq 0$. Hence $n'(s) = 0$ on the box and the Laplace residue is $r(s) = \dfrac{n(s)}{\varphi(q_0)\,s(1-s)}$, where $n(s) = \sum_\chi \operatorname{ord}_s(\mathrm{entireL}\,\chi)$. | `Criterion.lean:52–64`:<br>`obtain ⟨d, hd, h_twist⟩ := exists_entireL_quadTwist_ne_zero \|ρ.im\| hβ ...`<br>`let n (s : ℂ) : ℕ := ∑ χ, analyticOrderNatAt (entireL χ) s`<br>`r s = n s / φ q₀ / (s * (1 - s))` |
| **2. Real-axis residues have the "wrong" sign.** At every real point $x > \beta$: if $x \le 1$, then $x(1-x) \ge 0$ and $n(x) \ge 0$, so $r(x) \ge 0$; if $x \ge 1$, there are no zeros ($n(x) = 0$), so $r(x) = 0$. Therefore $\operatorname{Re}(r(x)) \ge 0$ for **all** real $x > \beta$. | $\forall x \in \mathbb{R},\; x > \beta \implies \operatorname{Re}(r(x)) \ge 0$. | `Criterion.lean:66–74`:<br>`have h_nonneg (x : ℝ) (hx : β < x) : 0 ≤ (r x).re := by`<br>`  obtain hx_le \| hx_ge := le_total x 1`<br>`  · have h_denom : 0 ≤ x * (1 - x) := ...; positivity`<br>`  · have hn : n x = 0 := ...; simp [hn]` |
| **3. Landau's nonnegativity trap kills $\rho$.** Because $R_{q_0}(e^v) \le e^{(\beta-1)v}$ eventually, subtracting $R_{q_0}(e^v) e^v$ from $K e^{\beta v}$ yields a **nonnegative** measure whose Laplace transform is $\Psi(s) = \frac{K}{s - \beta} - \Phi(s)$. By Landau's theorem, the leftmost singularity of a nonnegative Laplace integral must sit on the **real axis** at its abscissa $a$, with residue $\ge 0$. Yet at any real $a > \beta$, the residue of $\Psi$ is $-r(a)$, whose real part is $\le 0$! So $-r(a) = 0$ (removable), pushing convergence past $a$—contradiction unless $a = \beta$. Thus $\Psi$ and $\Phi$ are analytic on $\operatorname{Re}(s) > \beta$, forcing $r(\rho) = 0$, hence $n(\rho) = 0$, hence $L(\rho, \psi) \neq 0$! | Let $a = \sup(\{\beta\} \cup S^c)$. If $a > \beta$, nonnegativity gives $\lim_{z\to a}(z-a)\Psi(z) = c \ge 0$, while $\operatorname{Re}(c) = \operatorname{Re}(-r(a)) \le 0 \implies c = 0 \implies \exists b < a,\; (b,\infty) \subseteq S$, contradiction. Thus $a = \beta$, so $r(\rho) = 0 \implies n(\rho) = 0 \implies L(\rho,\psi) \neq 0$. | `Criterion.lean:78–84`:<br>`have h_landau : r ρ = 0 := h_polar.landau (by linarith) h_nonneg h_exp hρ_re`<br>`have h_count : n ρ = 0 := by simpa ... using h_landau`<br>`Landau.lean:251–259`:<br>`have res_nonpos : (-r a).re ≤ 0 := by simpa using hr a hβa`<br>`obtain ⟨b, hba, hb⟩ := exists_Ioi_subset_integrableExpSet ...` |

> **`[Interpretation]`:** An off-line zero $\rho$ with $\operatorname{Re}(\rho) > \beta$ injects an oscillating wave of size $x^{\operatorname{Re}(\rho)-1}$ into $R_{q_0}(x)$. Because $R_{q_0}(x)$ is capped *from above* by $x^{\beta-1}$, that oscillation can only be absorbed by a real-axis pole of $\Psi(s)$ at $a \ge \operatorname{Re}(\rho)$—but real zeros of $L(x,\chi)$ in $(0,1)$ push $\Psi$'s residue in the *negative* direction, making real-axis cancellation impossible.

---

## 5. Step 4: Where the one-sided bound $R_{q_0}(x) \le x^{-1/2 + \varepsilon}$ actually comes from

Landau's criterion is classical; the breakthrough of the November 2026 proof is **proving** the one-sided bound `eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:200`) with the sharp exponent $-1/2 + \varepsilon$.

It comes from two linked steps:
1. **Two-cutoff PNT isolation (`Data.primeRemainder_le` & `eventually_primeRemainder_natCast_le`, `OneSidedBound.lean:33, 125`):**
   Dividing `star_inequality` by $m \cdot a \cdot \#\Phi_b$ isolates $R_{q_0}(x)$ against a *super-exponentially larger* cutoff $x_1 = \exp(x^{\varepsilon/12})$:
   $$R_{q_0}(x) \le \frac{\varphi(q_0)\,(\log b)^6}{m} + |R_{q_0}(x_1)| + (\log b)\,|R_1(x_1)|.$$
   Because $\log x_1 \ge x^{\varepsilon/12}$, even the *classical* Prime Number Theorem ($|R(x_1)| \le (\log x_1)^{-B}$ for $B \ge 24/\varepsilon$) crushes $|R(x_1)|$ below $x^{-2}$, while the number of theta lifts $m \asymp \sqrt{x}$ produces the exact $x^{-1/2}$ decay!
2. **The automorphic height comparison (`New.star_inequality`, `MainInequality.lean:87`):**

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (`MainInequality.lean:87–141`) |
|---|---|---|
| Build a near-basis of $n \ge (1 - 4/b^2)\,\mathrm{targetDim}$ integral automorphic forms on a definite unitary group (Theorem B: `enough_forms`) whose $m$-fold theta lifts are compressed by $\exp(-m\cdot\mathrm{totalRemainder})$ via prime-counting divisibility of theta derivatives (Theorem A: `span_short_integralRamified_eq_top` + `indexLe_normalizedPoincare`). Compare their upper-bounded covolume and index against the global adelic product formula with prime twists (Theorem C: `integral_forms_long` via `TwistedLattice.covolume_add_index_nonneg`). The huge leading term $\mathrm{targetDim}\cdot\mathrm{mainAmount}$ cancels identically, leaving $m\cdot\mathrm{totalRemainder} \le f a \log^5 b$. | $\mathrm{targetDim}\cdot(\mathrm{mainAmount} - 3\,\mathrm{loss}) \le n(\mathrm{mainAmount} - m\,\mathrm{totalRemainder} + \mathrm{loss}) + 2\,\mathrm{targetDim}\,\mathrm{indexPerDim}$ and $n \le \mathrm{targetDim}$ cancel $\mathrm{targetDim}\cdot\mathrm{mainAmount}$, yielding $D.m \cdot D.\mathrm{totalRemainder} \le D.f \cdot D.a \cdot D.\log B^5$. | `theorem star_inequality (D : Data P) : D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5 := by`<br>`  have h_long := integral_forms_long h_indep h_many h_index h_cov`<br>`  have h_main : n * (D.mainAmount + loss) ≤ D.targetDim * (D.mainAmount + loss) := ...`<br>`  have h_both : n * (D.m * D.totalRemainder) ≤ D.targetDim * err := by linarith [h_long, h_main]` |

> **`[Interpretation]`:** If an off-line zero with $\operatorname{Re}(\rho) > 1/2$ existed, $R_{q_0}(x)$ would have to surge above $x^{-1/2 + \varepsilon}$ infinitely often, which would compress the archimedean covolume of $n \approx \mathrm{targetDim}$ linearly independent integral theta lifts below what the global product formula permits for nonzero algebraic integers.

---

## 6. The Hardest Question About This Step That Omega Still Cannot Answer Satisfactorily

**Question:** *Why does the automorphic height comparison in `New.star_inequality` achieve the exact square-root lift count $m \asymp \sqrt{x}$—pinning the prime-remainder exponent sharply at $-1/2 + \varepsilon$ rather than stalling at $-1/4$ or $-1/2 + c$—and can Omega reconstruct a complete kernel-verified Lean 4 proof of the analytic exclusion step (`H-REC-01`..`H-REC-05`) and refute the critical-line symmetry fallacy (`H-FALSE-01`) on the held-out branch?*

**What our measured pilot honestly showed (`results/EVAL_REPORT.md`):**
1. **Formal reconstruction gap (`0 / 5` Lean-verified on both baseline and 1.5B LoRA):** Although our 4-bit LoRA eliminated blocked-target cheating (`H-REC-05`) and improved hypothesis-necessity classification on `IsPolar.landau` (`H-HYP-01`), the 1.5B checkpoint still failed to emit complete, type-correct Lean 4 tactic proofs on the unseen `H_analytic_exclusion` branch (rejected by the Lean 4.35.0 kernel on tactic type errors; full diagnostics in `results/eval_summary.json`).
2. **Conceptual bridge gap:** Neither the untouched 1.5B base nor the 68-example LoRA pilot could yet pass the mandatory symmetry-alone control (`H-FALSE-01`) or trace *mechanistically* how the $m \asymp \sqrt{x}$ constraint inside `eventually_exists_data_scales` (`OneSidedBound.lean:74`) emerges from balancing the $p$-adic jet divisibility in `New/Derivatives` against the Bessel second moment in `New/Spanning` and the twisted-lattice Galois congruences in `New/Congruences`. Bridging that deep automorphic-to-analytic "why" at human textbook rigor—backed by a larger multi-branch training corpus and a 7B–35B math/Lean backbone—is the clear next milestone for Omega Riemann.

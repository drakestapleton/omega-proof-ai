# Pinned Proof Map: Backward Trace from `riemannHypothesis` to Where an Off-Line Zero Becomes Impossible

- **Pinned Upstream Source:** [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean), commit `72fead102f663d5c7a407964a13dc0cf9d977207` (2026-11-25), readable edition `grh/` (`803` `.lean` files, `477,124` total lines; Lean `v4.35.0`; Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`).
- **Scope:** Traces the actual backward dependency chain from the top-level theorem `riemannHypothesis` (`grh/src/Main.lean:5`) through the decisive analytic exclusion step (`New.LFunction_ne_zero_of_primeRemainder_le` + `New.IsPolar.landau`) and back into the automorphic/diophantine inequality (`New.star_inequality`) that supplies the required one-sided prime-counting upper bound.
- **Computational Certificates:** None. A static scan of `grh/src/` confirms `0` occurrences of `sorry`, `0` occurrences of `native_decide`, `0` custom `axiom` declarations, and `0` `implemented_by` overrides. All bounds are proved symbolically inside Lean 4 + Mathlib.
- **Labeling Convention:** All supplied mathematical intuitions or analogies are explicitly prefixed with **`[Interpretation]`**. Formal Lean bookkeeping is explicitly separated from mathematical content at every step.

---

## Executive Dependency Graph (Top-Down Reading Order / Backward Trace)

```
riemannHypothesis (Main.lean:5)
  └─ New.zeta_zeros_on_line (New/Main.lean:47)         [Functional eq s ↦ 1-s: symmetry alone allows {ρ, 1-ρ}]
       └─ New.grh (New/Reduction/OneSidedBound.lean:239)   [Induce χ to q₀ = 18480·q, pick 1/2 < β < Re(ρ)]
            ├─ New.LFunction_ne_zero_of_primeRemainder_le (New/Reduction/Zeros/Criterion.lean:37)   ★ DECISIVE ANALYTIC EXCLUSION ★
            │    ├─ New.exists_entireL_quadTwist_ne_zero (Lib/Analytic/QuadraticTwist.lean:796)     [Avoid twisted-zero cancellation]
            │    ├─ New.isPolar_primeRemainder (New/Reduction/Zeros/PrimeError.lean)                [Residue r(s) = (n(s)-n'(s))/(φ(q₀)s(1-s))]
            │    └─ New.IsPolar.landau (Lib/Analytic/Landau.lean:217)                               [Nonnegative Laplace transform ⇒ no pole in Re(s) > β]
            │         ├─ New.exists_Ioi_subset_integrableExpSet (Lib/Analytic/Landau.lean)
            │         └─ New.mem_integrableExpSet_of_summable_taylor (Lib/Analytic/Landau.lean)
            └─ New.eventually_primeRemainder_le_rpow (New/Reduction/OneSidedBound.lean:200)         ★ EARLIEST PRIME-SUM BOUND STRONG ENOUGH TO EXCLUDE ★
                 └─ New.eventually_primeRemainder_natCast_le (New/Reduction/OneSidedBound.lean:125) [Two-cutoff isolation: x vs x₁ ≥ x^(10⁶)]
                      ├─ New.eventually_abs_primeRemainder_exp_le (OneSidedBound.lean:95)           [Classical PNT kills |R(x₁)|]
                      └─ New.Data.primeRemainder_le (OneSidedBound.lean:33)
                           └─ New.star_inequality (New/Reduction/MainInequality.lean:87)            ★ DECISIVE AUTOMORPHIC/LATTICE ENGINE ★
                                ├─ Theorem A: D.span_short_integralRamified_eq_top & D.indexLe_normalizedPoincare (ShortAndEnough.lean:254,373)
                                ├─ Theorem B: D.enough_forms (ShortAndEnough.lean:448)
                                └─ Theorem C: D.integral_forms_long (Determinant/Twist/LongForms.lean:214)
                                     └─ TwistedLattice.covolume_add_index_nonneg (Lattices/TwistedLattice.lean:477)
```

---

## Step-by-Step Backward Trace

### Step 0: Top-Level Theorem Statement
- **Pinned Declaration:** `riemannHypothesis` (`grh/src/Main.lean:5`), `RiemannZetaZerosOnLine` (`grh/src/Statements.lean:3–4`).
- **Exact Lean Signature:**
  ```lean
  theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh
  ```
  where Mathlib's `RiemannHypothesis` (definitionally identical to `RiemannZetaZerosOnLine`) is:
  ```lean
  ∀ s : ℂ, riemannZeta s = 0 → (¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)) → s ≠ 1 → s.re = 1 / 2
  ```
- **Known immediately before:** `New.grh : DirichletLNonvanishingRightOfHalf` (no Dirichlet $L$-function vanishes for $\operatorname{Re}(s) > 1/2$, except at the pole $s = 1$ of a principal character) and `New.zeta_zeros_on_line` (functional-equation reflection).
- **Becomes possible immediately afterward:** Every nontrivial zero of $\zeta(s)$ has $\operatorname{Re}(s) = 1/2$ (and via `New.zeros_on_line New.grh`, every critical-strip zero of every Dirichlet $L$-function has $\operatorname{Re}(s) = 1/2$).
- **Enabling hypothesis / theorem:** `New.grh` and `New.zeta_zeros_on_line`.
- **Mathematical idea to discover:** Reducing the critical-line statement $\operatorname{Re}(s) = 1/2$ to a *one-sided* zero-free half-plane $\operatorname{Re}(s) > 1/2$ for all Dirichlet $L$-functions.
- **Mathematics vs. Formal Bookkeeping:** Pure wrapper (`Main.lean` only binds the five Mathlib-level statements from `Statements.lean` to `New.grh`, `New.zeta_zeros_on_line`, and `New.zeros_on_line`).

---

### Step 1: Critical-Line Reflection (Why Symmetry Alone Is Not Enough)
- **Pinned Declaration:** `New.zeta_zeros_on_line` (`grh/src/New/Main.lean:47–65`) and its Dirichlet counterpart `New.zeros_on_line` (`grh/src/New/Main.lean:28–43`).
- **Exact Lean Signature:**
  ```lean
  lemma New.zeta_zeros_on_line (h : DirichletLNonvanishingRightOfHalf) : RiemannZetaZerosOnLine
  ```
- **Known immediately before:** We have a hypothetical nontrivial zero $s \in \mathbb{C}$ of $\zeta(s)$ ($s \neq 1$, $s \notin \{-2, -4, \dots\}$), together with the hypothesis `h : DirichletLNonvanishingRightOfHalf` (`New.grh`).
- **Becomes possible immediately afterward:** Both $s.\mathrm{re} \le 1/2$ and $1 - s.\mathrm{re} \le 1/2$, forcing $s.\mathrm{re} = 1/2$.
- **Enabling hypothesis / theorem:**
  1. Functional equation of the completed zeta function: `completedRiemannZeta_one_sub` (Mathlib), which yields `riemannZeta (1 - s) = 0`.
  2. **The essential additional ingredient:** `h : DirichletLNonvanishingRightOfHalf` (`New.grh`), applied to both $s$ and $1 - s$ (viewing $\zeta$ as `DirichletCharacter.LFunction (1 : DirichletCharacter ℂ 1)`).
- **Mathematical idea to discover:** Functional-equation symmetry $s \mapsto 1 - s$ only pairs a hypothetical zero at $\operatorname{Re}(s) < 1/2$ with a reflected zero at $\operatorname{Re}(1 - s) > 1/2$. Symmetry alone is completely consistent with off-line pairs $\{\rho, 1 - \rho\}$ (e.g., $0.7 + it$ and $0.3 - it$). To collapse zeros onto $\operatorname{Re}(s) = 1/2$, one needs an asymmetric zero-free half-plane $\operatorname{Re}(z) > 1/2$ so that *neither* $s$ nor $1 - s$ can lie to the right of $1/2$.
- **Mathematics vs. Formal Bookkeeping:**
  - *Mathematics:* `completedRiemannZeta_one_sub` reflects zeros across $\operatorname{Re}(s) = 1/2$; applying half-plane nonvanishing to both $s$ and $1 - s$ pins $\operatorname{Re}(s) = 1/2$.
  - *Formal bookkeeping:* Ruling out $s = 0$ (`riemannZeta_zero`), showing `Gammaℝ s ≠ 0` from `h_nontriv` and `hs0` (`Gammaℝ_eq_zero_iff`) so `riemannZeta s = 0` lifts to `completedRiemannZeta s = 0`, and identifying `riemannZeta z` with `LFunction (1 : DirichletCharacter ℂ 1) z`.
- **`[Interpretation]`:** Think of symmetry as a mirror placed at $\operatorname{Re}(s) = 1/2$. A mirror cannot prevent objects from existing off the mirror—it only guarantees that anything on the left casts a reflection on the right. The actual prohibition happens on the right half-plane $\operatorname{Re}(s) > 1/2$.

---

### Step 2: Level Induction and Reduction to the One-Sided Prime Remainder Criterion
- **Pinned Declaration:** `New.grh` (`grh/src/New/Reduction/OneSidedBound.lean:239–267`).
- **Exact Lean Signature:**
  ```lean
  theorem grh : DirichletLNonvanishingRightOfHalf
  ```
- **Known immediately before:**
  - A hypothetical zero $\rho$ of $L(\rho, \chi)$ with $\operatorname{Re}(\rho) > 1/2$ and $(\chi \neq 1 \lor \rho \neq 1)$.
  - Dirichlet's nonvanishing theorem on $\operatorname{Re}(s) \ge 1$ (`LFunction_ne_zero_of_one_le_re`, ruling out $\rho = 1$).
  - The one-sided prime remainder bound `eventually_primeRemainder_le_rpow` (`OneSidedBound.lean:200`) for all moduli $q_0$ divisible by $18480$ and all primes $d \equiv q_0 / 2 - 1 \pmod{q_0}$.
  - The one-sided criterion `LFunction_ne_zero_of_primeRemainder_le` (`Criterion.lean:37`).
- **Becomes possible immediately afterward:** `χ.LFunction ρ ≠ 0` for every modulus $q \ge 1$, every character $\chi \pmod q$, and every $\rho$ with $\operatorname{Re}(\rho) > 1/2$ (pole excluded).
- **Enabling hypothesis / theorem:** `exists_between hρ` (producing $1/2 < \beta < \operatorname{Re}(\rho)$), `χ.changeLevel (dvd_mul_left q 18480)`, `eventually_primeRemainder_le_rpow`, and `LFunction_ne_zero_of_primeRemainder_le`.
- **Mathematical idea to discover:** Instead of proving the automorphic prime-sum estimate directly at an arbitrary modulus $q$, pass to the amplified modulus $q_0 = 18480 q$ (where $18480 = 2^4 \cdot 3 \cdot 5 \cdot 7 \cdot 11$ supplies all congruence/ramification conditions needed downstream) and choose the residue class $d_0 = q_0 / 2 - 1 = 9240 q - 1 \equiv 7 \pmod 8$, coprime to $q_0$. Because $1/2 < \operatorname{Re}(\rho)$, there is strict room to insert $\beta \in (1/2, \operatorname{Re}(\rho))$ and use $\varepsilon = \beta - 1/2 > 0$.
- **Mathematics vs. Formal Bookkeeping:**
  - *Mathematics:* Inserting a strict gap $\beta \in (1/2, \operatorname{Re}(\rho))$ converts an $O(x^{-1/2+\varepsilon})$ prime-error bound (for every $\varepsilon > 0$) into a strict margin below $\operatorname{Re}(\rho)$.
  - *Formal bookkeeping:* Showing $d_0 = 9240 q - 1$ is odd and coprime to $18480 q = 2(d_0 + 1)$, and using `LFunction_changeLevel` to strip off the finitely many Euler factors $1 - \chi(p) p^{-\rho}$ (each nonzero in $\operatorname{Re}(\rho) > 1/2$).

---

### Step 3 (DECISIVE ANALYTIC EXCLUSION): One-Sided Criterion via Quadratic-Twist Avoidance & Landau's Lemma
- **Pinned Declaration:** `New.LFunction_ne_zero_of_primeRemainder_le` (`grh/src/New/Reduction/Zeros/Criterion.lean:37–91`).
- **Exact Lean Signature:**
  ```lean
  theorem New.LFunction_ne_zero_of_primeRemainder_le {q₀ : ℕ} [NeZero q₀] (hq₀ : 8 ∣ q₀) {d₀ : ℕ}
      (hd₀_mod : d₀ % 8 = 7) (hd₀_cop : d₀.Coprime q₀) {β : ℝ} (hβ : 1 / 2 < β)
      (h_bound : ∀ d : Primes, (d : ℕ) ≡ d₀ [MOD q₀] →
        ∀ᶠ x : ℝ in atTop, primeRemainder d q₀ x ≤ x ^ (β - 1))
      (ψ : DirichletCharacter ℂ q₀) {ρ : ℂ} (hρ_ne : ρ ≠ 1) (hρ_re : β < ρ.re) :
      ψ.LFunction ρ ≠ 0
  ```
- **Known immediately before:**
  - For *every* prime $d \equiv d_0 \pmod{q_0}$, the weighted prime-power remainder
    $$R_{q_0}(x) = \sum_{n \le x} \lambda(n)\!\left(\frac{1}{n} - \frac{1}{x}\right) - \frac{\log x}{\varphi(q_0)} - c_{q_0}, \qquad \lambda(n) = \mathbf{1}_{n \equiv 1 \pmod{q_0}}\,\Lambda(n)\!\left(1 - \left(\frac{n}{d}\right)\right)$$
    satisfies the **one-sided upper bound** $R_{q_0}(x) \le x^{\beta - 1}$ for all sufficiently large $x$.
  - A hypothetical zero $\rho \neq 1$ of $L(\rho, \psi)$ with $\operatorname{Re}(\rho) > \beta > 1/2$.
- **Becomes possible immediately afterward:** `ψ.LFunction ρ ≠ 0` — the hypothetical off-line zero $\rho$ is **ruled out by contradiction**.
- **Enabling theorems (opened below):**
  1. **`New.exists_entireL_quadTwist_ne_zero` (`grh/src/Lib/Analytic/QuadraticTwist.lean:796`)** — *Anti-cancellation*: Because $\lambda(n) = \Lambda(n)(1 - (n/d))$, the Laplace transform of $R_{q_0}(e^v)$ has residue $\frac{n(s) - n'(s)}{\varphi(q_0)\,s(1-s)}$, where $n(s) = \sum_{\chi \bmod q_0} \operatorname{ord}_s(\mathrm{entireL}\,\chi)$ and $n'(s) = \sum_{\chi \bmod q_0} \operatorname{ord}_s(\mathrm{entireL}(\chi \cdot (\cdot/d)))$. If a twisted $L$-function also vanished at $\rho$, then $n(\rho)$ and $n'(\rho)$ could cancel! Using smoothed Jacobi theta series, Hadamard's three-lines lemma (`eventually_rpow_lt_thetaTailIntegral`), Pólya–Vinogradov (`norm_sum_jacobiSym_le`), and quadratic reciprocity (`legendreSym_eq_jacobiSym_ordCompl`, which uses $d \equiv 7 \pmod 8$), the proof shows at most $O(X^{1 - \delta/2})$ primes $d \le X$ in the class $d_0 \pmod{q_0}$ are "bad" (`zero_density_quadTwist`, line 732). Since $\sum_{p \equiv d_0} \frac{\log p}{p} = \infty$, there exists a good prime $d \equiv d_0 \pmod{q_0}$ such that $n'(s) = 0$ on the entire box $\{\operatorname{Re}(s) \ge \beta,\; |\operatorname{Im}(s)| \le |\operatorname{Im}(\rho)|\}$.
  2. **`New.isPolar_primeRemainder` (`grh/src/New/Reduction/Zeros/PrimeError.lean`)** — *Pole visibility & real-axis sign*: For this good prime $d$, the Laplace transform $\Phi(s) = \int_0^\infty R_{q_0}(e^v) e^{(1-s)v}\,dv$ continues meromorphically to $\operatorname{Re}(s) > 0$ with at most simple poles and residue $r(s) = \frac{n(s)}{\varphi(q_0)\,s(1-s)}$ on $\{\operatorname{Re}(s) > \beta,\; |\operatorname{Im}(s)| \le |\operatorname{Im}(\rho)|\}$. Crucially:
     - At our hypothetical zero $\rho$: $n(\rho) \ge 1$ and $\rho \notin \{0, 1\}$, so $r(\rho) \neq 0$ (a genuine pole!).
     - At every **real** $x > \beta$: if $\beta < x \le 1$, then $x(1-x) \ge 0$ and $n(x) \ge 0$, so $\operatorname{Re}(r(x)) \ge 0$; if $x \ge 1$, then $n(x) = 0$ (`entireL_ne_zero`), so $r(x) = 0$. Hence $\operatorname{Re}(r(x)) \ge 0$ for *all* real $x > \beta$ (`h_nonneg`, lines 66–74).
  3. **`New.IsPolar.landau` (`grh/src/Lib/Analytic/Landau.lean:217–260`)** — *Landau's nonnegativity contradiction*: Substituting $x = e^v$, the one-sided bound $R_{q_0}(e^v) \le e^{(\beta - 1)v}$ implies $K e^{\beta v} - R_{q_0}(e^v) e^v \ge 0$ for all $v > 0$ (`exists_mul_exp_le` / `exists_measure_laplace_eq`). Thus $\Psi(s) = \frac{K}{s - \beta} - \Phi(s)$ is the Laplace transform of a **nonnegative measure** $\mu$ on $(-\infty, 0]$. Let $a = \sup(\{\beta\} \cup S^c)$ be the abscissa of convergence (at least $\beta$). If $a > \beta$:
     - For real $x > a$ approaching $a$, $(x - a)\Psi(x) \ge 0$ because $\Psi(x) \ge 0$, forcing the residue $c = \lim_{z \to a}(z - a)\Psi(z)$ to satisfy $c \ge 0$.
     - Yet $\Psi(z) = \frac{K}{z-\beta} - \Phi(z)$ has residue $-r(a)$ at $a > \beta$, and $\operatorname{Re}(-r(a)) \le 0$ by `h_nonneg`!
     - Therefore $c = 0$ (removable singularity at $a$!). By `mem_integrableExpSet_of_summable_taylor` (`Landau.lean:33`) and `exists_Ioi_subset_integrableExpSet` (`Landau.lean:183`), the nonnegative Taylor series of $\Psi$ at a point $z > a$ converges strictly past $a$, extending convergence to $(b, \infty)$ with $b < a$ — contradicting the definition of $a$!
     - Hence $a = \beta$, so $\Psi$ (and therefore $\Phi$) is analytic throughout $\operatorname{Re}(s) > \beta$, forcing $r(\rho) = 0$, hence $n(\rho) = 0$, hence `entireL ψ ρ ≠ 0`, hence `ψ.LFunction ρ ≠ 0`!
- **Mathematical idea to discover:** An off-line zero $\rho$ with $\operatorname{Re}(\rho) > \beta$ creates a pole of $\Phi(s)$ at $\rho$, which by Landau's theorem would force the nonnegative shifted Laplace transform $\Psi(s) = K/(s-\beta) - \Phi(s)$ to blow up *first* at a real point $a \ge \operatorname{Re}(\rho) > \beta$ with a positive residue. Because $1/(x(1-x)) > 0$ on $(0, 1)$, real zeros of $L(x, \chi)$ contribute *positive* residues to $\Phi(x)$ and hence *nonpositive* residues to $\Psi(x)$ — the opposite sign! Thus no real blowup can happen, so no off-line pole can exist either. The quadratic-twist zero-density lemma is the essential safeguard preventing a twisted zero from hiding $\rho$'s pole.
- **Mathematics vs. Formal Bookkeeping:**
  - *Mathematics:* Quadratic-twist zero avoidance (`exists_entireL_quadTwist_ne_zero`), Laplace residue formula (`isPolar_primeRemainder`), and Landau's sign-obstruction (`IsPolar.landau`).
  - *Formal bookkeeping:* Translating `d ≡ d₀ [MOD q₀]` to `ZMod q₀`, rewriting `x = exp v`, checking `ρ ≠ 0` (`ne_zero_of_re_pos`), and unwrapping `entireL ψ` back to `ψ.LFunction` via `Function.update_of_ne hρ_ne` for the principal character (`lines 86–91`).
- **`[Interpretation]`:** An off-line zero with $\operatorname{Re}(\rho) > 1/2$ acts like an oscillating wave of amplitude $x^{\operatorname{Re}(\rho) - 1}$ inside the prime-counting error $R_{q_0}(x)$. Any oscillating wave must eventually push *above* $+x^{\beta - 1}$ unless it is canceled by a real-axis term — and the real-axis sign in $x(1-x) > 0$ makes real zeros push in the wrong direction to cancel it. That is why a *one-sided* upper bound $R_{q_0}(x) \le x^{-1/2+\varepsilon}$ (no lower bound needed!) already kills every zero in $\operatorname{Re}(s) > 1/2$.

---

### Step 4: Two-Cutoff PNT Isolation — Producing the One-Sided Bound `R_{q₀}(x) ≤ x^{-1/2 + ε}`
- **Pinned Declarations:**
  - `New.eventually_primeRemainder_le_rpow` (`grh/src/New/Reduction/OneSidedBound.lean:200–235`)
  - `New.eventually_primeRemainder_natCast_le` (`grh/src/New/Reduction/OneSidedBound.lean:125–155`)
  - `New.eventually_abs_primeRemainder_exp_le` (`grh/src/New/Reduction/OneSidedBound.lean:95–117`)
  - `New.Data.primeRemainder_le` (`grh/src/New/Reduction/OneSidedBound.lean:33–69`)
- **Exact Lean Signature (`eventually_primeRemainder_le_rpow`):**
  ```lean
  theorem eventually_primeRemainder_le_rpow {q₀ : ℕ} [NeZero q₀] (hq₀ : 18480 ∣ q₀) {d : ℕ}
      [hd_prime : Fact d.Prime] (hd : d ≡ q₀ / 2 - 1 [MOD q₀]) {ε : ℝ} (hε : 0 < ε) :
      ∀ᶠ y : ℝ in atTop, primeRemainder d q₀ y ≤ y ^ (-1 / 2 + ε)
  ```
- **Known immediately before:**
  - `star_inequality D : D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5` (`MainInequality.lean:87`), where `D.totalRemainder` expresses `R_{q₀}(x)` minus error terms evaluated at a vastly larger second cutoff $x_1 \ge x^{10^6}$ (`D.totalRemainder_eq`).
  - Existence of admissible data `D : Data P` for every large integer $x$ with $m \ge x^{1/2}$, $\log b \le 2 x^{\varepsilon}$, and $\log x_1 \ge x^{\varepsilon / 12}$ (`eventually_exists_data_scales`, line 74).
  - Classical Prime Number Theorem in arithmetic progressions (`eventually_abs_primeRemainder_le` in `New/Reduction/Zeros/PrimeNumberTheorem.lean`): $|R_q(y)| \le (\log y)^{-B}$ for any fixed $B \in \mathbb{N}$.
- **Becomes possible immediately afterward:** The pure one-sided upper bound $R_{q_0}(y) \le y^{-1/2 + \varepsilon}$ for all large real $y$, which directly feeds `New.grh` and `New.LFunction_ne_zero_of_primeRemainder_le`.
- **Enabling hypothesis / theorem:** `Data.primeRemainder_le` divides `star_inequality` by $m \cdot a \cdot \#\Phi_b$ to get
  $$R_{q_0}(x) \le \frac{\varphi(q_0)\,(\log b)^6}{m} + |R_{q_0}(x_1)| + (\log b)\,|R_1(x_1)|.$$
  With $m \ge \sqrt{x}$ and $\log b \le 2 x^\varepsilon$, the first term is $O(x^{-1/2 + 6\varepsilon})$. Because $\log x_1 \ge x^{\varepsilon/12}$, choosing $B \ge 24/\varepsilon$ in the classical PNT gives $|R(x_1)| \le (\log x_1)^{-B} \le x^{-2}$, making the $x_1$ terms negligible!
- **Mathematical idea to discover:** The classical PNT is far too weak at scale $x$ (giving only $(\log x)^{-B}$), but if you evaluate the classical PNT at a *super-exponentially larger* cutoff $x_1 = \exp(x^{\varepsilon/12})$, a mere logarithmic saving $(\log x_1)^{-B}$ becomes a polynomial saving $x^{-2} \ll x^{-1/2}$! Meanwhile, the number of lifts $m \asymp \sqrt{x}$ is what produces the exact $x^{-1/2}$ exponent in $\frac{(\log b)^6}{m}$.
- **Mathematics vs. Formal Bookkeeping:**
  - *Mathematics:* Balancing the three scales $x \ll x_1 \ll b$ and lift count $m \asymp \sqrt{x}$ so PNT kills the $x_1$-tail while $1/m$ delivers $x^{-1/2 + O(\varepsilon)}$.
  - *Formal bookkeeping:* Extending the integer bound `eventually_primeRemainder_natCast_le` to real $y$ via `primeRemainder_sub_primeRemainder_floor_le` ($R_q(y) - R_q(\lfloor y \rfloor) \le 26/y$) and `natFloor_rpow_le_two_mul_rpow`, and rescaling $\delta = \min(1/200, \varepsilon/7)$ so $6\delta + \delta \le \varepsilon$.

---

### Step 5 (DECISIVE AUTOMORPHIC/LATTICE ENGINE): `star_inequality` and Theorems A, B, C
- **Pinned Declaration:** `New.star_inequality` (`grh/src/New/Reduction/MainInequality.lean:87–156`).
- **Exact Lean Signature:**
  ```lean
  theorem star_inequality {P : Parameters} (D : Data P) :
      D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5
  ```
- **Known immediately before:** Three deep structural theorems on spaces of automorphic forms on definite unitary groups attached to the admissible data `D`:
  1. **Theorem A — Short integral source forms & small index** (`D.span_short_integralRamified_eq_top` at `New/Reduction/ShortAndEnough.lean:254`, `D.indexLe_normalizedPoincare` at `ShortAndEnough.lean:373`): Integral ramified source forms whose $m$-fold theta lifts have squared norm $\le \exp(\mathrm{mainAmount} - m\cdot\mathrm{totalRemainder} + f a \log^4 b)$ span the source space, and their projected Poincaré images have bounded logarithmic index in the target lattice.
  2. **Theorem B — Enough forms** (`D.enough_forms` at `New/Reduction/ShortAndEnough.lean:448`): A small set $t$ of translates (`#t · dim(src) ≤ 5 · targetDim · log(1 + 2b²)`) spans at least $(1 - 4/b^2)\,\mathrm{targetDim}$ of the target space.
  3. **Theorem C — Integral forms are long** (`D.integral_forms_long` at `New/Determinant/Twist/LongForms.lean:214`, proved from the adelic product formula with prime twists `TwistedLattice.covolume_add_index_nonneg` at `New/Reduction/Lattices/TwistedLattice.lean:477`): Any linearly independent family $y$ of $n \ge (1 - 4/b^2)\,\mathrm{targetDim}$ target forms with index $\le \delta$ and covolume $\le c$ satisfies
     $$\mathrm{targetDim}\cdot(\mathrm{mainAmount} - 3 f a \log^4 b) \le c + 2\delta.$$
- **Becomes possible immediately afterward:** Subtracting the lower bound (Theorem C) from the upper bound (Theorems A & B) **cancels the huge leading term `targetDim · D.mainAmount`** cleanly, leaving
  $$n \cdot (D.m \cdot D.\mathrm{totalRemainder}) \le D.\mathrm{targetDim} \cdot (4\,\mathrm{loss} + 2\,\mathrm{indexPerDim}),$$
  and dividing by $n \ge \mathrm{targetDim} / 2$ yields $D.m \cdot D.\mathrm{totalRemainder} \le D.f \cdot D.a \cdot D.\log B^5$.
- **Enabling hypothesis / theorem:** `D.enough_forms`, `D.span_short_integralRamified_eq_top`, `D.indexLe_normalizedPoincare`, `D.integral_forms_long`, `D.mainAmount_nonneg`, and `TwistedLattice.covolumeLe_of_normSqAt_le`.
- **Mathematical idea to discover:** This is the diophantine/automorphic height comparison ("size vs. divisibility", analogous to Gelfond–Schnirelman / Bost / Laurent interpolation determinants): construct a near-basis of integral automorphic forms whose archimedean lengths are compressed by a factor $\exp(-m\cdot\mathrm{totalRemainder})$ coming from prime-counting divisibility of theta-function jets (`New/Derivatives`), while the global product formula over all places (`TwistedLattice.covolume_add_index_nonneg`) forces any integral near-basis to have covolume $+$ twice index at least $\mathrm{targetDim}\cdot\mathrm{mainAmount}$. If $R_{q_0}(x)$ were too large and positive, the forms would be *too short* to be nonzero integral lattice vectors!
- **Mathematics vs. Formal Bookkeeping:**
  - *Mathematics:* Constructing the short spanning family (A+B), comparing its covolume+index against the product-formula lower bound (C), and cancelling `D.mainAmount`.
  - *Formal bookkeeping:* Extracting a basis `y : Fin n → D.targetForms` from the union of translates (`exists_fun_fin_finrank_span_eq`), checking `n ≥ targetDim / 2` from `4 / b² ≤ 1/2`, and absorbing `4·loss + 2·indexPerDim` into `f a log⁵ b` via `D.le_of_hasLogBound`.
- **`[Interpretation]`:** Here is the deepest root of the $1/2$ barrier: an off-line zero with $\operatorname{Re}(\rho) > 1/2$ would force $R_{q_0}(x)$ to surge above $x^{-1/2+\varepsilon}$ infinitely often, which would compress the archimedean covolume of $n \approx \mathrm{targetDim}$ linearly independent integral theta lifts below what the global product formula allows for nonzero algebraic integers — an impossibility!

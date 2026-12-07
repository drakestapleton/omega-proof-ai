# Lesson 2: Two-Cutoff PNT Isolation — Why $m \asymp \sqrt{x}$ Pins the Exponent at $-1/2 + \varepsilon$

*Second lesson for a mathematician reading the November 2026 Lean 4 proof of the Riemann Hypothesis (`lsernau/grh-lean`, commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. The mystery left open by Lesson 1

In [Lesson 1](../lesson_01_off_line_zero.md), we saw that Landau's nonnegativity trap (`New.IsPolar.landau`) rules out every off-line zero $\rho$ with $\operatorname{Re}(\rho) > \beta > 1/2$ as soon as we supply a **one-sided upper bound** on the weighted prime-counting remainder:
$$R_{q_0}(y) \le y^{-1/2 + \varepsilon} \qquad \text{for all sufficiently large real } y.$$

Two questions immediately confront any mathematician:
1. **How can the *classical* Prime Number Theorem**—which only gives a weak logarithmic saving $|R_q(y)| \le (\log y)^{-B}$—help prove a *square-root* power saving $y^{-1/2 + \varepsilon}$?
2. **Why does the exponent land sharply at $-1/2 + \varepsilon$** instead of stalling at $-1/4$ or $-1/2 + c$?

Both answers live in [`grh/src/New/Reduction/OneSidedBound.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean) and [`grh/src/New/Reduction/Data/Sizes.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Data/Sizes.lean).

---

## 2. The scale hierarchy of admissible data (`Data.Sizes` & `Existence`)

For fixed parameters `P` (a modulus $q_0$ divisible by $18480$ and a prime $d \equiv q_0/2 - 1 \pmod{q_0}$), the proof constructs admissible data `D : Data P` at every large integer $x$ (`New.eventually_exists_data`, [`grh/src/New/Reduction/Data/Existence.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Data/Existence.lean), lines 898–923). The data bundle three vastly separated scales $x \ll x_1 \ll b$ and the lift count $m$:

| Quantity | Pinned Scale (`Data/Sizes.lean` & `Data/Existence.lean`) | Role in the Isolation Step |
|---|---|---|
| $x = D.x$ | Primary cutoff (large integer) | Where we want $R_{q_0}(x) \le x^{-1/2 + \varepsilon}$ |
| $m = D.m$ | Least power of $2$ with $m \ge \sqrt{x}$, so $x \le m^2 \le 4x$ (`AdmissibleData.lean:114`, `Sizes.lean:69`, `Existence.lean:903`) | Number of theta lifts; sets the denominator $1/m \le x^{-1/2}$ |
| $x_1 = D.x_1$ | $\lfloor \exp(x^{\varepsilon/6}) \rfloor$, with $\log x_1 \ge x^{\varepsilon/12}$ and $x^{10^6} \le x_1$ (`Sizes.lean:46`, `OneSidedBound.lean:74–89`) | Super-exponential second cutoff where classical PNT crushes $|R(x_1)| \le x^{-2}$ |
| $b = D.b$ | Least multiple of $q_1 x_1$ above $\exp(x^\varepsilon)$, so $\log b \le 2 x^\varepsilon$, $(\log x_1)^6 \le \log b$, $(\log b)^{100} \le x$ (`Sizes.lean:58, 63`, `OneSidedBound.lean:75`) | Weight at $b$-places; $(\log b)^6 \le 64 x^{6\varepsilon}$ stays sub-polynomial |
| $a = D.a = x b$ | Long derivative order; $x^{999} \le a / x_1 \le b / x^{999}$ (`Sizes.lean:182`) | Cancels cleanly when dividing `star_inequality` by $m \cdot a \cdot \#\Phi_b$ |
| $2^s, f, \mathrm{rd}_E$ | $2^s = m^{22}$, $x^{11} \le 2^s \le f \le q_1 \le x^{12}$, $\mathrm{rd}_E \in [x^{10}, x^{12}]$ (`Sizes.lean:19–20`, `Existence.lean:559`) | Field tower degree and infinite-place count $f = \varphi(q_0)\,\#\Phi_a$ |

---

## 3. The five-step isolation chain (`OneSidedBound.lean`)

The automorphic engine (`New.star_inequality`, [`grh/src/New/Reduction/MainInequality.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/MainInequality.lean), line 87) outputs a single global inequality:
$$D.m \cdot D.\mathrm{totalRemainder} \le D.f \cdot D.a \cdot (\log b)^5.$$
Here `D.totalRemainder` (`New/Reduction/PrimeSums.lean:73, 177`) compares the prime sum at cutoff $x$ against the prime sums at the super-exponentially larger cutoff $x_1$. Here is how `OneSidedBound.lean` extracts $R_{q_0}(y) \le y^{-1/2 + \varepsilon}$ line by line:

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (commit `72fead102f663d5c7a407964a13dc0cf9d977207`) |
|---|---|---|
| **1. Divide out the automorphic scaling.** Rewrite $R_{q_0}(x)$ in terms of `D.totalRemainder` (using `D.totalRemainder_eq`), divide `star_inequality` by $m \cdot a \cdot \#\Phi_b$, substitute $f = \varphi(q_0)\,\#\Phi_a$, and apply the sparse-place ratio $\#\Phi_a / \#\Phi_b \le \log b$. The huge factor $a = xb$ cancels identically! | $R_{q_0}(x) \le \dfrac{\varphi(q_0)\,(\log b)^6}{m} + |R_{q_0}(x_1)| + (\log b)\,|R_1(x_1)|$. | [`New/Reduction/OneSidedBound.lean:33–67`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L33-L67):<br>`lemma Data.primeRemainder_le`<br>`rw [D.totalRemainder_eq]; field`<br>`rw [D.f_eq_card_aPlaces_mul, Nat.cast_mul]` |
| **2. Lock in the three scales at every large integer $x$.** For any $0 < \varepsilon < 1/100$, extract admissible data `D` with $D.x = x$, $\log b \le 2 x^\varepsilon$, $m \ge \sqrt{x}$ (from `D.m_mem`), and $\log x_1 \ge x^{\varepsilon/12}$ (from $x^{\varepsilon/6} - 1 \ge x^{\varepsilon/12}$ once $x^{\varepsilon/12} \ge 2$). | $\forall^\infty x \in \mathbb{N},\; \exists D : \mathrm{Data}\; P:\; D.x = x,\; \log b \le 2x^\varepsilon,\; x^{1/2} \le m,\; x^{\varepsilon/12} \le \log x_1$. | [`New/Reduction/OneSidedBound.lean:74–89`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L74-L89):<br>`lemma eventually_exists_data_scales`<br>`exact (Set.mem_Icc.1 D.m_mem).1` |
| **3. Classical PNT annihilates the $x_1$-tail.** By the classical Prime Number Theorem in arithmetic progressions (`eventually_abs_primeRemainder_le`), $|R_q(y)| \le (\log y)^{-B}$ for any fixed $B \in \mathbb{N}$. Pick $B \ge 24/\varepsilon$ and evaluate at $y = \exp(l)$ with $l \ge x^{\varepsilon/12}$: a mere logarithmic saving in $x_1$ becomes a *polynomial* saving $x^{-2}$ in $x$! | $\forall^\infty x \in \mathbb{N},\; \forall l \ge x^{\varepsilon/12}:$<br>$|R_{q_0}(e^l)| \le x^{-2}$ and $|R_1(e^l)| \le x^{-2}$. | [`New/Reduction/OneSidedBound.lean:95–117`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L95-L117):<br>`lemma eventually_abs_primeRemainder_exp_le`<br>`obtain ⟨B, hB⟩ : ∃ B : ℕ, 24 / ε ≤ B := exists_nat_ge (24 / ε)`<br>`1 / log (exp l) ^ B ≤ (x : ℝ) ^ (-2 : ℝ)` |
| **4. Combine at integer $x$.** Substitute $\log b \le 2 x^\varepsilon$, $m \ge x^{1/2}$, and $|R(x_1)| \le x^{-2}$ into `Data.primeRemainder_le`. The first term gives $64\,\varphi(q_0)\,x^{-1/2 + 6\varepsilon}$, while the two $x_1$-terms contribute at most $x^{-2} + 2 x^{\varepsilon - 2} \le 3 x^{-1/2 + 6\varepsilon}$. | $\forall^\infty x \in \mathbb{N}:$<br>$R_{q_0}(x) \le (64\,\varphi(q_0) + 3)\,x^{-1/2 + 6\varepsilon}$. | [`New/Reduction/OneSidedBound.lean:125–155`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L125-L155):<br>`lemma eventually_primeRemainder_natCast_le`<br>`((x : ℝ) ^ ε) ^ 6 / (x : ℝ) ^ (1 / 2 : ℝ) = (x : ℝ) ^ (-1 / 2 + 6 * ε)` |
| **5. Pass from integers to all real $y$.** Choose $\delta = \min(1/200,\, \varepsilon/7)$ so $6\delta + \delta \le \varepsilon$. Bound $R_{q_0}(y) - R_{q_0}(\lfloor y \rfloor) \le 26 / y$ (`primeRemainder_sub_primeRemainder_floor_le`) and $\lfloor y \rfloor^t \le 2 y^t$ (`natFloor_rpow_le_two_mul_rpow`), then absorb the constant $2C + 26$ into the spare factor $y^\delta$. | $\forall^\infty y \in \mathbb{R}:$<br>$R_{q_0}(y) \le y^{-1/2 + \varepsilon}$. | [`New/Reduction/OneSidedBound.lean:200–235`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L200-L235):<br>`theorem eventually_primeRemainder_le_rpow`<br>`refine ⟨min (1 / 200) (ε / 7), ...⟩` |

---

## 4. Mechanistic answer: Why $m \asymp \sqrt{x}$ pins the exponent sharply at $-1/2 + \varepsilon$

In `Data.primeRemainder_le` (`OneSidedBound.lean:33–67`), the exponent on $R_{q_0}(x)$ is controlled by **one ratio**:
$$\frac{(\log b)^6}{m}.$$
Because $\log b \le 2 x^\varepsilon$ has arbitrarily small polynomial exponent $\varepsilon > 0$, the power saving on $R_{q_0}(x)$ is literally $m^{-1} \cdot x^{O(\varepsilon)}$.

1. **Why $m \ge \sqrt{x}$ delivers $-1/2 + \varepsilon$:** Choosing $m$ to be the least power of $2$ with $m \ge \sqrt{x}$ (`Existence.lean:903`, `AdmissibleData.lean:114`) forces $1/m \le x^{-1/2}$, so $(\log b)^6 / m \le 64\,x^{-1/2 + 6\varepsilon}$.
2. **Why $m$ cannot be pushed significantly past $\sqrt{x}$ (the upper ceiling `m ≤ 2√x`):**
   - **Coupled scale locks in `Data/Sizes.lean`:** Every downstream size bound in the proof is linked to $m \in [\sqrt{x}, 2\sqrt{x}]$ via `New/Reduction/Data/Magnitudes.lean:421` (`HasLogBound`) and `Sizes.lean:69` (`m_sq_mem_Icc : x ≤ m² ≤ 4x`). In particular, `Existence.lean:559` locks the field-tower height by $2^s = m^{22}$, giving $f \asymp x^{11}$ infinite places, rank $r \in [x^5, 3x^5]$, top rank $n_m = k + m(t+1) \asymp x^{11/2}$, and level $\log N \in [m \log b,\, 30 m \log b]$ (`Sizes.lean:16–25`).
   - **Prime-congruence divisibility loss at $p \equiv \pm 1 \pmod m$:** In [`New/UpperBound/Size/ShortColumns.lean:91–96`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/UpperBound/Size/ShortColumns.lean#L91-L96), the local divisibility loss at a non-split prime $p < x_1$ is
     $$\mathrm{loss}(p) = f\,a\,(\log b)^2 \cdot \frac{a}{p} \cdot \begin{cases} m & \text{if } m \mid p - 1 \text{ or } m \mid p + 1, \\ 1 & \text{otherwise.} \end{cases}$$
     Meanwhile, the collision exponent $j_p = \lceil 2mfa/p \rceil$ (`ShortColumns.lean:107`) is divided by $m^2 f$ in `New/UpperBound/Divisibility/LocalDivisibility.lean:296`, requiring $m^2$ to stay balanced against the prime-sum cutoff $x$ and the error unit $f a (\log b)^3$.
   - **The sharp barrier of RH itself:**

> **`[Interpretation]`:** Two-cutoff isolation is a *lever* with fulcrum at $x_1 = \exp(x^{\varepsilon/12})$. At scale $x$, the classical PNT is uselessly weak ($(\log x)^{-B}$). By pushing the comparison cutoff all the way out to $x_1 = \exp(x^{\varepsilon/12})$, the weak logarithmic saving $(\log x_1)^{-B}$ turns into $x^{-B\varepsilon/12} \le x^{-2}$, erasing the comparison tail completely. What remains is $O(x^{6\varepsilon} / m)$. Thus the entire Riemann Hypothesis reduces to building $m \ge \sqrt{x}$ simultaneous theta lifts whose height comparison (`star_inequality`) stays within error $f a (\log b)^5$. You cannot beat $m \asymp \sqrt{x}$ asymptotically because $\zeta(s)$ *actually has* zeros on $\operatorname{Re}(s) = 1/2$, which force $R_{q_0}(x)$ to oscillate at scale $\Omega(x^{-1/2})$!

---

## 5. Mathematics vs. Formal Bookkeeping

- **Mathematics:**
  - Dividing `star_inequality` by $m a \#\Phi_b$ to isolate $R_{q_0}(x)$ against $|R_{q_0}(x_1)|$ and $(\log b)|R_1(x_1)|$ (`Data.primeRemainder_le`, `OneSidedBound.lean:33–67`).
  - Choosing the super-exponential second cutoff $\log x_1 \ge x^{\varepsilon/12}$ so the classical PNT with $B \ge 24/\varepsilon$ yields a polynomial bound $x^{-2}$ (`eventually_abs_primeRemainder_exp_le`, `OneSidedBound.lean:95–117`).
  - Choosing $m \in [\sqrt{x}, 2\sqrt{x}]$ so $1/m$ delivers the sharp exponent $-1/2 + O(\varepsilon)$ (`eventually_exists_data_scales`, `eventually_primeRemainder_natCast_le`).
- **Formal Bookkeeping:**
  - Rescaling $\delta = \min(1/200,\, \varepsilon/7)$ so $6\delta + \delta \le \varepsilon$ (`OneSidedBound.lean:210–219`).
  - Stepping from integer $x = \lfloor y \rfloor$ to real $y \ge 2$ via `primeRemainder_sub_primeRemainder_floor_le` ($R_q(y) - R_q(\lfloor y \rfloor) \le 26/y$, lines 159–167) and `natFloor_rpow_le_two_mul_rpow` ($\lfloor y \rfloor^t \le 2 y^t$, lines 170–181).
  - Converting the congruence $d \equiv q_0/2 - 1 \pmod{q_0}$ into `q₀ ∣ 2 * (d + 1) ∧ ¬q₀ ∣ d + 1` (`dvd_two_mul_succ_and_not_dvd_succ`, lines 185–195) to construct `P : Parameters`.

---

*Next:* [Lesson 3 — Theorem A: Short Integral Forms & Theta-Jet Divisibility](lesson_03_theorem_a_jets.md)

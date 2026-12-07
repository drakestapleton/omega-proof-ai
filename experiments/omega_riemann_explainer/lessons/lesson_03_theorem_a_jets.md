# Lesson 3: Theorem A — Short Integral Forms & Theta-Jet Divisibility

*Third lesson for a mathematician reading the November 2026 Lean 4 proof of the Riemann Hypothesis (`lsernau/grh-lean`, commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. Where the prime sum $R_{q_0}(x)$ enters the automorphic world

In `New.star_inequality` (`MainInequality.lean:87`), the upper bound on the covolume $+$ twice index of a near-basis of target forms is supplied by **Theorem A** (`New/Reduction/ShortAndEnough.lean:254, 373`).

Theorem A has two halves:
- **Theorem A (a) — Size (`span_short_integralRamified_eq_top`):** The space of ramified source forms is spanned by integral forms $\varphi$ whose projected Poincaré images $s\,\mathfrak{p}\,\varphi$ have *compressed* $m$-fold theta lifts:
  $$\|\Theta_1(s\,\mathfrak{p}\,\varphi)\|_\sigma^2 \le \exp\!\big(D.\mathrm{mainAmount} - D.m \cdot D.\mathrm{totalRemainder} + f a (\log b)^4\big)$$
  for every translate $s \in \bar{G}$ (`D.chosenGL`) and every field automorphism $\sigma \in \operatorname{Aut}(\mathbb{C})$.
- **Theorem A (b) — Index (`indexLe_normalizedPoincare`):** Any finite family of images $s\,\mathfrak{p}\,\varphi$ ($s \in t$, $\varphi \in D.\mathrm{integralRamified}$) has bounded logarithmic index in the target twisted lattice:
  $$\mathrm{IndexLe}\!\left(y,\; \#t \cdot \dim(\mathrm{src}) \cdot 2 f a (\log b)^3\right).$$

**The crucial twist:** Notice the minus sign in $- D.m \cdot D.\mathrm{totalRemainder}$! How does a positive prime-counting remainder $R_{q_0}(x)$ *shrink* the archimedean norm of an automorphic form?

**Answer: $p$-adic divisibility of theta-function jets!** If an integral automorphic form is divisible at every small non-split prime $p < x_1$ by $p^{\mathrm{gain}(p) - \mathrm{err}_p}$, we can divide the form by the rational integer $\prod p^{\lfloor \mathrm{gain}(p) - \mathrm{err}_p \rfloor}$ (`D.invGainFactor`, `ShortAndEnough.lean:93`) **without losing integrality** (up to a tiny controlled index), while its archimedean squared norm drops by $\exp(-2 \sum \mathrm{gain}(p)\log p)$!

---

## 2. How Theorem A works: From theta-jet divisibility to compressed lifts

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (commit `72fead102f663d5c7a407964a13dc0cf9d977207`) |
|---|---|---|
| **1. Measure the divisibility asked at each prime $p$.** For each non-split prime $p < x_1$, define the local prime sum $s_p(y, \sigma)$ summing $(y / p^e - w(u(-p^e)\sigma))^+$ over partner exponents $e \in I_p$ (odd $e$ for inert $p$, all $e \ge 1$ for $p = d$, empty for split $p$). The total divisibility asked of the $m$-fold lift at $p$ is $\mathrm{gain}(p) = m\big(\sum_{\tau \in \Phi_a} s_p(a, \tau) + k \sum_\sigma s_p(w(\sigma), \sigma)\big)$. | $s_p(y, \sigma) = v(\pi_p)\sum_{e \in I_p} \big(y/p^e - w(u(-p^e)\sigma)\big)^+$;<br>$\mathrm{gain}(p) = m\!\left(\sum_{\tau \in \Phi_a} s_p(a, \tau) + k\,F(p)\right)$. | [`New/UpperBound/Size/ShortColumns.lean:72–83`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/UpperBound/Size/ShortColumns.lean#L72-L83):<br>`def localPrimeSum`, `def localPrimeSumTotal`, `def gain` |
| **2. Prove $p$-adic jet divisibility via Schur minors & charge exponents.** At an inert/ramified prime $p$ ($\chi_K(p) \neq 1$), replace each entry of the Schur differential operator `schurJet κ F i' i` by a product of minors `minorProd i' y` (`exists_norm_schurJet_le_norm_jet_minorProd`), then bound its $p$-adic norm via normal-form charge exponents (`norm_jet_minorProd_le_of_hasNormalForm`). This is the higher-rank generalization of Katz–Chellali supersingular congruence divisibility! | For $\chi_K(p) \neq 1$: $\exists y$ over $\mathcal{O}_{\mathbb{C}_p}$ with $\|\mathrm{schurJet}_\kappa F(i', i)\|_p \le \|\mathrm{jet}(P_y, F)\|_p$, and normal-form charges bound $\|\mathrm{jet}(P_y, F)\|_p$ by $p^{-\text{deduction}}$. | [`New/Derivatives/Divisibility/Count.lean:707, 800`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Derivatives/Divisibility/Count.lean#L707-L826):<br>`theorem norm_jet_minorProd_le_of_hasNormalForm`<br>`lemma exists_norm_schurJet_le_norm_jet_minorProd` |
| **3. Short integral forms span the ramified source.** At free level $K \le \mathrm{stdLevel}$, short integral source forms span `D.SourceForm` (`span_isShort_eq_top`). Applying the ramifying operator $\prod_{w \mid \pi_N}(1 - z_w)$ multiplies the squared norm bound by at most $4^f$ (`isShort_ramifyingOp`), so `exp(D.errorUnit)`-short integral forms span `D.ramifiedSourceForms`. | $\operatorname{span}_{\mathbb{C}}\{\varphi \in D.\mathrm{ramifiedSourceForms} \mid \mathrm{IsShort}(\exp(f a \log^3 b),\, \varphi)\} = \top$. | [`New/UpperBound/Size/ShortColumns.lean:965–1011`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/UpperBound/Size/ShortColumns.lean#L965-L1011):<br>`lemma isShort_ramifyingOp`<br>`lemma span_isShort_eq_top`<br>`lemma span_isShort_ramifiedSourceForms_eq_top` |
| **4. Seesaw identity + dividing out `invGainFactor` gives Theorem A (a).** By the seesaw identity (`exists_lowerChain_poincare_eq`), the lower chain on Poincaré images equals the upper `compositeLift` on ramified source forms. Bounding the archimedean norm of `compositeLift` (`weylNormSq_compositeLift_le`) and multiplying by the rational scaling factor $c_B = \prod p^{-\lfloor \mathrm{gain}(p) - \mathrm{err}_p \rfloor}$ (`D.invGainFactor`) cancels $+2\sum \mathrm{gain}(p)\log p$ cleanly, leaving $\exp(\mathrm{mainAmount} - m\cdot\mathrm{totalRemainder} + f a \log^4 b)$! | $\operatorname{span}_{\mathbb{C}}\big\{\varphi \in D.\mathrm{integralRamified} \mid \forall s, \sigma:\; \|\Theta_1(s\mathfrak{p}\varphi)\|_\sigma^2 \le \exp(\mathrm{mainAmount} - m\cdot\mathrm{totalRemainder} + f a \log^4 b)\big\} = \top$. | [`New/Reduction/ShortAndEnough.lean:93, 217, 254–286`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/ShortAndEnough.lean#L254-L286):<br>`def invGainFactor`, `lemma exists_lowerChain_poincare_eq`<br>`theorem span_short_integralRamified_eq_top` |
| **5. Controlled colength at each prime gives Theorem A (b).** At each prime $l$, `exists_err_gaugeLe_compositeLift` (`LocalDivisibility.lean:494`) provides an $\mathcal{O}_l$-submodule $S$ of colength $j \le \mathrm{err}_l \cdot \dim(\mathrm{SourceForm})$ on which every coprime-level twist's lift has $l$-adic valuation $\ge \mathrm{gain}(l) - \mathrm{err}_l$, where $\sum \mathrm{err}_l \log l \le f a \log^3 b$. Thus multiplying by $c_B$ lands $S$ inside the integral target lattice (`normalizedPoincare_mem_integralVectors`), and summing over $\#t$ translates gives the index bound. | For $y_i \in \bigcup_{s \in t} s\mathfrak{p}(D.\mathrm{integralRamified})$:<br>`D.targetLattice.IndexLe y (#t * dim(src) * (2 * f a log³ b))`. | [`New/Reduction/ShortAndEnough.lean:304–379`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/ShortAndEnough.lean#L304-L379):<br>`lemma normalizedPoincare_mem_integralVectors`<br>`lemma indexLe_of_mem_image_normalizedPoincare`<br>`theorem indexLe_normalizedPoincare` |

---

## 3. Why the prime sum appears with a minus sign

Look closely at lines 269–286 of `ShortAndEnough.lean`:
- The archimedean upper bound on the *unscaled* composite lift $\Theta_1(\mathrm{projectedPoincare}\,s\,\varphi)$ has log squared-norm bounded by
  $$\beta = D.\mathrm{mainAmount} - D.m \cdot D.\mathrm{totalRemainder} + 2 \sum_{p \in \mathrm{smallNonsplit}} D.\mathrm{gain}(p)\log p + D.\mathrm{errorUnit}.$$
- Why does $+2\sum \mathrm{gain}(p)\log p$ appear there? Because `D.mainAmount` is $m k \sum_\tau (s_\infty(\kappa(\tau)) - s_{\mathrm{fin}}(\kappa(\tau), \tau))$ (`ShortAndEnough.lean:247`) and `D.totalRemainder` is $\sum_{\tau \in \Phi_a} (s_{\mathrm{fin}}(a, \tau) - s_{\mathrm{main}})$ (`PrimeSums.lean:73`): adding back $2 \sum \mathrm{gain}(p)\log p$ restores the pure archimedean jet size $s_\infty$ (without subtracting the prime sums $s_{\mathrm{fin}}$).
- Then multiplying by `D.invGainFactor` ($c_B$) adds $2 \log c_B \approx -2 \sum \mathrm{gain}(p)\log p$ (`log_invGainFactor_le`, `ShortAndEnough.lean:127`), **cancelling the `+ 2 ∑ gain_p log p` term identically** and leaving the bare `- D.m * D.totalRemainder`!

> **`[Interpretation]`:** Think of a classical Diophantine proof (like Gelfond–Schnirelman's prime-number bound): you construct a nonzero integer polynomial $P(z)$ whose archimedean size is $e^{s_\infty}$, and then discover that $P$ is divisible by $\prod_{p \le x} p^{s_p}$. Dividing out that huge common factor keeps the polynomial integral while shrinking its archimedean size by $e^{-\sum s_p \log p}$. Here, the polynomial is an automorphic form on a definite unitary group, the derivatives are $m$-fold theta-lift Schur jets (`Count.lean`), and the divisibility $\sum \mathrm{gain}(p)\log p$ literally encodes the prime-counting sum $R_{q_0}(x)$!

---

## 4. Mathematics vs. Formal Bookkeeping

- **Mathematics:**
  - Higher-rank $p$-adic divisibility of Schur differential operators on theta series at inert/ramified primes via minor-product reduction and normal-form charges (`New/Derivatives/Divisibility/Count.lean:707, 800`).
  - Spanning of ramified source forms by short integral forms (`New/UpperBound/Size/ShortColumns.lean:981, 1002`).
  - The seesaw identity converting lower-chain lifts on Poincaré images into upper composite lifts (`ShortAndEnough.lean:217`), combined with dividing out `invGainFactor` so the gains cancel while colength stays $\le \sum \mathrm{err}_l \log l \le f a \log^3 b$ (`ShortAndEnough.lean:254, 373`).
- **Formal Bookkeeping:**
  - Absorbing the constant `seesawConst` into `scaledInclusion` (`ShortAndEnough.lean:170–174`) and tracking the factor $4^f$ when applying the ramifying operator $\prod_{w \mid \pi_N}(1 - z_w)$ (`ShortColumns.lean:965–974`).
  - Checking $\dim(\mathrm{SourceForm}) \le 2 \dim(\mathrm{ramifiedSourceForms})$ (`finrank_sourceForm_le_two_mul`, `ShortAndEnough.lean:290–296`) from $f/(N-1) \le b^{-8} \le 1/2$.
  - Absorbing $x^{99} + 4\,\mathrm{errorUnit} + 2b \le f a (\log b)^4$ via `D.le_of_hasLogBound` (`ShortAndEnough.lean:282`) and summing index bounds over translates via `TwistedLattice.indexLe_card_mul` (`ShortAndEnough.lean:378`).

---

*Previous:* [Lesson 2 — Two-Cutoff PNT Isolation](lesson_02_two_cutoff_pnt.md) | *Next:* [Lesson 4 — Theorem B: Enough Forms via Second Moment & Bessel Unfolding](lesson_04_theorem_b_spanning.md)

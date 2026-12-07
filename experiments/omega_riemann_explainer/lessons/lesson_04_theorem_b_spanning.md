# Lesson 4: Theorem B — Enough Forms via Second Moment & Bessel Unfolding

*Fourth lesson for a mathematician reading the November 2026 Lean 4 proof of the Riemann Hypothesis (`lsernau/grh-lean`, commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. Why Theorem A alone is not enough

In [Lesson 3](lesson_03_theorem_a_jets.md), Theorem A gave us short, low-index images $s\,\mathfrak{p}\,\varphi$ inside the target space `D.targetForms` (of dimension $d_T = D.\mathrm{targetDim}$).

However, a single translate $s\,\mathfrak{p}(\mathrm{src})$ has dimension at most $\dim(\mathrm{src}) \ll d_T$. To apply the global product-formula lower bound (Theorem C, [Lesson 5](lesson_05_theorem_c_twisted_lattice.md)), we need a **near-basis** of at least $(1 - 4/b^2)\,d_T$ linearly independent target forms—and we must achieve that using **very few** translates $t \subseteq \bar{G}$ (`D.chosenGL`), because Theorem A (b)'s index bound grows linearly with $\#t \cdot \dim(\mathrm{src})$!

Specifically, **Theorem B (`D.enough_forms`, `ShortAndEnough.lean:448`)** proves:
1. $d_T > 0$, and
2. There exists a finite subset $t \subseteq \bar{G}$ such that:
   $$\#t \cdot \dim(\mathrm{src}) \le 5\,d_T\,\log(1 + 2b^2) \qquad \text{and} \qquad \dim\!\left(\sum_{s \in t} \operatorname{im}(s\,\mathfrak{p})\right) \ge \left(1 - \frac{4}{b^2}\right) d_T.$$

Notice the two-sided miracle: $\#t \cdot \dim(\mathrm{src})$ exceeds $d_T$ by only a **logarithmic** factor $5\log(1 + 2b^2)$ (so the doubled index loss $20\log(1+2b^2)\cdot f a \log^3 b$ fits effortlessly inside $f a \log^5 b$), while the spanned subspace misses at most a $4/b^2$ fraction of the target!

---

## 2. How Theorem B works: Unfolding, second moment, Welch spreading, and greedy covering

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (commit `72fead102f663d5c7a407964a13dc0cf9d977207`) |
|---|---|---|
| **1. Positive-type bound on singular minors.** On the finite group $\bar{G} = \prod_{w \mid \pi_M} \mathrm{GL}_r(\mathbb{F}_w)$, a function $\Theta \ge 0$ of positive type ($\Theta(a^{-1}b) = \langle u_a, u_b \rangle$) controls how often $\det(A_1^\top \pi(s) A_0) = 0$ via additive characters and Cauchy–Schwarz (`card_mul_sum_det_eq_zero_le`). This suppresses degenerate off-diagonal terms in the unfolded Bessel period. | If stabilizers of $A_0 v$ and $A_1 v$ ($v \neq 0$) have $\Theta$-mass $\le Y$, then the locus $\det(A_1^\top \pi(s) A_0) = 0$ has $\Theta$-mass $\le (2\Theta(G) + q^{|m|+|n|/2} Y)/q$. | [`New/Spanning/SecondMoment/PositiveType.lean:1–30`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/PositiveType.lean#L1-L30):<br>`New.card_mul_sum_det_eq_zero_le` |
| **2. Near-isometry & second moment of the scaled Poincaré map.** Using Bessel-period unfolding, the projected scaled Poincaré map $e_0 P$ is almost an isometry from below in Hilbert–Schmidt norm (`IsNearIsometry` with error $\varepsilon_0 = (8b^2)^{-1}$), and the second moment $\sum_{s \in \bar{G}} \|P^* s P\|_{\mathrm{HS}}^2$ is within $(1 + 9/b^4)$ of the Cauchy–Schwarz lower bound! | `IsNearIsometry (e₀ ∘ P) (8 b²)⁻¹` and<br>$d_T \sum_{s \in \bar{G}} \|P^* s P\|_{\mathrm{HS}}^2 \le |\bar{G}|\,(1 + 9/b^4)\,D_X^2$. | [`New/Spanning/SecondMoment/SpanningTheorem.lean:257, 288, 307`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/SpanningTheorem.lean#L257-L309):<br>`theorem isNearIsometry_e₀_comp_scaledPoincare`<br>`lemma targetDim_mul_sum_hilbertSchmidtNorm_sq_le`<br>`lemma finrank_targetForms_ne_zero` |
| **3. Second moment implies spreading (`IsSpread`).** For a unitary representation $\rho$ of a finite group $\Gamma$ commuting with an orthogonal projection $e_0$, if $e_0 B$ is a near-isometry and the second moment $\sum_s \|B^* \rho(s) B\|_{\mathrm{HS}}^2$ is nearly minimal, then for *every* target subspace $F \subseteq T_0$ of relative dimension $\alpha = \dim F / d_T$, some translate $s \in \Gamma$ avoids $F$ efficiently: $\dim((e_0 s B)^{-1} F) \le ((1 + \alpha)/2 + \frac{3}{2}\varepsilon_0)\,D_X$. | `IsSpread D.goodPoincare (3 / 2 * (8 * D.b ^ 2)⁻¹)`:<br>$\forall F \subseteq \mathrm{targetForms},\; \exists s \in \bar{G}:$<br>$\dim(\mathrm{comap}(D.\mathrm{goodPoincare}\; s)\; F) \le \left(\frac{1+\alpha}{2} + \frac{3}{16 b^2}\right) D_X$. | [`New/Spanning/SecondMoment/FewTranslates.lean:40, 320`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean#L320-L390):<br>`def IsSpread`, `theorem isSpread_of_second_moment`<br>[`New/Spanning/SecondMoment/SpanningTheorem.lean:339`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/SpanningTheorem.lean#L339-L365):<br>`theorem isSpread_goodPoincare` |
| **4. Greedy covering fills $(1 - 2/b^2)\,d_T$ with logarithmic overhead.** Repeatedly pick the translate $s$ guaranteed by `IsSpread` for the subspace $F$ spanned so far: each step shrinks the remaining codimension $d_T - \dim F$ geometrically (analogous to Wolsey's submodular greedy cover). After $\#t \cdot D_X \le \frac{5}{2}(1 + \log(b^2/2))\,d_T \le 5 d_T \log(1 + 2b^2)$ steps, the uncovered fraction drops below $16\varepsilon_0 = 2/b^2$. | $\exists t \subseteq \bar{G}$ with $\#t \cdot D_X \le 5 d_T \log(1 + 2b^2)$ and<br>$\dim\!\left(\bigsqcup_{s \in t} \operatorname{im}(D.\mathrm{goodPoincare}\; s)\right) \ge (1 - 2/b^2)\,d_T$. | [`New/Spanning/SecondMoment/FewTranslates.lean:479`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean#L479-L520):<br>`theorem IsSpread.exists_few_le_finrank_iSup_range` |
| **5. Restrict to ramified source forms (`enough_forms`).** Passing from all source forms (`D.SourceForm`) to ramified source forms (`D.ramifiedSourceForms`) drops codimension by at most $\frac{f}{N-1} D_X \le b^{-8} D_X$ per translate. Across $\#t$ translates, the total loss is at most $b^{-8} \cdot 5 \log(1 + 2b^2)\,d_T \le (2/b^2)\,d_T$, leaving $(1 - 4/b^2)\,d_T$! | `theorem enough_forms`:<br>$0 < d_T \;\land\; \exists t \subseteq \bar{G}:\; \#t \cdot \dim(\mathrm{src}) \le 5 d_T \log(1 + 2b^2)$ and $\dim(\bigsqcup_{s \in t} \operatorname{im}(s\mathfrak{p})) \ge (1 - 4/b^2)\,d_T$. | [`New/Reduction/ShortAndEnough.lean:410–453`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/ShortAndEnough.lean#L410-L453):<br>`theorem exists_le_finrank_iSup_range_normalizedPoincare`<br>`theorem enough_forms` |

---

## 3. Why the second moment works

> **`[Interpretation]`:** Imagine shining a small flashlight (a subspace $\operatorname{im}(e_0 P)$ of dimension $D_X$) inside a huge dark room (the target space of dimension $d_T$), rotating the flashlight by elements $s$ of a finite symmetry group $\bar{G}$. Could all rotated beams accidentally get trapped inside a smaller corner $F \subsetneq T_0$? The **second moment** $\sum_{s \in \bar{G}} \|P^* s P\|_{\mathrm{HS}}^2$ measures the average squared overlap between two beams $P$ and $s P$. Because Bessel unfolding proves this average overlap is nearly as small as Cauchy–Schwarz allows (the Welch bound), the beams must be nearly *equidistributed* in all directions! Therefore, no matter which subspace $F$ you have already lit up, some beam $s P$ adds a fresh chunk of dimension proportional to the unlit fraction $1 - \alpha$, and a greedy loop lights up $1 - 4/b^2$ of the entire room in only $O(\frac{d_T}{D_X} \log b)$ moves.

---

## 4. Mathematics vs. Formal Bookkeeping

- **Mathematics:**
  - Positive-type singular-minor mass bound (`New/Spanning/SecondMoment/PositiveType.lean`).
  - Near-isometry and Welch-style second-moment bound for the unfolded Poincaré map (`SpanningTheorem.lean:257, 288`).
  - Hilbert–Schmidt spreading (`isSpread_of_second_moment`, `FewTranslates.lean:320`) and geometric-decay greedy covering (`IsSpread.exists_few_le_finrank_iSup_range`, `FewTranslates.lean:479`).
- **Formal Bookkeeping:**
  - Checking that nonzero scalar factors (`poincareScale`, `#Ḡ`, `invGainFactor`, `seesawConst`) do not change preimage or range dimensions (`comap_scaledPoincare_eq_comap_goodPoincare` at `SpanningTheorem.lean:314`, `range_normalizedPoincare` at `ShortAndEnough.lean:386`).
  - Bounding $\frac{5}{2}(1 + \log(b^2/2)) \le 5 \log(1 + 2b^2)$ (`five_halves_mul_one_add_log_le`, `ShortAndEnough.lean:393`) and absorbing the ramification codimension loss $b^{-8} \cdot 5 \log(1 + 2b^2) \le 2/b^2$ (`ShortAndEnough.lean:429`).

---

*Previous:* [Lesson 3 — Theorem A: Short Integral Forms & Theta-Jet Divisibility](lesson_03_theorem_a_jets.md) | *Next:* [Lesson 5 — Theorem C: Integral Forms Are Long via Prime-by-Prime Twists & Adelic Product Formula](lesson_05_theorem_c_twisted_lattice.md)

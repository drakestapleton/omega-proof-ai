# Lesson 5: Theorem C — Integral Forms Are Long via Prime-by-Prime Twists & Adelic Product Formula

*Fifth lesson for a mathematician reading the November 2026 Lean 4 proof of the Riemann Hypothesis (`lsernau/grh-lean`, commit `72fead102f663d5c7a407964a13dc0cf9d977207`, readable edition `grh/`).*

> **Pinned Lean 4 Verification Scope:** `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: [broken-explanation symmetry control H-FALSE-01; static-denylist blocks exists_mul_exp_le bypass on H-REC-05; Lean kernel rejects incomplete tactic proofs on H-REC-01..05; Challenge.lean unproved stub]`.

---

## 1. The lower bound that closes the trap

From [Lesson 3](lesson_03_theorem_a_jets.md) (Theorem A) and [Lesson 4](lesson_04_theorem_b_spanning.md) (Theorem B), we now hold a linearly independent family $y_1, \dots, y_n$ of $n \ge (1 - 4/b^2)\,d_T$ target forms whose untwisted $m$-fold theta lifts $\Theta_1(y_i)$ have:
- **Upper-bounded covolume** $c \le n\big(\mathrm{mainAmount} - m\cdot\mathrm{totalRemainder} + f a \log^4 b\big)$ (via Hadamard's inequality `TwistedLattice.covolumeLe_of_normSqAt_le`), and
- **Upper-bounded logarithmic index** $\delta \le 10\,d_T \log(1 + 2b^2) \cdot f a \log^3 b$.

To cancel `mainAmount` and trap `m * totalRemainder`, we need the matching **lower bound** — **Theorem C (`D.integral_forms_long`, `New/Determinant/Twist/LongForms.lean:214`)**:
$$d_T \cdot \big(D.\mathrm{mainAmount} - 3 f a (\log b)^4\big) \le c + 2\delta.$$

Why must any near-basis of integral target forms have such a huge archimedean covolume? Because of the **global adelic product formula** applied to the Gram determinant $\mathrm{Gram}(1) = \det\langle \Theta_1(v_i), \Theta_1(v_j) \rangle$ — **twisted separately at every single prime $\ell$**!

---

## 2. How Theorem C works: Prime-by-prime twisting, Selmer bounds, and the product formula

If you tried to apply the product formula directly to the untwisted Gram determinant $\mathrm{Gram}(1) = \det(\Theta_1^* \Theta_1) \cdot \det\langle v_i, v_j \rangle$, congruences between automorphic forms modulo a prime $\ell$ could create large $\ell$-adic denominators in the projection to theta lifts, destroying the lower bound!

The breakthrough of Theorem C is **choosing a fresh $m$-fold twist $\xi_\iota = \theta(\iota)$ for every prime $\ell$ and every embedding $\iota : \mathbb{C} \simeq \overline{\mathbb{Q}}_\ell$**, so that at $\iota$ the twisted lift $\Theta_{\xi_\iota}$ has *almost no congruences* (short Selmer groups), while the exact algebraic identity
$$\mathrm{Gram}(1) = \big(\|\gamma(\xi_\iota)\|^2\big)^{n'} \mathrm{Gram}(\xi_\iota) \cdot \big(\|\gamma(\xi_\iota)\|^{-2}\big)^{n'} \cdot \frac{Z(1)}{Z(\xi_\iota)}$$
links $\mathrm{Gram}(1)$ at every prime $\iota$ back to $\mathrm{Gram}(\xi_\iota)$!

| Plain-English Explanation | Precise Mathematical Statement | Exact Pinned Lean 4 Source (commit `72fead102f663d5c7a407964a13dc0cf9d977207`) |
|---|---|---|
| **1. Abstract twisted-lattice product formula.** Let $L$ be a twisted lattice on $V$ with injective lifts $\Theta_\xi$ and volume $Z(\xi) = \det(\Theta_\xi^* \Theta_\xi)$. Complete $y_1, \dots, y_n$ to a basis of $V$ with $n'$ auxiliary vectors $z_1, \dots, z_{n'}$ scaled by $\gamma(\xi)$ to be integral at allowed twists $\xi_\iota$, with archimedean norm $\le e^{b_{\mathrm{short}}}$. Factor $\mathrm{Gram}(1)$ into three pieces at every $\iota$: the $\iota$-integral twisted Gram determinant (height $\le 2\delta$), $|\gamma(\xi_\iota)|^{-2n'}$ (height $\le n' b_{\mathrm{denom}}$), and $Z(1)/Z(\xi_\iota)$ (height $\le b_{\mathrm{volume}}$). Since $\mathrm{Gram}(1) \neq 0$, the product formula (`HeightLe.neg_le_of_norm_map_le`) forces the archimedean bound plus the total height to be $\ge 0$! | $0 \le c + 2\delta + n'(b_{\mathrm{short}} + b_{\mathrm{denom}}) + b_{\mathrm{volume}}$,<br>proved from<br>$\mathrm{Gram}(1) = \|\gamma(\xi_\iota)\|^{2n'} \mathrm{Gram}(\xi_\iota) \cdot \|\gamma(\xi_\iota)\|^{-2n'} \cdot \dfrac{Z(1)}{Z(\xi_\iota)}$. | [`New/Reduction/Lattices/TwistedLattice.lean:450–509`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/TwistedLattice.lean#L450-L509):<br>`lemma heightLe_pow_mul_det_gram`<br>`theorem covolume_add_index_nonneg` |
| **2. Auxiliary forms complete $y$ to a basis.** Construct a spanning set of auxiliary target forms (`IsAuxiliaryForm`) whose lifts $\gamma(\vartheta)\,\Theta_\vartheta z$ are integral at all coprime primes and whose untwisted conjugates have squared norm $\le \exp(2 x_1^2 b^2)$. Because $n' = d_T - n \le \frac{4}{b^2} d_T$, the completion cost $n'(2 x_1^2 b^2 + b)$ is at most $d_T \cdot b \ll d_T \cdot f a \log^4 b$! | $\exists e \in \mathbb{Z},\; \gamma : D.\mathrm{MFoldTwist} \to \mathbb{C}$ with $\gamma(1) = 1$ and $\operatorname{span}_{\mathbb{C}}\{y \mid D.\mathrm{IsAuxiliaryForm}\; \gamma\; y\} = \top$;<br>$n'(2 x_1^2 b^2 + b) \le d_T \cdot b$. | [`New/Determinant/Twist/LongForms.lean:43, 59, 249`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Determinant/Twist/LongForms.lean#L43-L65):<br>`structure IsAuxiliaryForm`<br>`theorem exists_span_isAuxiliaryForm_eq_top` |
| **3. Prime-by-prime twists with short Selmer groups.** For each prime $\ell$ and $\iota : \mathbb{C} \simeq \overline{\mathbb{Q}}_\ell$, apply the Selmer twisting theorem (`exists_mFoldTwist_selmerLengthLe_inv_ratio_le`) to the finitely many $\ell$-adic Galois representations attached to eigensystems of good forms (`IsMainSummand`). This produces an $m$-fold twist $\tau = \theta(\iota)$ of modulus coprime to $\ell$ whose first $m$ powers simultaneously have small inverse Hecke ratios (height $\le x_1$) and short Selmer groups—hence controlled projection denominators (`HasDenominatorsLe`)! | $\exists \theta : \mathrm{PrimePadicIso} \to D.\mathrm{MFoldTwist}$ such that `D.IsRegularFamily θ`: $\ell \perp \mathrm{Nm}\,Q(\theta(\iota))$, inverse Hecke ratios have height $\le x_1$, and projection denominators sum over $\ell$ within `D.denominatorBudget`. | [`New/Congruences/FitTwistsExist.lean:475, 517`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Congruences/FitTwistsExist.lean#L475-L535):<br>`lemma New.Selmer.exists_mFoldTwist_hasDenominatorsLe`<br>`lemma New.exists_isRegularFamily` |
| **4. Volume ratio height `Z(1) / Z(ξ_ι)` produces `- D.mainAmount`.** Factor $Z(1)/Z(\xi_\iota)$ into a scalar (norm power + $m^2 t$ inverse Hecke ratios, height $\le b$) times the product over $1 \le j \le m$ of the single-lift determinant ratios $Z_j(1)/Z_j(\xi_\iota)$. Adding the $m$ single-lift height bounds (`f a log⁴ b / m - k · directionAmount`) yields $b_{\mathrm{volume}} = d_T(b + f a \log^4 b - D.\mathrm{mainAmount})$! | `HeightLe (d_T * (b + f a log⁴ b - D.mainAmount))` for $\iota \mapsto Z(1) / Z(\theta(\iota))$, where $D.\mathrm{mainAmount} = m k \, D.\mathrm{directionAmount}$. | [`New/Determinant/Twist/LongForms.lean:186–210`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Determinant/Twist/LongForms.lean#L186-L210):<br>`lemma heightLe_chainDeterminant_one_div` |
| **5. Assemble Theorem C (`integral_forms_long`).** Plug the completed basis $(y, z)$, the regular family $\theta$, the scalar height $\le b$, and the volume height into `TwistedLattice.covolume_add_index_nonneg`. Absorbing the two $d_T \cdot b$ terms into $d_T \cdot f a \log^4 b$ gives $d_T(\mathrm{mainAmount} - 3 f a \log^4 b) \le c + 2\delta$! | For linearly independent $y : \mathrm{Fin}\,n \to D.\mathrm{targetForms}$ with $n \ge (1 - 4/b^2)\,d_T$, index $\le \delta$, and covolume $\le c$:<br>$d_T(D.\mathrm{mainAmount} - 3 f a \log^4 b) \le c + 2\delta$. | [`New/Determinant/Twist/LongForms.lean:214–255`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Determinant/Twist/LongForms.lean#L214-L255):<br>`theorem integral_forms_long` |

---

## 3. Closing the loop: How Theorems A + B + C prove `star_inequality`

Now return to [`New/Reduction/MainInequality.lean:87–156`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/MainInequality.lean#L87-L156):
- **Upper bound (Theorems A + B):** $c \le n(\mathrm{mainAmount} - m\cdot\mathrm{totalRemainder} + f a \log^4 b)$ and $2\delta \le 20\log(1+2b^2)\cdot d_T \cdot f a \log^3 b$.
- **Lower bound (Theorem C):** $d_T(\mathrm{mainAmount} - 3 f a \log^4 b) \le c + 2\delta$.
- Since $n \le d_T$ and $\mathrm{mainAmount} \ge 0$, the gigantic leading term $d_T \cdot \mathrm{mainAmount}$ **cancels identically**, leaving
  $$n \cdot (D.m \cdot D.\mathrm{totalRemainder}) \le d_T \cdot \big(4 f a \log^4 b + 20\log(1+2b^2) f a \log^3 b\big).$$
- Dividing by $n \ge d_T / 2$ yields `D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5` — which feeds [Lesson 2](lesson_02_two_cutoff_pnt.md) (Two-Cutoff PNT Isolation) and [Lesson 1](../lesson_01_off_line_zero.md) (Landau's nonnegativity trap) to kill every off-line zero!

> **`[Interpretation]`:** The product formula says a nonzero algebraic integer cannot be small at every place at once. Here, the single Gram determinant $\mathrm{Gram}(1)$ has *no* single untwisted prime-by-prime integrality bound—so Theorem C uses a different "lens" (twist $\xi_\iota$) at every prime $\ell$, chosen via Galois/Selmer twisting so that $\ell$-adic congruences vanish at $\ell$. Each lens introduces a clean conversion factor $Z(1)/Z(\xi_\iota)$ whose negative height contributes $-d_T\cdot\mathrm{mainAmount}$. That forces the archimedean covolume $c + 2\delta$ to stay $\ge d_T\cdot\mathrm{mainAmount}$, which collides head-on with Theorem A's $-m\cdot\mathrm{totalRemainder}$ compression!

---

## 4. Mathematics vs. Formal Bookkeeping

- **Mathematics:**
  - The twisted-lattice product formula (`TwistedLattice.covolume_add_index_nonneg`, `TwistedLattice.lean:477`), factoring $\mathrm{Gram}(1)$ at each prime $\iota$ through a prime-specific twist $\xi_\iota$.
  - Existence of a regular family of $m$-fold twists via Selmer-rank reduction on $\ell$-adic Galois representations (`New.exists_isRegularFamily`, `FitTwistsExist.lean:517`).
  - Factoring $Z(1)/Z(\xi_\iota)$ into $m$ single-lift determinant ratios whose negative heights sum to $-d_T \cdot D.\mathrm{mainAmount}$ (`heightLe_chainDeterminant_one_div`, `LongForms.lean:186`).
- **Formal Bookkeeping:**
  - Extending `y` to a basis of `D.targetForms` from the spanning set of auxiliary forms (`exists_extend_basis_of_span_eq_top`, `LongForms.lean:221`).
  - Using both $\iota$ and its complex conjugate $\bar\iota$ in `heightLe_pow_mul_det_gram` (`TwistedLattice.lean:462`) so the Hermitian Gram matrix stays integral on both sides without depending on the twist.
  - Absorbing $2 m^2 t x_1 \le b$ and $d_T b \le d_T f a \log^4 b$ via `D.le_of_hasLogBound` (`LongForms.lean:231, 252`).

---

*Previous:* [Lesson 4 — Theorem B: Enough Forms via Second Moment & Bessel Unfolding](lesson_04_theorem_b_spanning.md) | *Roadmap:* [Complete 5-Lesson Reading Index](INDEX.md)

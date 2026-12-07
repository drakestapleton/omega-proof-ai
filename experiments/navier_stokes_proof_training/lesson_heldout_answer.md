# Answer & Full Derivation for the Held-Out Reader Question

*(Separated from [lesson_navier_stokes_blowup.md](lesson_navier_stokes_blowup.md) so the reader can attempt the question first.)*

---

## Change A: Pushing the Anisotropy Exponent to $h = 1/4$

1. **Quantitative effect on core kinetic energy:**
   With $\ell_r \asymp \tau^{1/2}$, $\ell_z \asymp \tau^{1/2 - h}$, and $|u_\theta|, |u_z| \asymp \tau^{-1/2 - h}$, the core volume and core kinetic energy scale as:
   $$\mathrm{Vol} \asymp \ell_r^2 \ell_z \asymp \tau^{3/2 - h}, \qquad |u|^2 \asymp \tau^{-1 - 2h}, \qquad E_{\mathrm{core}}(\tau) \asymp \tau^{(3/2 - h) - (1 + 2h)} = \tau^{1/2 - 3h}.$$
   Plugging in $h = 1/4$ gives:
   $$\frac{1}{2} - 3\left(\frac{1}{4}\right) = \frac{1}{2} - \frac{3}{4} = -\frac{1}{4} < 0 \implies E_{\mathrm{core}}(\tau) \asymp \tau^{-1/4} \longrightarrow +\infty \quad (\tau \downarrow 0).$$
   (Kernel-checked in `lean/MechanismOracle.lean`: `neg_ctrl_ns_large_h_breaks_core_energy`.)

2. **Which exact proof obligation fails first:**
   - The threshold for finite core energy is $1/2 - 3h > 0 \iff h < 1/6$ (and the paper’s full analytic construction requires the much tighter bound $0 < h < 1/100$, certified in Lean as `NavierStokes.LocalAngularGrowth.selected_exponent_small`, `NavierStokes/LocalAngularGrowth.lean:230`).
   - With $h = 1/4$, the core energy diverges as $\tau^{-1/4} \to \infty$, violating the uniform finite kinetic energy requirement `CandidateProperties.energy_bounded` (`UniformFiniteEnergy (Ico 0 1) u`) needed for Theorem 1.1 and Clay alternative (C) — and therefore also contradicting Lemma 10.4’s bound $\|u(t)\|_2 \le F(1) < \infty$, which means no smooth compactly supported force $f \in C_c^\infty$ can sustain this $h = 1/4$ flow!

3. **Does this prove no blowup exists?**
   **No.** It proves only that **this specific self-similar ansatz with $h = 1/4$ cannot produce a finite-energy blowup driven by a smooth compact force**. Theorem 1.1 remains true (witnessed by $0 < h < 1/100$)!

---

## Change B: Dropping $v_s > 2$ from Lemma 4.5’s Admissible Stress Cone

1. **Quantitative effect on wave amplitudes:**
   In **Lemma 4.5** (Paper eq. (4.22), p. 31; Lean `NavierStokes/ConeAlgebra.lean:57,69`, `coneBound_gt_two`, `true_cone_iff`), the admissible stress cone requires:
   $$v_s > 2, \qquad P_c > v_s, \qquad (v_s - 2) J_c^2 < 2(P_c - v_s)^2.$$
   Physically, $v_s$ measures the local background shear strength relative to viscous damping. In **Proposition 7.5** (pp. 82–83), the two wave families have covariance columns $H_\sigma = h_\sigma(-A_c N - \sigma u_* K + e_\sigma)$, and the squared amplitudes satisfy:
   $$h_+ y_+ = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} - \frac{T_K}{u_*}\right), \qquad h_- y_- = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} + \frac{T_K}{u_*}\right).$$
   If $v_s \le 2$, viscous damping prevents the pulses from achieving the required amplification/cone opening: the target stress $T_{0,*}$ falls outside the strict interior of the positive cone spanned by $H_+, H_-$, so solving $H y = T_{0,*}$ yields $y_+ \le 0$ or $y_- \le 0$. Because real wave amplitudes require taking square roots $a_\sigma = \sqrt{y_\sigma}$ (eq. (7.24)), **no real-valued wave amplitudes exist** (or the square root loses smoothness at the shell edge where $y_\sigma$ hits zero; see `neg_ctrl_ns_cone_boundary_loses_positivity` in `lean/MechanismOracle.lean`).

2. **Which exact proof obligation fails first:**
   **Proposition 7.5** (eqs. (7.24)–(7.25), p. 82; Lean `NavierStokes/ConeAlgebra.lean` / `ActualPrimaryCovariance.lean`) fails at the positive-coefficient decomposition step $y = H^{-1} T_{0,*} > 0$, preventing construction of smooth real leading amplitudes $a_\pm = \sqrt{y_\pm}$ and hence blocking cancellation of the singular background stress $-\nabla \cdot T_{\mathrm{phys}}$.

3. **Does this prove no blowup exists?**
   **No.** Dropping $v_s > 2$ breaks *this two-family viscous pulse cancellation mechanism* for that profile; it does not prove global regularity for Navier–Stokes!

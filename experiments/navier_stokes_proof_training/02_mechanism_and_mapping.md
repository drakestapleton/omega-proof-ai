# Reconstructing the Mechanism of OpenAI’s Navier–Stokes Proof & Paper-to-Lean Map

**Pinned sources:**
- Paper: *Finite time blowup for Navier–Stokes*, OpenAI (September 8, 2026, 166 pp.), `https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf` (SHA-256 `0e779481c4da40bd28d1e642e1d8ca57447d129610df28dfa5a11e9af8ae228f`)
- Formalization: `https://github.com/openai/NavierStokesAndEuler`, pinned commit `f9e8bc5b38b6e212696e8a30e3e91517af887bbd` (`leanprover/lean4:v4.34.0-rc2`)
- Separate unforced Euler result (kept strictly separate): `euler.pdf` (57 pp., SHA-256 `a0c234518e6c489e16996805023eb2e75c00b7c03455f7a3a5be2c124954bfdd`), `Euler/Solution.lean` (`Euler.euler_breakdown_R3`, `Euler.exists_compact_smooth_euler_singularity`).

---

## 1. The Governing Equation and the Force as Momentum Residual

In the authors’ conventions (Paper eq. (1.1), p. 1; Lean `ComparatorChallenges/NavierStokes.lean` and `NavierStokes/R3/ProblemStatement.lean`), the 3D incompressible Navier–Stokes system at viscosity $\nu > 0$ is:

$$\partial_t u + (u \cdot \nabla)u - \nu \Delta u + \nabla p = f, \qquad \nabla \cdot u = 0, \qquad u(\cdot, 0) = 0. \tag{1.1}$$

Solving for the external force $f$ in terms of velocity $u$, pressure $p$, and viscosity $\nu$ defines the **momentum residual operator** (Paper eq. (3.1) at $\nu = 1$, p. 6; eq. (10.5), p. 118; Lean `NavierStokesR3.ProblemStatement.navierStokesResidual`):

$$f(x,t) = R_\nu(u, p)(x,t) := \partial_t u(x,t) + \bigl(u(x,t) \cdot \nabla\bigr) u(x,t) - \nu \Delta u(x,t) + \nabla p(x,t). \tag{3.1 / 10.5}$$

**Viscosity rescaling** (Paper Section 3, p. 7; eqs. (10.22)–(10.23); Lean `NavierStokes/R3/ViscosityScaling.lean`, `scaledVelocity`, `scaledPressure`, `candidate_at_viscosity`):
Any solution $(u, p, f)$ at viscosity $\nu = 1$ yields a solution at arbitrary $\nu > 0$ with the **same singular time $t = 1$** via:

$$u_\nu(x, t) = \sqrt{\nu}\, u\!\left(\frac{x}{\sqrt{\nu}}, t\right), \qquad p_\nu(x, t) = \nu\, p\!\left(\frac{x}{\sqrt{\nu}}, t\right), \qquad f_\nu(x, t) = \sqrt{\nu}\, f\!\left(\frac{x}{\sqrt{\nu}}, t\right).$$

The entire local construction therefore works at $\nu = 1$ with residual $R(u, p) := \partial_t u + (u\cdot\nabla)u - \Delta u + \nabla p$, and rescales once at the end.

---

## 2. One Complete Causal Chain from Constructed Flow to Singularity

1. **Anisotropic self-similar inner core** (Sections 2.1, 3.1, 4; Theorem 4.6, eqs. (3.2), (4.1), (4.3)):
   With remaining time $\tau = 1 - t$, small fixed exponent $0 < h < 1/100$, $A = \frac{1}{2} + h$, $D = \frac{1}{2} - h$, and cylindrical coordinates $(r, \theta, z)$, introduce similarity variables
   $$z = q^D \eta, \qquad \tau = q(1 - \eta^2), \qquad X = \frac{r^2}{2q} \qquad (q > 0,\; -1 < \eta < 1). \tag{3.2}$$
   The leading axisymmetric velocity $(u^{(0)}, p^{(0)})$ has $u_\theta^{(0)} = q^{-A} E(X,\eta)$, $u_z^{(0)} = q^{-A} U(X,\eta)$, $r u_r^{(0)} = V_0(X,\eta)$, $p^{(0)} = q^{-2A}\Pi(X,\eta)$ (eq. (4.3)). It is smooth for $t < 1$, exactly divergence-free, vanishes in its residual near the axis and in the outer heat region, and leaves a tangential residual supported strictly in a cylindrical annulus $X_a < X < X_b$ whose integrated stress $T_0$ lies in the strict interior of the **admissible stress cone** (Lemma 4.5, eq. (4.22): $v_s > 2$, $P_c > v_s$, $(v_s - 2)J_c^2 < 2(P_c - v_s)^2$).
2. **Every-order axisymmetric background** (Section 5; Proposition 5.5, eq. (5.41)):
   Higher-order powers of $q^{2h}$ (ratio of axial to radial diffusion $\ell_r^2/\ell_z^2 = q^{2h}$) are summed via Borel cutoffs on vector potentials $A_n = (S_n/r)e_\theta$ to produce a smooth axisymmetric background $(u_B, p_B)$ with $\nabla \cdot u_B = 0$ whose residual is the negative cylindrical divergence of an annular stress $T_{\mathrm{phys}}$ plus a **flat** remainder $E_B = O(q^\infty)$:
   $$R(u_B, p_B) = -\bigl(\partial_r + \tfrac{2}{r}\bigr) T_{\mathrm{phys},\theta}\, e_\theta - \bigl(\partial_r + \tfrac{1}{r}\bigr) T_{\mathrm{phys},z}\, e_z + E_B. \tag{5.41}$$
3. **Two-family oscillatory pulse cancellation** (Sections 6–7; Lemma 7.4, Proposition 7.5, Lemma 7.7, eqs. (7.24)–(7.28)):
   High-frequency divergence-free wave packets (realized via curls $w = \nabla \times A_{\mathrm{wave}}$) are arranged on an auxiliary torus $Y \in \mathbb{T}^2$ in two families $\sigma \in \{+, -\}$ with disjoint rectangles. Background shear initially amplifies each pulse and tilts its wavevector so radial wavelength shortens until viscous damping overtakes amplification (Gaussian envelope $P(v)$, eq. (7.16)). Choosing positive squared amplitudes $y = H^{-1} T_{0,*}$ ($a_\sigma = \sqrt{y_\sigma}$) produces an averaged quadratic Reynolds-stress flux $C(W_0) = \varepsilon H y = \varepsilon T_{0,*}$ (eq. (7.26)) whose divergence cancels the leading singular annular stress $-\nabla \cdot T_{\mathrm{phys}}$.
4. **Iterative 4-step residual improvement** (Sections 8–9; Propositions 7.6, 9.5, 9.6, eqs. (7.34), (9.8), (9.18)):
   At stage $j$, adding divergence-free $(\delta u_j, \delta p_j)$ changes the residual by $R(u^{[j+1]}, p^{[j+1]}) = R(u^{[j]}, p^{[j]}) + L_{u^{[j]}}(\delta u_j, \delta p_j) + \nabla\cdot(\delta u_j \otimes \delta u_j)$. Four operations — (i) inhomogeneous wave-amplitude ODEs for nonzero angular modes (Prop 7.2), (ii) signed amplitude increments $\delta a$ using the **bilinear cross-covariance** $B(W_0, L\Sigma) = \varepsilon H(2a \odot \delta a) = \Sigma$ (Prop 7.6, eq. (7.34)), (iii) fast auxiliary-time mean inversion (eq. (8.20)), and (iv) five radial-moment repair equations (eq. (8.25)) — strictly increase the residual decay exponent by $\sigma_{j+1} = \sigma_j + \frac{1}{10}$ (starting from $\sigma_0 = \frac{1}{5}$).
5. **Borel summation & exact heat exterior** (Section 9.5; Proposition 9.9, Theorem 3.1, eqs. (3.3)–(3.6), (9.20)):
   Summing the stage potentials with shrinking cutoffs $\chi(a_j q)$ gives $(u_{\mathrm{loc}}, p_{\mathrm{loc}})$ with $u_{\mathrm{loc}} = \mathrm{curl}\, A + B e_\theta$, **all-order flatness** $|\partial_x^\alpha \partial_t^b R(u_{\mathrm{loc}}, p_{\mathrm{loc}})| \le C_{\alpha,b,N,X_1} q^N$ (eq. (3.4)), exact radial swirl heat flow $K(r,\tau) = r^{-1-2h}H_{\mathrm{ext}}(\tau/r^2)$ with zero residual for $X \ge X_{\mathrm{ext}}$ (eq. (3.5)), and preserved inner swirl blowup (eq. (3.6)).
6. **Spatial & temporal localization and $C^\infty$ force extension** (Section 10.1–10.2; Proposition 10.1, Lemmas 10.2–10.3, eqs. (10.4)–(10.8)):
   Multiplying $(A, B, p_{\mathrm{loc}})$ by $c(x,t) = \chi_x(x)\chi_t(t)$ (compact support $K$, zero on $[0, 1-\tau_0]$, equal to $1$ near $(0,1)$) and taking $u = \mathrm{curl}(cA) + c B e_\theta$, $p = c p_{\mathrm{loc}}$ keeps $\nabla\cdot u = 0$, $u(\cdot, 0) = 0$, and compact support in $K$. Defining $f = R(u,p)$ for $t < 1$, all derivatives $\partial_x^\alpha \partial_t^j f$ converge uniformly as $t \uparrow 1$ to compatible limits $\partial_x^\alpha F_j$ with $\partial_x^\alpha F_j(0) = 0$ (Lemma 10.2), so Whitney/Borel extension yields $f \in C_c^\infty(\mathbb{R}^3 \times (0, \infty); \mathbb{R}^3)$ (Lemma 10.3).
7. **Uniform finite kinetic energy, uniqueness comparison, and breakdown contradiction** (Section 10.3–10.4; Lemmas 10.4–10.5, Theorem 1.1, Corollary 10.6):
   Lemma 10.4 bounds $\|u(t)\|_2^2 + 2\nu\int_0^t \|\nabla u\|_2^2\,ds \le (\int_0^t \|f\|_2\,ds)^2 \le F(1)^2 < \infty$. Lemma 10.5 proves any global smooth finite-energy solution $(v, P)$ for the same $(u_0=0, f)$ must coincide with $u$ on every $[0, T]$ ($T < 1$). Because $\limsup_{t\uparrow 1}\|u(t)\|_\infty = \infty$, $v$ cannot be smooth at $t = 1$ — contradiction! Rescaling gives all $\nu > 0$ (Clay C), and parabolic compression into $[-1/4, 1/4]^3$ followed by $\mathbb{Z}^3$-periodization gives the torus theorem (Corollary 10.6, Clay D).

---

## 3. Three Decisive Questions Answered from Verified Sources

### 3.1 What grows?
- **Quantity**: The azimuthal velocity $u_\theta$ (and axial velocity $u_z$) of the leading axisymmetric core, specifically evaluated along the inward-shrinking equatorial circle $z = 0$, $r(\tau) = \sqrt{2 X_{\mathrm{in}} \tau}$ for a fixed $X_{\mathrm{in}} \in (0, X_a)$ where $e_0 = E_0(X_{\mathrm{in}}, 0) > 0$ (Paper Theorem 3.1(iv), eq. (3.6), p. 16; Section 9.5 Step 5, p. 116):
  $$u_\theta\!\left(\sqrt{2 X_{\mathrm{in}}\tau},\, 0,\, 0,\, 1 - \tau\right) = \tau^{-A}\bigl(e_0 + O(\tau^{2h})\bigr) \longrightarrow +\infty \quad (\tau = 1 - t \downarrow 0), \qquad A = \tfrac{1}{2} + h > \tfrac{1}{2}.$$
- **Why it is untouched by all corrections**: Every oscillatory wave and mean correction is supported strictly inside the outer annulus $X_a \le X \le X_b$ (and localized cutoffs equal $1$ near $(0, 1)$). Therefore, on the inner core ray $X = X_{\mathrm{in}} < X_a$, the full completed solution equals the slow background identically (Lean `NavierStokes.LocalAngularGrowth.rawVelocity_eq_base`, `localized_eq_raw`, `selectedVelocity_angularGrowth`, `selected_candidate_one_with_angular_growth`, `NavierStokes/LocalAngularGrowth.lean:30,60,217,238`).
- **How growth rules out a global smooth solution**: Any global smooth finite-energy solution $(v, P)$ on $\mathbb{R}^3 \times [0, \infty)$ with the same $(u_0 = 0, f)$ must be bounded on the compact spacetime box $K \times [0, 1]$. By Lemma 10.5 (`NavierStokesR3.CandidateProperties.no_global_solution_one`, `NavierStokes/R3/CandidateBreakdown.lean:43`), $v = u$ on $\mathbb{R}^3 \times [0, T]$ for every $T < 1$. Hence $\sup_{K \times [0, 1)} |v| \ge \limsup_{t \uparrow 1}\|u(t)\|_{L^\infty} = \infty$, contradicting continuity of $v$ on $K \times [0, 1]$.

### 3.2 What shrinks?
- **Anisotropic shrinking geometry** (Paper Section 2.1, p. 4; Section 3.1, p. 8):
  $$\ell_r \asymp \tau^{1/2}, \qquad \ell_z \asymp \tau^{1/2 - h}, \qquad \frac{\ell_r}{\ell_z} \asymp \tau^h \to 0, \qquad \mathrm{Vol}(\text{core}) \asymp \ell_r^2 \ell_z \asymp \tau^{3/2 - h}.$$
  Because $u_\theta, u_z \asymp \tau^{-1/2-h}$ while the core volume shrinks as $\tau^{3/2-h}$, the core kinetic energy scales as:
  $$E_{\mathrm{core}}(\tau) \asymp |u|^2 \cdot \mathrm{Vol} \asymp \tau^{-1-2h} \cdot \tau^{3/2 - h} = \tau^{1/2 - 3h} \longrightarrow 0 \qquad \text{since } 0 < h < \frac{1}{100} < \frac{1}{6}.$$
- **Worked numerical scaling example** (computed for $h = 1/200 = 0.005$, so $A = 0.505$, $D = 0.495$, volume exponent $3/2 - h = 1.495$, energy exponent $1/2 - 3h = 0.485$):

| Remaining time $\tau = 1 - t$ | Radius $\ell_r = \tau^{1/2}$ | Height $\ell_z = \tau^{0.495}$ | Aspect $\ell_r/\ell_z = \tau^{0.005}$ | Core volume $\tau^{1.495}$ | Peak speed $\tau^{-0.505}$ | Core energy $\tau^{0.485}$ |
|---:|---:|---:|---:|---:|---:|---:|
| $10^{-2}$ | $1.000 \times 10^{-1}$ | $1.023 \times 10^{-1}$ | $0.9772$ | $1.023 \times 10^{-3}$ | $1.023 \times 10^{1}$ | $1.072 \times 10^{-1}$ |
| $10^{-4}$ | $1.000 \times 10^{-2}$ | $1.047 \times 10^{-2}$ | $0.9550$ | $1.047 \times 10^{-6}$ | $1.047 \times 10^{2}$ | $1.148 \times 10^{-2}$ |
| $10^{-6}$ | $1.000 \times 10^{-3}$ | $1.072 \times 10^{-3}$ | $0.9333$ | $1.072 \times 10^{-9}$ | $1.072 \times 10^{3}$ | $1.230 \times 10^{-3}$ |
| $10^{-8}$ | $1.000 \times 10^{-4}$ | $1.096 \times 10^{-4}$ | $0.9120$ | $1.096 \times 10^{-12}$ | $1.096 \times 10^{4}$ | $1.318 \times 10^{-4}$ |
| $10^{-12}$ | $1.000 \times 10^{-6}$ | $1.148 \times 10^{-6}$ | $0.8710$ | $1.148 \times 10^{-18}$ | $1.148 \times 10^{6}$ | $1.514 \times 10^{-6}$ |

  As $\tau$ shrinks by $10^{10}$, the local peak speed explodes by $> 10^5\times$ while the core's kinetic energy drops by $\sim 70{,}000\times$!
- **Which estimate the ACTUAL proof uses (Route Divergence #1)**:
  The formal proof does **NOT** prove $\sup_{0 \le t < 1}\|u(t)\|_2 < \infty$ by integrating the self-similar core profile! Instead, **Lemma 10.4** (Paper p. 121, eq. (10.14); Lean `NavierStokesR3.CompactEnergy.integrated_energy_balance`, `SharpEnergyBound.sqrt_energy_le_integral`, `SharpEnergyBound.energy_le_integral_sq`, `IntegratedDissipation.candidate_energy_estimates`) exploits that on every $[0, T]$ ($T < 1$), $(u, p)$ are smooth and compactly supported in $K$ with $u(\cdot, 0) = 0$. Pairing the PDE with $u$ and integrating by parts cancels advection and pressure identically, giving:
  $$\frac{1}{2}\frac{d}{dt}\|u(t)\|_2^2 + \nu \|\nabla u(t)\|_2^2 = \langle f(t), u(t)\rangle. \tag{10.14}$$
  Dropping $\nu \|\nabla u\|_2^2 \ge 0$, dividing by $(\|u(t)\|_2^2 + \delta^2)^{1/2}$, applying Cauchy–Schwarz, and sending $\delta \downarrow 0$ gives $\|u(t)\|_2 \le F(t) := \int_0^t \|f(s)\|_2\,ds$. Reinserting into (10.14) gives:
  $$\|u(t)\|_2^2 + 2\nu \int_0^t \|\nabla u(s)\|_2^2\,ds \le F(t)^2 \le F(1)^2 < \infty \qquad \forall\, t \in [0, 1).$$
  Thus uniform finite kinetic energy and finite total dissipation follow directly from $f \in C_c^\infty$ and $u(\cdot, 0) = 0$.

### 3.3 What cancels, and why derivative estimates (not magnitude bounds) establish smoothness?
1. **Terms BEFORE cancellation** (Proposition 5.5, eq. (5.41), p. 58):
   The axisymmetric background $(u_B, p_B)$ has a singular momentum residual supported in the annulus $X_a \le X \le X_b$:
   $$R(u_B, p_B) = -\bigl(\partial_r + \tfrac{2}{r}\bigr) T_{\mathrm{phys},\theta}\, e_\theta - \bigl(\partial_r + \tfrac{1}{r}\bigr) T_{\mathrm{phys},z}\, e_z + E_B,$$
   where $T_{\mathrm{phys}} = q^{-A-1/2} T_0 + \dots \asymp q^{-1-h}$, so its cylindrical divergence blows up like $q^{-3/2-h} \to \infty$ as $q \downarrow 0$. (Note the exact cylindrical geometry factors: $\partial_r + \mathbf{2}/r$ for the $r\theta$ angular-momentum flux vs $\partial_r + \mathbf{1}/r$ for the $rz$ axial-momentum flux.)
2. **Terms AFTER leading cancellation** (Proposition 7.5, eqs. (7.24)–(7.28), pp. 82–83):
   Adding the two disjoint oscillatory wave families $W_0 = \sqrt{\varepsilon}\sum_{\sigma=\pm} a_\sigma b_\sigma$ with $a_\sigma = \sqrt{y_\sigma}$, $y = H^{-1} T_{0,*}$ generates an averaged quadratic Reynolds-stress divergence $+\nabla \cdot \langle w \otimes w\rangle$ via $(w \cdot \nabla)w = \nabla\cdot(w \otimes w)$. Using the exact angular average $\langle \cos^2(k\Phi_\sigma)\rangle = \frac{1}{2}$ (eq. (7.27)), the two covariance columns satisfy $H_\sigma = h_\sigma(-A_c N - \sigma u_* K + e_\sigma)$ (eq. (7.28)), and solving $H y = T_{0,*}$ gives positive squared amplitudes:
   $$h_+ y_+ = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} - \frac{T_K}{u_*}\right), \qquad h_- y_- = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} + \frac{T_K}{u_*}\right), \qquad C(W_0) = \varepsilon H y = \varepsilon T_{0,*}. \tag{7.26}$$
   Consequently $-\nabla \cdot T_{\mathrm{phys}} + \nabla \cdot \langle w \otimes w\rangle$ cancels identically at leading order!
3. **Terms AFTER iterative subleading cancellation** (Proposition 7.6, eq. (7.34), p. 85; Proposition 9.6, eqs. (9.8), (9.18), pp. 106–113):
   Every stage-$j$ stress residual $\Sigma$ is canceled by a **signed** amplitude increment $\delta a$ using the fixed leading amplitudes $a = (a_+, a_-)^T$ via the **exact factor-of-2 bilinear cross-covariance**:
   $$B(W_0, L\Sigma) = \varepsilon H(2a \odot \delta a) = \varepsilon H d_\Sigma = \Sigma, \tag{7.34}$$
   pushing the quadratic self-interaction $C(\eta_\beta L\Sigma) \in M_{2\alpha-1}$ to higher order in $\varepsilon = Q^h$. Combined with inhomogeneous wave solving (Prop 7.2), fast-time mean inversion (eq. (8.20)), and 5-equation radial moment repair (eq. (8.25)), each cycle improves the residual exponent strictly:
   $$\sigma_0 = \tfrac{1}{5}, \qquad \sigma_{j+1} = \sigma_j + \tfrac{1}{10}.$$
4. **Exterior exact cancellation** (Theorem 3.1(iii), eq. (3.5), p. 15; `NavierStokes/LocalPaperHeat.lean`):
   For $X \ge X_{\mathrm{ext}}$, $A = 0$, $B = K(r, \tau) = r^{-1-2h} H_{\mathrm{ext}}(\tau/r^2)$ solves $-\partial_\tau K = \partial_r^2 K + r^{-1}\partial_r K - r^{-2} K$ with centrifugal pressure $p = -\int_r^\infty K(\rho,\tau)^2/\rho\,d\rho$, so $R(u,p) \equiv 0$ identically!
5. **Why magnitude bounds alone fail & which derivative estimates establish $C^\infty$ smoothness**:
   A bound $|f(x,t)| \le C$ alone does **not** prevent jump discontinuities, cusps, or exploding derivatives as $t \uparrow 1$. To prove $f \in C_c^\infty(\mathbb{R}^3 \times (0, \infty); \mathbb{R}^3)$, the proof establishes **four layers of derivative control**:
   - **All-order flatness near $(0, 1)$** (Theorem 3.1(iii), eq. (3.4), p. 15; Proposition 9.9, eq. (9.20), p. 115):
     $$|\partial_x^\alpha \partial_t^b R(u_{\mathrm{loc}}, p_{\mathrm{loc}})| \le C_{\alpha, b, N, X_1}\, q^N \qquad \forall\, \alpha, b, N,\; 0 \le X \le X_1.$$
     Each Cartesian derivative loses a fixed power $q^{-K_m}$ (with $\ell_m = 2A + (m+1)(1+3h/2)$ in Lemma 9.8, p. 114), which is overcome because $h\sigma_j - K_m \to +\infty$ as $j \to \infty$ before Borel cutoff summation!
   - **Uniform one-sided jet bounds on cutoff transitions where $q \ge c > 0$** (Theorem 3.1(ii), p. 15; Lemma 10.2, p. 119): every derivative $\partial_x^\alpha \partial_t^j (A, B e_\theta, p_{\mathrm{loc}})$ is uniformly bounded up to $\tau = 0$, making each derivative uniformly Cauchy via the fundamental theorem of calculus.
   - **Uniform exterior heat derivative bounds where $r \ge r_- > 0, q \to 0$** (Lemma 10.2, eq. (10.8), p. 119):
     $$|\partial_\tau^j K(r, \tau)| \le C_j r^{-1-2h-2j}, \qquad \left|\partial_\tau^j \frac{K(\rho, \tau)^2}{\rho}\right| \le C_j \rho^{-3-4h-2j}.$$
   - **Compatible uniform limits & smooth extension past $t = 1$** (Lemmas 10.2–10.3, eq. (10.6); Lean `CandidateFromLimits.tracedResidual_smooth`): $\lim_{t\uparrow 1} \partial_x^\alpha \partial_t^j f(x,t) = \partial_x^\alpha F_j(x)$ uniformly on $\mathbb{R}^3$ with $\partial_x^\alpha F_j(0) = 0$, supplying the Whitney/Borel extension to $t > 1$ with compact time support.

---

## 4. Decisive-Step Paper-to-Lean Mapping & Route Divergences

| # | Decisive Proof Step | Paper Reference | Lean File & Declaration (commit `f9e8bc5b`) | Match Class | Route Notes / Divergence |
|---|---|---|---|---|---|
| 1 | Clay (C) whole-space breakdown statement | Thm 1.1, p. 1 | `NavierStokes/ComparatorSolution.lean:16` `NavierStokes.Comparator.navier_stokes_breakdown_R3` | **exact** | Matches Formal Conjectures Comparator spec verbatim |
| 2 | Clay (D) periodic torus breakdown statement | Cor 10.6, p. 1 & 125 | `NavierStokes/ComparatorSolution.lean:23` `NavierStokes.Comparator.navier_stokes_breakdown_periodic` | **exact** | Matches Comparator spec incl. 1-periodic pressure errata |
| 3 | Full Theorem 1.1 (compact support, rest, energy, dissipation) | Thm 1.1 & Lem 10.4, pp. 1, 121 | `NavierStokes/R3/Theorem.lean:26,46,66` `NavierStokesR3.theorem_1_1_with_initial_rest`, `theorem_1_1`, `theorem_1_1_with_dissipation` | **exact** | Bundles rest on $\|t\| \le 3/8$ + integrated dissipation |
| 4 | Viscosity rescaling $\nu = 1 \to \forall \nu > 0$ | Sec 3 p. 7; (10.22)–(10.23) | `NavierStokes/R3/ViscosityScaling.lean:163,167,172` `scaledVelocity`, `scaledPressure`, `candidate_at_viscosity` | **exact** | Exact $\sqrt{\nu}$ spatial & velocity scaling |
| 5 | Similarity coordinates $(X, \eta, q)$ & $q - z^2 q^{2h} = \tau$ | Sec 3.1 (3.2), Sec 4.1 (4.1) | `NavierStokes/SimilarityCoordinates.lean:124,129` `coordinateQ`, `coordinateQ_spec` | **exact** | Unique positive root `existsUnique_positive_solution` |
| 6 | Leading tangential residual as cylindrical stress divergence | Prop 4.2, (4.11) | `NavierStokes/ZerothStressIdentity.lean:44,59,71,76` `leading_angular_coefficient`, `leading_axial_coefficient`, `weightedTheta`, `weightedAxial` | **exact** | Encodes $r^2 T_{r\theta}$ and $r T_{rz}$ regular primitives |
| 7 | Admissible stress cone ($v_s > 2$, $P_c > v_s$, $(v_s-2)J_c^2 < 2(P_c-v_s)^2$) | Lem 4.5, (4.20)–(4.22) | `NavierStokes/ConeAlgebra.lean:57,69` `coneBound_gt_two`, `true_cone_iff` | **exact** | Algebraic equivalence for viscous wave cone |
| 8 | Every-order Borel background $(u_B, p_B)$ & annular stress | Prop 5.5, (5.41) | `NavierStokes/SlowBorelBase.lean`, `NavierStokes/ActualBaseResidual.lean:931` `errorState_common` | **indirect through another lemma** | Assembled via `FinalSlowBase` + `ActualBaseResidual` |
| 9 | Two-family oscillatory pulse covariance cancellation $C(W_0) = \varepsilon T_{0,*}$ | Prop 7.5, (7.24)–(7.28) | `NavierStokes/ActualPrimaryCovariance.lean:58,551` `pair_diagonal_common`, `tangentSum_eq_viewSum` | **indirect through another lemma** | Factored across `PulseCone`, `Covariance`, `ActualPrimaryCovariance` |
| 10 | Factor-of-2 bilinear cross-covariance $B(W_0, L\Sigma) = \varepsilon H(2a\odot\delta a) = \Sigma$ | Prop 7.6, (7.32)–(7.34) | `NavierStokes/SignedCovariance.lean:28,31,62` `increment`, `increment_eq_inverse`, `cross_reconstruct` | **exact** | Direct linear inverse on fixed leading amplitudes |
| 11 | Exact divergence-free curls $w = \nabla \times A_{\mathrm{wave}}$ | Lem 7.7, (7.38) | `NavierStokes/LocalizedCurlRealization.lean:97,106` `native_realizes_curl`, `native_divergence_zero` | **exact** | Exact curl potential with smooth zero germs |
| 12 | 4-operation correction cycle & $\sigma_{j+1} = \sigma_j + 1/10$ | Prop 9.5–9.6, (9.8), (9.18) | `NavierStokes/ActualCycleResidualBounds.lean:1176,1190` `initial_invariant`, `finite_residual_rates` | **indirect through another lemma** | Uses `ActualIterationLedger` fixed-loss ledger |
| 13 | All-order residual flatness $|\partial_x^\alpha \partial_t^b R| \le C q^N$ | Thm 3.1(iii), Prop 9.9, (3.4), (9.20) | `NavierStokes/LocalResidualFlatness.lean:21,113` `AllResidualJetRates`, `selected_schedule` | **exact** | Closes all-order jet flatness on common schedule |
| 14 | Exterior radial swirl heat equation & zero residual | Thm 3.1(iii), (3.5), (10.8) | `NavierStokes/LocalPaperHeat.lean:40` `Properties.exterior_heat_equation`; `LocalPaperTheorem.lean:100` `selected_exterior_residual_zero` | **exact** | Exact radial swirl heat flow for $X \ge X_{\mathrm{ext}}$ |
| 15 | Inner core swirl blowup $u_\theta \asymp \tau^{-1/2-h}$ | Thm 3.1(iv), (3.6) | `NavierStokes/BaseAngularGrowth.lean:87` `normalized_swirl_estimate`; `LocalAngularGrowth.lean:30,217,238` `rawVelocity_eq_base`, `selected_candidate_one_with_angular_growth` | **exact** | Explicitly certifies $0 < h < 1/100$ (`selected_exponent_small`) |
| 16 | Smooth extension of force across $t = 1$ | Prop 10.1, Lem 10.2–10.3, (10.4)–(10.6) | `NavierStokes/CandidateFromLimits.lean:47,57` `tracedResidual_smooth`, `tracedResidual_boundary_jets`; `R3/ActualCandidate.lean:143` | **indirect through another lemma** | **Divergence #3**: formal `ftaylorSeries` jet extension via `SpacetimeEndpoint.contDiffOn_joint_extension` |
| 17 | Uniform kinetic energy & finite total dissipation | Sec 2.1 scaling vs Lem 10.4 (10.14) | `NavierStokes/R3/IntegratedDissipation.lean:27,73,279` `integrated_energy_balance`, `candidate_energy_estimates`; `SharpEnergyBound.lean:20,56` | **exact** (to Lem 10.4) / **diverges** (from Sec 2.1 scaling) | **Divergence #1**: PDE energy balance via $f \in C_c^\infty$, not spatial profile integration |
| 18 | Whole-space uniqueness / comparison against any global smooth finite-energy competitor | Lem 10.5, (10.15)–(10.19) | `NavierStokes/R3/RieszHeatRepresentation.lean:46` `integral_heatSecondSymbol`; `WholeSpaceComparisonClosure.lean:32`; `R3/CandidateBreakdown.lean:43` | **indirect through another lemma** | **Divergence #2**: constructive heat-semigroup Riesz integral replaces $H^{-3}$ Fourier distributions |
| 19 | Periodic torus corollary via parabolic compression | Cor 10.6, p. 125 | `NavierStokes/R3/ParabolicScaling.lean:95` `compressedCandidate`; `PeriodicPaperTheorem.lean:92,155` `of_compact_candidate`, `periodic_corollary` | **exact** | Compresses support into $[-1/4, 1/4]^3$ preserving singular time $t = 1$ |
| 20 | Separate unforced Euler blowup (distinct problem!) | `euler.pdf` Thm 1.1 | `Euler/Solution.lean:33,43` `Euler.euler_breakdown_R3`, `Euler.exists_compact_smooth_euler_singularity` | **exact** (separate result) | Nonzero compact $u_0$, $f = 0$, $\nu = 0$; NOT forced Navier–Stokes |

### Summary of the Three Paper-vs-Lean Route Divergences
1. **Kinetic energy bound (Physical Scaling vs Energy Identity)**: Section 2.1 explains finite energy physically via anisotropic volume shrinkage ($\mathrm{vol} \asymp \tau^{3/2-h}$, $|u|^2 \cdot \mathrm{vol} \asymp \tau^{1/2-3h} \to 0$). Both Paper Lemma 10.4 and Lean (`IntegratedDissipation` + `SharpEnergyBound`) instead integrate the PDE against $u$ on $[0, T]$ to obtain $\|u(t)\|_2 \le \int_0^t \|f(s)\|_2\,ds \le F(1) < \infty$ directly from $f \in C_c^\infty$ and $u_0 = 0$.
2. **Pressure recovery in whole-space comparison (Distributions vs Heat Semigroup)**: Paper Lemma 10.5 represents $\pi_* = \sum R_i R_j g_{ij}$ in $H^{-s}(\mathbb{R}^3)$ ($s > 3/2$) and uses $\Delta H_a = 0$ in $H^{-3}$ plus Calderón–Zygmund $L^p$ commutator bounds. Lean (`RieszHeatRepresentation.lean`, `HeatKernel*.lean`) avoids tempered distribution theory by writing the double Riesz symbol as the explicit positive-time heat-semigroup integral $\int_0^\infty (-4\pi^2 \xi_i \xi_j e^{-4\pi^2 \|\xi\|^2 s})\,ds = -\xi_i \xi_j / \|\xi\|^2$ (`integral_heatSecondSymbol`) and bounding the commutator via heat kernels.
3. **Terminal-time smooth extension & periodic lifting**: Lean formalizes Lemma 10.2–10.3 via formal Taylor-series jet recurrences (`ftaylorSeries` + `TendstoLocallyUniformly` in `CandidateFromLimits.tracedResidual_smooth`), and proves Corollary 10.6 by explicitly compressing the compact whole-space candidate into $[-1/4, 1/4]^3$ with an affine parabolic clock (`ParabolicScaling.compressedCandidate`) before lattice summation (`PeriodicPaper.of_compact_candidate`).

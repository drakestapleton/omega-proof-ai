# How speed can blow up while energy stays finite and the force stays smooth

*A self-contained guide to OpenAI’s September 8, 2026 forced 3D Navier–Stokes blowup proof (`openai/NavierStokesAndEuler`, commit `f9e8bc5b`, Lean 4.34.0-rc2).*

---

## 1. The Puzzle in Plain English

Suppose a 3D incompressible fluid starts completely at rest ($u(\cdot, 0) = 0$) with positive viscosity $\nu > 0$, and you push it with a **smooth, compactly supported external force** $f \in C_c^\infty(\mathbb{R}^3 \times (0, \infty); \mathbb{R}^3)$. Two everyday intuitions immediately pull against a finite-time blowup:

1. **“If the total kinetic energy stays finite, the speed must stay bounded.”**
2. **“If the speed explodes to infinity at $t = 1$, surely the push $f$ needed to drive it must also explode or develop a sharp kink at $t = 1$.”**

Both intuitions are **false**, and OpenAI’s proof builds an explicit counterexample establishing **Clay alternatives (C)** (whole space $\mathbb{R}^3$) and **(D)** (periodic torus $\mathbb{R}^3/\mathbb{Z}^3$) for every $\nu > 0$ — while leaving unforced Navier–Stokes ($f \equiv 0$, Clay A/B) open, and keeping the separate unforced Euler blowup (`Euler/Solution.lean`, $\nu = 0$, $u_0 \neq 0$) completely distinct.

The key conceptual flip is **reverse-engineering the equation**: for any smooth divergence-free flow $(u, p)$ on $t < 1$, we can *define* the external force to be the momentum residual (Paper eqs. (1.1), (3.1), (10.5)):

$$f(x, t) = R_\nu(u, p)(x, t) := \partial_t u + (u \cdot \nabla)u - \nu \Delta u + \nabla p, \qquad \nabla \cdot u = 0.$$

The hard part is not making $u$ blow up — it is designing $(u, p)$ so that **even though individual terms in $R_\nu(u, p)$ diverge as $t \uparrow 1$, they cancel so completely that $f$ and every one of its space-time derivatives extend smoothly across $t = 1$!**

---

## 2. Annotated Diagram of the Shrinking Region

Write $\tau = 1 - t$ for the time remaining before the singularity, and fix a tiny anisotropy exponent $0 < h < 1/100$ (with $A = \frac{1}{2} + h$ and $D = \frac{1}{2} - h$). As $\tau \downarrow 0$, the flow organizes into three nested concentric regions around the vertical axis $r = 0$:

![Annotated diagram of the shrinking core, pulse annulus, and exterior heat region](figures/shrinking_core_annulus.svg)

```text
  z (vertical axis, r = 0)
  ^
  |      +-------------------------------------------------------+
  |      |  EXTERIOR HEAT REGION  (X >= X_ext)                   |
  |      |  u = K(r,tau) e_theta,  K = r^(-1-2h) H_ext(tau/r^2)  |
  |      |  Solves radial swirl heat eq => Residual R(u,p) == 0  |
  |      |     +-------------------------------------------+     |
  |      |     |  PULSE ANNULUS  (X_a <= X <= X_b)         |     |
  |      |     |  Two wave families (sigma = +1, -1)       |     |
  |      |     |  Averaged <w (x) w> cancels -div T_phys   |     |
  |      |     |     +-------------------------------+     |     |
  |      |     |     |  INNER CORE  (0 <= X < X_a)   |     |     |
  |      |     |     |  l_r ~ tau^(1/2)              |     |     |
  |      |     |     |  l_z ~ tau^(1/2 - h)          |     |     |
  +------+-----+-----+----------*--------------------+-----+-----+--> r
  z = 0                         ^
                         Blowup ray: r = sqrt(2 X_in tau), z = 0
                         All wave/mean corrections == 0 here!
                         u_theta = tau^(-1/2 - h) (e_0 + O(tau^(2h))) -> +inf
```

- **Inner core ($0 \le X < X_a$):** Fluid spirals inward and exits axially. Its radius $\ell_r \asymp \tau^{1/2}$ shrinks **faster** than its height $\ell_z \asymp \tau^{1/2 - h}$ ($\ell_r / \ell_z \asymp \tau^h \to 0$), forming an increasingly slender spinning column. All oscillatory and mean corrections vanish identically here (`NavierStokes/LocalAngularGrowth.lean:30`, `rawVelocity_eq_base`), so the azimuthal speed blows up cleanly along $r = \sqrt{2 X_{\mathrm{in}} \tau}, z = 0$ (`Theorem 3.1(iv)`, eq. (3.6)).
- **Pulse annulus ($X_a \le X \le X_b$):** Joining the spinning core to the quiet exterior leaves a singular background stress divergence $-\nabla \cdot T_{\mathrm{phys}}$. Two families of high-frequency divergence-free wave packets ($\sigma = \pm 1$) live strictly inside this annulus; shear amplifies them and tilts their wavevectors until viscosity damps them smoothly to zero.
- **Exterior heat region ($X \ge X_{\mathrm{ext}}$):** Purely azimuthal swirl $K(r, \tau) e_\theta$ solves the exact radial swirl heat equation with centrifugal pressure, making its momentum residual **identically zero** (`NavierStokes/LocalPaperHeat.lean:40`, `exterior_heat_equation`).

---

## 3. Worked Estimate: Why Speed Can Blow Up While Kinetic Energy Stays Finite

### Route A — Physical Scaling Intuition (Paper Section 2.1, p. 4)
Take $h = 1/200 = 0.005$ (strictly inside $0 < h < 1/100$). Then:
- Radial width $\ell_r = \tau^{1/2}$, axial height $\ell_z = \tau^{1/2 - h} = \tau^{0.495}$, so core volume $\mathrm{Vol} \asymp \ell_r^2 \ell_z = \tau^{3/2 - h} = \tau^{1.495}$.
- Characteristic swirl and axial speed $|u_\theta|, |u_z| \asymp \tau^{-1/2 - h} = \tau^{-0.505}$, so $|u|^2 \asymp \tau^{-1 - 2h} = \tau^{-1.010}$.
- Multiplying squared speed by shrinking volume gives the core kinetic energy:
  $$E_{\mathrm{core}}(\tau) \asymp |u|^2 \cdot \mathrm{Vol} \asymp \tau^{-1 - 2h} \cdot \tau^{3/2 - h} = \tau^{1/2 - 3h} = \tau^{0.485} \longrightarrow 0 \quad (\tau \downarrow 0).$$

| $\tau = 1 - t$ | $\ell_r = \tau^{0.5}$ | $\ell_z = \tau^{0.495}$ | Core Volume $\tau^{1.495}$ | Peak Speed $\tau^{-0.505}$ | Core Energy $\tau^{0.485}$ |
|---:|---:|---:|---:|---:|---:|
| $10^{-2}$ | $1.00 \times 10^{-1}$ | $1.02 \times 10^{-1}$ | $1.02 \times 10^{-3}$ | $1.02 \times 10^{1}$ | $1.07 \times 10^{-1}$ |
| $10^{-4}$ | $1.00 \times 10^{-2}$ | $1.05 \times 10^{-2}$ | $1.05 \times 10^{-6}$ | $1.05 \times 10^{2}$ | $1.15 \times 10^{-2}$ |
| $10^{-8}$ | $1.00 \times 10^{-4}$ | $1.10 \times 10^{-4}$ | $1.10 \times 10^{-12}$ | $1.10 \times 10^{4}$ | $1.32 \times 10^{-4}$ |
| $10^{-12}$ | $1.00 \times 10^{-6}$ | $1.15 \times 10^{-6}$ | $1.15 \times 10^{-18}$ | $1.15 \times 10^{6}$ | $1.51 \times 10^{-6}$ |

In 3D, **$L^2$ does not control $L^\infty$**: concentrating a diverging peak inside a region shrinking faster than $|u|^{-2}$ drives the peak to $+\infty$ while the core energy vanishes!

### Route B — The Actual Formal Proof’s Estimate (Paper Lemma 10.4, p. 121; Lean `NavierStokes/R3/IntegratedDissipation.lean`)
Surprisingly, the formal proof does **not** establish $\sup_{0 \le t < 1}\|u(t)\|_2 < \infty$ by integrating the self-similar profile! Instead, once localization (`Prop 10.1`) gives smooth $(u, p)$ with fixed compact support $K$ on $[0, T]$ ($T < 1$), $u(\cdot, 0) = 0$, and smooth compact force $f \in C_c^\infty(\mathbb{R}^3 \times (0, \infty))$, testing the Navier–Stokes equation against $u$ cancels $(u\cdot\nabla)u$ and $\nabla p$ by integration by parts (`NavierStokesR3.CompactEnergy.integrated_energy_balance`, `NavierStokes/R3/IntegratedDissipation.lean:27`):

$$\frac{1}{2}\frac{d}{dt}\|u(t)\|_2^2 + \nu \|\nabla u(t)\|_2^2 = \langle f(t), u(t)\rangle. \tag{10.14}$$

Discarding $\nu\|\nabla u\|_2^2 \ge 0$ and applying Cauchy–Schwarz (`NavierStokesR3.SharpEnergyBound.sqrt_energy_le_integral`, `energy_le_integral_sq`) yields:

$$\|u(t)\|_2 \le F(t) := \int_0^t \|f(s)\|_2\,ds \le F(1) < \infty, \qquad \|u(t)\|_2^2 + 2\nu \int_0^t \|\nabla u(s)\|_2^2\,ds \le F(1)^2 \quad \forall\, t \in [0, 1).$$

Thus uniform finite kinetic energy AND finite total dissipation follow immediately from $f \in C_c^\infty$ and $u(\cdot, 0) = 0$!

---

## 4. One Cancellation Traced to Verified Source

### Step A: Before cancellation — the singular background residual
By **Proposition 5.5, eq. (5.41)** (p. 58; Lean `NavierStokes/ZerothStressIdentity.lean:44,59,71,76` and `NavierStokes/ActualBaseResidual.lean:931`), the Borel-summed axisymmetric background $(u_B, p_B)$ has momentum residual:

$$R(u_B, p_B) = -\bigl(\partial_r + \tfrac{2}{r}\bigr) T_{\mathrm{phys},\theta}\, e_\theta - \bigl(\partial_r + \tfrac{1}{r}\bigr) T_{\mathrm{phys},z}\, e_z + E_B, \tag{5.41}$$

where $T_{\mathrm{phys}} \asymp q^{-1-h}$ is supported in $X_a \le X \le X_b$ and $E_B = O(q^\infty)$ is flat. Notice the exact cylindrical geometry factors: **`2/r`** on $T_{\mathrm{phys},\theta}$ vs **`1/r`** on $T_{\mathrm{phys},z}$. Taken alone, $-\nabla \cdot T_{\mathrm{phys}}$ diverges like $q^{-3/2-h} \to \infty$ as $q \downarrow 0$.

### Step B: Leading cancellation via two oscillatory pulse families
By **Proposition 7.5, eqs. (7.24)–(7.28)** (pp. 82–83; Lean `NavierStokes/ActualPrimaryCovariance.lean:58`), we add two disjoint divergence-free wave families $W_0 = \sqrt{\varepsilon}\sum_{\sigma=\pm} a_\sigma b_\sigma$ with $a_\sigma = \sqrt{y_\sigma}$ (exact curls via **Lemma 7.7**, `LocalizedCurlRealization.native_divergence_zero`). Using the angular average $\langle \cos^2(k\Phi_\sigma)\rangle = \frac{1}{2}$ (eq. (7.27)), the nonlinear advection term $\nabla \cdot (w \otimes w)$ produces an averaged Reynolds stress $C(W_0) = \varepsilon H y$ with columns $H_\sigma = h_\sigma(-A_c N - \sigma u_* K + e_\sigma)$ (eq. (7.28)). Solving $H y = T_{0,*}$ gives positive squared amplitudes:

$$h_+ y_+ = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} - \frac{T_K}{u_*}\right) > 0, \qquad h_- y_- = \tfrac{1}{2}\!\left(-\frac{T_N}{A_c} + \frac{T_K}{u_*}\right) > 0 \implies C(W_0) = \varepsilon T_{0,*}, \tag{7.26}$$

guaranteed strictly positive by the **admissible stress cone** (**Lemma 4.5**, eq. (4.22); Lean `NavierStokes/ConeAlgebra.lean:57,69`): $v_s > 2$, $P_c > v_s$, and $(v_s - 2)J_c^2 < 2(P_c - v_s)^2$. The averaged Reynolds stress divergence $+\nabla \cdot \langle w \otimes w\rangle$ cancels $-\nabla \cdot T_{\mathrm{phys}}$ identically at leading order!

### Step C: Iterative subleading cancellation & all-order derivative flatness
Because nonlinear interactions create smaller errors at every stage, **Proposition 7.6, eq. (7.34)** (p. 85; Lean `NavierStokes/SignedCovariance.lean:62`, `cross_reconstruct`) cancels any stage-$j$ stress residual $\Sigma$ (of either sign!) via a signed amplitude increment $\delta a$ using the **exact factor of 2** from $(a + \delta a)^2 - a^2 = 2a\delta a + (\delta a)^2$:

$$B(W_0, L\Sigma) = \varepsilon H(2a \odot \delta a) = \varepsilon H d_\Sigma = \Sigma. \tag{7.34}$$

Each 4-operation cycle (**Proposition 9.6**, eqs. (9.8), (9.18); Lean `ActualCycleResidualBounds.finite_residual_rates`) advances the decay exponent by $\sigma_{j+1} = \sigma_j + \frac{1}{10}$. Summing the stage potentials with shrinking cutoffs (**Proposition 9.9**, eq. (9.20); Lean `LocalResidualFlatness.selected_schedule`) yields **all-order Cartesian flatness**:

$$|\partial_x^\alpha \partial_t^b R(u_{\mathrm{loc}}, p_{\mathrm{loc}})| \le C_{\alpha, b, N, X_1}\, q^N \qquad \forall\, \alpha, b, N. \tag{3.4}$$

Why is a magnitude bound $|f| \le C$ never enough? Because each Cartesian derivative loses a power $q^{-K_m}$ ($K_m = 2A + (m+1)(1+3h/2)$); only pushing $h\sigma_j - K_m \to +\infty$ across infinitely many cycles guarantees that **every** space-time derivative of $f$ vanishes at $(0, 1)$ and extends smoothly past $t = 1$ (`CandidateFromLimits.tracedResidual_smooth`).

---

## 5. Three Plausible Traps — and Exactly Where Each Fails

1. **“Finite kinetic energy implies bounded speed.”** Fails because in $\mathbb{R}^3$, $L^2 \not\subset L^\infty$: our worked table shows $|u| \asymp \tau^{-0.505} \to \infty$ while $E_{\mathrm{core}} \asymp \tau^{0.485} \to 0$.
2. **“Set $f \equiv 0$ and the same construction works.”** Fails at TWO places: locally, the Borel flat remainder $E_B$ and cutoff localization terms $(\partial_t c - \Delta c)u_{\mathrm{loc}} + p_{\mathrm{loc}}\nabla c$ are nonzero and only absorbed by setting $f := R(u,p)$; globally, with $u_0 = 0$ and $f = 0$, Lemma 10.4 gives $\|u(t)\|_2 \le \int_0^t \|f\|_2\,ds = 0 \implies u \equiv 0$ (`NavierStokesR3.force_nonzero_of_no_global_solution`).
3. **“If I change the factor `2` in $2a \odot \delta a$ to `1` (or `2/r` to `1/r`), the cancellation breaks, so no blowup exists.”** The first half is true (changing one coefficient leaves an uncanceled $q^{-3/2-h}$ error or stalls $\sigma_{j+1} = \sigma_j + 1/10$), but the second half is a **logical fallacy**: breaking *this construction* refutes only the modified ansatz, **not** the existence of a blowup solution!

---

## 6. Held-Out Question for the Reader (Try It First!)

> **Question:** Suppose we keep $u_0 = 0$ and the same anisotropic scaling $\ell_r \asymp \tau^{1/2}$, $\ell_z \asymp \tau^{1/2-h}$, $|u_\theta|, |u_z| \asymp \tau^{-1/2-h}$, and make **two separate hypothesis changes**:
> 1. **(Change A)** We push the anisotropy exponent from $0 < h < 1/100$ up to $h = 1/4$.
> 2. **(Change B)** We keep $h = 1/200$, but we drop the requirement $v_s > 2$ from Lemma 4.5’s admissible stress cone.
>
> For each change, predict:
> - (i) What happens quantitatively to the core kinetic energy (for A) and to the wave amplitudes $a_\pm = \sqrt{y_\pm}$ (for B)?
> - (ii) Which exact proof obligation fails first?
> - (iii) Does that failure prove that no finite-time blowup exists under the changed hypothesis?

*(When you are ready to check your work, see the separate derivation in [lesson_heldout_answer.md](lesson_heldout_answer.md).)*

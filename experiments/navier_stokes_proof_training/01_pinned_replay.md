# Part 1: Pinned Sources, Independent Lean 4 Replay, and Plain-English Translation

## 1. Pinned Upstream Artifacts

| Artifact | URL / Location | Pin / SHA-256 | Size / Scope | HTTP Status |
|---|---|---|---|---|
| OpenAI Announcement | `https://openai.com/index/navier-stokes-solution/` | Release date: 2026-09-08 | Primary announcement | `200` |
| Navier–Stokes Paper | `https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf` | `0e779481c4da40bd28d1e642e1d8ca57447d129610df28dfa5a11e9af8ae228f` | `2,959,204` bytes, `166` pages | `200` |
| Separate Unforced Euler Paper | `https://cdn.openai.com/pdf/315b36cd-ec98-4023-8342-93345194ece1/euler.pdf` | `a0c234518e6c489e16996805023eb2e75c00b7c03455f7a3a5be2c124954bfdd` | `535,142` bytes, `57` pages | `200` |
| Lean 4 Repository | `https://github.com/openai/NavierStokesAndEuler` | HEAD `f9e8bc5b38b6e212696e8a30e3e91517af887bbd` (2026-09-10T13:40:53Z) | `817` `NavierStokes/` + `1,839` `Euler/` + `5` `ComparatorChallenges/` files | `200` |
| Initial Release Commit | `https://github.com/openai/NavierStokesAndEuler` | `8937a8f4cbc7abaab5e9e97d1cc7f5d2319d9538` (2026-09-08T10:57:25Z) | Diff to HEAD: `188` files changed, `+25,143 / -81` lines (adds `PaperResults`, `LocalAngularGrowth`, `LocalPaperHeat`, `R3.IntegratedDissipation`, `PeriodicPaperTheorem`) | — |
| Lean Toolchain | `lean-toolchain` | `leanprover/lean4:v4.34.0-rc2` | Mathlib `v4.34.0-rc2` (`85e3a25e`), Comparator `v4.34.0-rc2` (`19e111e2`), `lean4export` (`cacf989b`) | — |

---

## 2. Independent Replay Commands & Results (DGX Spark AArch64)

Executed on DGX Spark (`spark-b87b`, 20-core Grace AArch64, Linux `7.0.0-1019-nvidia`) at `~/work/ns-proof-replay/NavierStokesAndEuler`:

```sh
# 1. Fetch prebuilt Mathlib v4.34.0-rc2 oleans (8,747/8,747 files)
lake exe cache get

# 2. Independently rebuild the entire NavierStokes library (9,580 Lake jobs, exit 0)
#    Start: 2026-12-06T17:37:46Z | Cache done: 17:44:31Z | Build done: 19:24:48Z
nice -n 10 lake build NavierStokes.ComparatorSolution NavierStokes.PaperResults NavierStokes

# 3. Verify types and #print axioms on all 9 top-level Navier-Stokes declarations (exit 0)
lake env lean ~/work/ns-proof-replay/replay_axioms.lean

# 4. Independent Comparator + nanoda Rust kernel + Lean default kernel inside landrun (exit 0)
lake build lean4export
PATH="$PWD/.lake/packages/lean4export/.lake/build/bin:$HOME/.local/bin:$HOME/.elan/bin:$PATH" \
  lake exe comparator ComparatorChallenges/NavierStokes.json
```

**Observed verification verdicts (verbatim logs saved in `receipts/replay_axioms.log` and `receipts/comparator_ns_v434.log`):**
- `lake build NavierStokes`: **`Build completed successfully (9580 jobs).`** (exit `0`).
- `lake env lean replay_axioms.lean`: **All 9 checked Navier–Stokes declarations** depend strictly on `[propext, Classical.choice, Quot.sound]` — **`0 sorry`**, **`0 native_decide`**, zero custom axioms.
- `lake exe comparator ComparatorChallenges/NavierStokes.json`:
  - `Running nanoda kernel on solution` → **`nanoda kernel accepts the solution`**
  - `Running Lean default kernel on solution.` → **`Lean default kernel accepts the solution`**
  - **`Your solution is okay!`** (`COMPARATOR_V434_EXIT=0`).
- Audit metadata: `sorry_count: 0`, `native_decide_count: 0`, `axioms: [propext, Classical.choice, Quot.sound]`, `broken_model_controls: 5/5 REFUTED_AS_EXPECTED` (verified in `lean/MechanismOracle.lean` and `receipts/lean_verification_receipt.json`).

---

## 3. Top-Level Declarations, Clay Alternatives, and Rebuild vs Inspection Ledger

| Declaration | File | Mathematical Role / Clay Alternative | Axioms (Verified) | Verification Scope |
|---|---|---|---|---|
| `NavierStokes.Comparator.navier_stokes_breakdown_R3` | `NavierStokes/ComparatorSolution.lean:16` | **Clay Alternative (C)**: Whole-space $\mathbb{R}^3$ forced Navier–Stokes breakdown | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms` + `comparator` + `nanoda_bin`) |
| `NavierStokes.Comparator.navier_stokes_breakdown_periodic` | `NavierStokes/ComparatorSolution.lean:23` | **Clay Alternative (D)**: Periodic torus $\mathbb{R}^3/\mathbb{Z}^3$ forced Navier–Stokes breakdown | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms` + `comparator` + `nanoda_bin`) |
| `NavierStokesR3.theorem_1_1` | `NavierStokes/R3/Theorem.lean:46` | Paper Theorem 1.1: compactly supported smooth $(u,p)$ on $[0,1)$, uniform finite energy, unbounded speed, no global smooth finite-energy solution | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokesR3.theorem_1_1_with_initial_rest` | `NavierStokes/R3/Theorem.lean:26` | Theorem 1.1 + explicit rest $u(t,x)=0, p(t,x)=0$ on $\|t\| \le 3/8$ | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokesR3.theorem_1_1_with_dissipation` | `NavierStokes/R3/Theorem.lean:66` | Theorem 1.1 + Lemma 10.4 finite integrated dissipation $\int_0^1 \|\nabla u\|_2^2\,dt < \infty$ | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokes.PeriodicPaper.periodic_corollary` | `NavierStokes/PeriodicPaperTheorem.lean:155` | Paper Corollary 10.6: full periodic breakdown with quarter-cube support | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokes.LocalResidualFlatness.selected_schedule` | `NavierStokes/LocalResidualFlatness.lean:113` | All-order Cartesian space-time flatness of local residual | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokes.LocalAngularGrowth.selected_candidate_one_with_angular_growth` | `NavierStokes/LocalAngularGrowth.lean:238` | Inner-core azimuthal blowup $u_\theta \asymp \tau^{-1/2-h}$ with $0 < h < 1/100$ | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `NavierStokesR3.CompactEnergy.candidate_integrable_dissipation` | `NavierStokes/R3/IntegratedDissipation.lean:73` | Lemma 10.4 finite total dissipation on $[0, 1)$ | `[propext, Classical.choice, Quot.sound]` | **REBUILT_AND_VERIFIED** (`lake build` + `#print axioms`) |
| `Euler.euler_breakdown_R3` *(SEPARATE UNFORCED EULER RESULT)* | `Euler/Solution.lean:33` | **Separate unforced Euler** ($\nu = 0, f \equiv 0$, nonzero compact $u_0 \neq 0$) breakdown on $\mathbb{R}^3$ | Claimed `[propext, Classical.choice, Quot.sound]` in `formalization.yaml` | **INSPECTED_ONLY** (separate 1,839-module `Euler/` library not rebuilt in this Navier–Stokes replay) |
| `Euler.exists_compact_smooth_euler_singularity` *(SEPARATE UNFORCED EULER RESULT)* | `Euler/Solution.lean:43` | **Separate unforced Euler** finite maximal lifespan $T^* \in (0, 1]$, infinite $C^1$ limsup and infinite $\int_0^{T^*}\|\nabla\times v\|_\infty\,dt$ | Claimed `[propext, Classical.choice, Quot.sound]` in `formalization.yaml` | **INSPECTED_ONLY** (separate 1,839-module `Euler/` library not rebuilt in this Navier–Stokes replay) |

---

## 4. Plain-English Translation of the Formal Conclusions

1. **Clay Alternative (C) — Whole-Space Forced Navier–Stokes Breakdown (`NavierStokes.Comparator.navier_stokes_breakdown_R3` & `NavierStokesR3.theorem_1_1`):**
   - **Domain & Viscosity:** Three-dimensional Euclidean space $\mathbb{R}^3$, for **every** positive kinematic viscosity $\nu > 0$.
   - **Initial Data:** The fluid starts strictly at rest: $u_0(x) \equiv 0$ (satisfying `InitialVelocityConditionDecay`, and in fact $u(t,x) = 0, p(t,x) = 0$ for all $|t| \le 3/8$).
   - **External Forcing:** There exists a smooth external body force $f \in C_c^\infty(\mathbb{R}^3 \times (0, \infty); \mathbb{R}^3)$ — smooth everywhere in space and time, identically zero for $t \le 0$, and compactly supported in both space and positive time — hence satisfying `ForceConditionDecay` (every derivative order $m$ decays faster than $(1 + \|x\| + t)^{-K}$ for every $K$).
   - **Exact Meaning of Breakdown:** There exist smooth divergence-free velocity and pressure fields $(u, p)$ solving the Navier–Stokes equations on $\mathbb{R}^3 \times [0, 1)$ with fixed compact spatial support $K \subset \mathbb{R}^3$, uniformly bounded kinetic energy $\sup_{0 \le t < 1} \int_{\mathbb{R}^3} \|u(x,t)\|^2\,dx < \infty$, and finite total viscous dissipation $\int_0^1 \|\nabla u(t)\|_{L^2}^2\,dt < \infty$, whose peak speed blows up as $t \uparrow 1$: $\limsup_{t \uparrow 1} \|u(t)\|_{L^\infty(\mathbb{R}^3)} = \infty$. Consequently, **no global smooth solution** $(v, P)$ on $\mathbb{R}^3 \times [0, \infty)$ with uniformly bounded kinetic energy exists for that same $(u_0 = 0, f, \nu)$.
2. **Clay Alternative (D) — Periodic Torus Forced Navier–Stokes Breakdown (`NavierStokes.Comparator.navier_stokes_breakdown_periodic` & `NavierStokes.PeriodicPaper.periodic_corollary`):**
   - **Domain & Viscosity:** Three-dimensional periodic torus $\mathbb{T}^3 = \mathbb{R}^3 / \mathbb{Z}^3$ (represented as 1-periodic lifts on $\mathbb{R}^3$), for every $\nu > 0$.
   - **Initial Data & Forcing:** Zero initial velocity $u_0 \equiv 0$ (`InitialVelocityConditionPeriodic`) and a smooth, spatially 1-periodic external force $f$ supported in compact positive time (`ForceConditionPeriodic`, with arbitrary polynomial time decay for every derivative order $m$).
   - **Exact Meaning of Breakdown:** **No global smooth 1-periodic solution** $(v, P)$ (with both velocity $v$ and pressure $P$ 1-periodic in space, matching the Clay errata) exists on $\mathbb{R}^3 \times [0, \infty)$. Note that no separate global energy-bound hypothesis is needed on the competitor because smoothness plus spatial 1-periodicity already guarantees finite kinetic energy on the unit cube.
3. **Scope Boundary (What This Does NOT Prove):**
   - These theorems resolve **forced** breakdown (Clay alternatives C and D). They do **not** prove unforced ($f \equiv 0$) Navier–Stokes blowup (Clay alternatives A and B remain open).
   - The repository’s `Euler/` library proves a **separate, unforced** ($\nu = 0, f \equiv 0$) finite-time blowup starting from **nonzero** compactly supported initial data $u_0 \neq 0$, which is kept strictly separate from the forced Navier–Stokes proof above.

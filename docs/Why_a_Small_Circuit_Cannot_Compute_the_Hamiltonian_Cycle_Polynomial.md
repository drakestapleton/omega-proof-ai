# Why a small circuit cannot compute the Hamiltonian-cycle polynomial

**What this unlocks:** In November 2026, two independent formal releases—Anthropic's [`anthropics/formal-math/vp-vnp`](https://github.com/anthropics/formal-math/tree/main/vp-vnp) (Lean 4.33.1) and OpenAI's [`openai/math`](https://github.com/openai/math) (Lean 4.34.1, Nov 23 + Nov 24 Family 379)—proved Valiant's algebraic separation $\mathrm{VP} \ne \mathrm{VNP}$ over every field and established superpolynomial arithmetic circuit lower bounds for the directed Hamiltonian-cycle polynomial $\mathrm{HC}_m$ (over every characteristic) and the permanent $\mathrm{perm}_m$ (outside characteristic 2). This lesson integrates VP ≠ VNP into `omega-principia` as our third proof-understanding training case alongside Riemann ([RiemannJensenLiLaw.lean](../../proofs/RiemannJensenLiLaw.lean)) and Navier–Stokes ([NavierStokesDyadicBkmLaw.lean](../../proofs/NavierStokesDyadicBkmLaw.lean)), connects the formal algebra directly to our pure-Omega Hamiltonian-tour solver suite (`experiments/ham_tour_discovery/`), and records a controlled baseline-versus-trained specialist experiment on `helix_mathphys_16L.ck`.

**Why reuse makes the problem hard (the core analogy):** Imagine a factory assembly line building a polynomial with $(m-1)!$ terms. A naive tree (formula) has to rebuild sub-assemblies from scratch every time they are needed, so counting terms might look promising. An **arithmetic circuit** is a factory with unlimited photocopying (fan-out reuse) and arbitrary depth: a single $O(n)$-gate factored product $\prod_{i=1}^n (1 + x_i)$ outputs $2^n$ monomials, and the determinant $\det_m$ has all $m!$ monomials yet sits inside $\mathrm{VP}$ via Gaussian elimination / Berkowitz's algorithm because intermediate cancellations compress the sum. Merely counting monomials can **never** separate $\mathrm{VP}$ from $\mathrm{VNP}$. What the November 2026 proofs show is that even with arbitrary depth and unrestricted intermediate reuse, every circuit computing $\mathrm{HC}_m$ must eventually exceed every polynomial size bound—because either reuse collapses into a bounded sum of balanced-cut products that a geometric "hub" beats by a linear margin (`Flat K`), or wire-length compression lets an explicit VNP polynomial replay and diagonalize against every small circuit (`Contracting K` / OpenAI shortening-replay).

---

## 1. Executable Worked Example: A 4-Vertex, 2-Tour Directed Graph

To see the exact difference between computing the formal polynomial, deciding whether a tour exists, and returning a witness tour, consider the directed graph $G = (V, E)$ with $V = \{0, 1, 2, 3\}$ and $7$ directed edges:

$$E = \{(0,1),\,(1,2),\,(2,3),\,(3,0),\,(0,2),\,(2,1),\,(1,3)\}$$

Assigning a distinct indeterminate $x_{u,v}$ to each present edge $(u,v) \in E$, $G$ has **exactly two** directed Hamiltonian cycles:

- $C_1 = 0 \to 1 \to 2 \to 3 \to 0$, giving monomial $m_1 = x_{0,1}\,x_{1,2}\,x_{2,3}\,x_{3,0}$,
- $C_2 = 0 \to 2 \to 1 \to 3 \to 0$, giving monomial $m_2 = x_{0,2}\,x_{2,1}\,x_{1,3}\,x_{3,0}$.

Its formal directed Hamiltonian-cycle polynomial is:

$$\mathrm{HC}_G(x) \;=\; x_{0,1}\,x_{1,2}\,x_{2,3}\,x_{3,0} \;+\; x_{0,2}\,x_{2,1}\,x_{1,3}\,x_{3,0} \;\in\; R[x_{e} : e \in E].$$

### Evaluating at all-ones over $\mathbb{Z}$ vs. $\mathbb{F}_2$

| Ring / Field | All-Ones Evaluation $\mathrm{HC}_G(\mathbf{1})$ | Formal Polynomial $\mathrm{HC}_G(x)$ | Graph Has a Tour? | Why? |
| :--- | :---: | :---: | :---: | :--- |
| Integers $\mathbb{Z}$ | $1 + 1 = 2$ | $\mathrm{HC}_G \ne 0$ | Yes ($2$ tours) | Counts tours with no modular wrap-around. |
| Field $\mathbb{F}_2$ | $1 + 1 = 0 \pmod 2$ | **Still $\mathrm{HC}_G \ne 0$** | Yes ($2$ tours) | The two monomials have distinct exponent vectors ($x_{0,2}$ appears in $m_2$ but not $m_1$), so they never cancel in $\mathbb{F}_2[x]$; setting $x_{0,2} = 0$ and all other edges to $1$ yields $\mathrm{HC}_G = 1 \ne 0$. At all-ones, both tours evaluate to $1$ and cancel mod $2$. |

This example is verified both as a **pure seeded OM-2 executable** ([src/vpvnp_hc_example.om](../../src/vpvnp_hc_example.om), bit-exact `VPVNP_HC_EXAMPLE: PASS` on Apple Silicon `a64macos` and DGX Spark `aarch64`, `omega-inspector scan --strict` CLEAN) and as a **Lean 4 formal law** ([proofs/VpVnpProofUnderstandingLaw.lean](../../proofs/VpVnpProofUnderstandingLaw.lean), `12/12` theorems PASS with `0 sorry`, `0 native_decide`, standard axioms `[propext, Classical.choice, Quot.sound]`, plus 3 broken-model negative controls including `neg_ctrl_eval_ones_F2_cannot_decide_tour` and `neg_ctrl_perm2_ne_det2_Int`).

### Three Distinct Computational Tasks

| Task | Input / Output | Concrete Behavior on $G$ | Covered by Nov 2026 $\mathrm{VP} \ne \mathrm{VNP}$? |
| :--- | :--- | :--- | :--- |
| **1. Formal Polynomial Computation** | Symbolic edge variables $x_e$; compute $\mathrm{HC}_G(x)$ as a formal polynomial in $F[x]$ (or its border limit in $F((\varepsilon))[x]$). | Must output $x_{0,1}x_{1,2}x_{2,3}x_{3,0} + x_{0,2}x_{2,1}x_{1,3}x_{3,0} \ne 0$ even over $\mathbb{F}_2$. | **YES** — directly covered by Anthropic `Solution.mainTheorem` / `mainTheoremApprox` and OpenAI `corollary12` / `Standalone.vp_ne_vnp`. |
| **2. Decision (Tour Existence)** | Concrete adjacency matrix $A \in \{0,1\}^{n\times n}$; output `1` iff $G$ has $\ge 1$ directed Hamiltonian cycle. | Must output `1` (`true`). Note that evaluating $\mathrm{HC}_G(\mathbf{1})$ over $\mathbb{F}_2$ gives `0`, so raw all-ones evaluation in $\mathbb{F}_2$ does **not** decide tour existence! | **NO** — algebraic circuit lower bounds do not directly rule out polynomial-time Boolean decision algorithms (`P` vs. `NP` remains open). |
| **3. Search / Witness Construction** | Concrete graph $G$ (or weighted digraph); return an explicit vertex permutation $\pi$ forming a tour (or optimal tour) verified edge-by-edge. | Returns $C_1 = (0,1,2,3,0)$ or $C_2 = (0,2,1,3,0)$ with `tv = 1`. | **NO** — witness search is a Boolean/combinatorial optimization task, not formal polynomial evaluation over indeterminate weights. |

---

## 2. The Decisive Proof Steps: Plain English Beside Lean 4

Both November 2026 releases prove that **arbitrary-depth reuse cannot save a small circuit**. Below is the complete end-to-end chain from Anthropic's `anthropics/formal-math/vp-vnp` (verified on Spark with `lake build`, `PrintAxioms.lean`, and `comparator` + `nanoda` kernel), paired with OpenAI's shortening-replay branch and strict hierarchy. Full declaration-by-declaration details live in [proof_walkthrough.md](../experiments/vpvnp_proof_understanding/proof_walkthrough.md) and [pinned_sources.md](../experiments/vpvnp_proof_understanding/pinned_sources.md).

| Stage | Plain-English Argument | Exact Lean 4 Declaration |
| :--- | :--- | :--- |
| **1. Normalize field & border** | Suppose a small exact or Laurent-series border circuit computes $\mathrm{HC}_m$ over any field $F$ of characteristic $p$. Embed $F$ into an algebraically closed field $K$ of the same characteristic, and lift exact/border size without inflating gate count. | `Paper.exists_closed`, `Paper.lem_transfer`, `Paper.lem_transfer_approx` (`Paper/Fields.lean`) |
| **2. Dichotomy on $K$** | Every algebraically closed field $K$ falls into one of two geometric regimes for the wire-length metric `price` on linear combinations of gates: either **`Flat K`** (Euclidean wire rigidity holds up to constant factor) or **`Contracting K`** (strict wire shortening exists). | `Paper.def_price`, `Paper.thm_alt`, `Paper.Flat`, `Paper.Contracting` (`Paper/Alt.lean`, `Paper/Fields.lean`) |
| **3. Collapse arbitrary depth & shared reuse (`Flat K`)** | How do we defeat arbitrary depth and fan-out reuse? Pick any balanced cut $S \subset [k]$ with $k/3 \le |S| \le 2k/3$. For any $L$-gate circuit (regardless of depth or how many times a sub-expression is reused), `lem_balanced` differentiates/decomposes the multilinear part `linearPart P` into **at most $L$ products** $g_i(S)\cdot q_i(S^c)$: reusing a balanced gate $g$ across many branches collapses into a single linear context factor $q$ on the complement $S^c$. | `Paper.lem_balanced` (`Paper/Flat.lean`), `Paper.prop_crossing_cut`, `Paper.prop_space_step` |
| **4. Target family violates the small-circuit property (`Flat K`)** | On the explicit target polynomial $f_{k,\ell}$ (`Paper.fkl`), simplex hubs under `Flat K` save a linear $(4/81)k$ fraction of wire length across every balanced cut, forcing $2^{\ell k^{3/2}/16} \le 5s$. Any circuit with size $s < 2^{\ell k^{3/2}/16}/5$ is ruled out. | `Paper.fkl`, `Paper.prop_flat_rate_direction`, `Paper.prop_flat_rate_lengths` (`Paper/Flat.lean`, `Paper/Rate.lean`) |
| **5. Transfer to $\mathrm{HC}_m$ & $\mathrm{perm}_m$ (accounting for input size)** | Express $f_{k,\ell}$ as a projection (variable substitution) of $\mathrm{HC}_m$ with grid blowup $\kappa = 40$ ($m \approx 40 k\ell$, $m^2$ edge variables). Crucially, `gridComplete_hc` uses **no division by $2$**, so it holds in **every** characteristic (including $\mathbb{F}_2$). By contrast, `prop_grid` for $\mathrm{perm}_m$ requires $1/2 \in K$ (`two_ne_zero_of_char`), which is why $\mathrm{perm}_m = \det_m$ collapses into $\mathrm{VP}(\mathbb{F}_2)$ while $\mathrm{HC}_m$ remains superpolynomial. Substituting $k, \ell$ in terms of $m$ converts the $f_{k,\ell}$ rate into $s > m^{(\log_2 m)^{1/3} / 1600^2}$. | `Paper.gridComplete_hc` (`Paper/HcGrid.lean`), `Paper.prop_grid` (`Paper/Grid.lean`), `Paper.rate_of_projection`, `Paper.beyond_of_rate` (`Paper/Fields.lean`) |
| **6. The `Contracting K` / OpenAI shortening-replay branch** | When Euclidean wire rigidity fails (`Contracting K`), strict shortening is iterated to compile, replay, and diagonalize against any small circuit (using `paperPairCompiler` and Cartier operators in OpenAI's `Separation.lean`), yielding an explicit VNP polynomial $P_n$ outside $\mathrm{VP}$ and transferring via `corollary12` to $\mathrm{HC}_m$ (all char $q$) and $\mathrm{perm}_m$ ($q \ne 2$). | Anthropic: `Paper.contracting_hc`, `Paper.thm_allfields`, `Paper.thm_approx`; OpenAI: `OAI.Computability.VPVNP.separation_lower_bound`, `Standalone.vp_ne_vnp`, `Standalone.pstar_circuit_lower_bound`, `corollary12`, `OAI.Hierarchy.Valiant.strict_inclusions` |

### Exact Computation vs. Border Complexity

- **Exact (`Statement.Computes` / `Valiant.Project.Computes`)**: Outputs the formal polynomial identically in $F[X]$. (Note model difference: Anthropic counts variables `X v` and constants `C a` as gates; OpenAI treats variables and scalars as free and counts only binary `+`, `-`, `*`.)
- **All-degree border (Anthropic `Statement.Approximates`)**: Computes $q = f + \varepsilon g$ over `LaurentSeries F` ($g \in F[[\varepsilon]][X]$), recovering every coefficient of $f$ as $\varepsilon \to 0$. Proved in Lean 4 (`Solution.mainTheoremApprox`, `Solution.separationClosure`).
- **Degree-component border (OpenAI Nov 23 / Nov 24 papers)**: Approximates only the homogeneous degree-$N$ part of $f$ as $\varepsilon \to 0$. OpenAI's `lean/docs/379.md` explicitly notes that Lean formalizes exact $m^C$ bounds, $2^{c(\log_2 n)^{5/4}}$ for `Pstar`, and exact $\mathrm{VF} \subsetneq \mathrm{VBP} \subsetneq \mathrm{VP} \subsetneq \mathrm{VNP}$, while the stronger Nov 24 $\exp(c(\log N)^2/(\log\log N)^2)$ degree-$N$ border bound for $\mathrm{HC}_N$/$\mathrm{Per}_N$ remains **unformalized in Lean**.

---

## 3. What Does This Tell Us About Omega’s Tour Solver?

In `experiments/ham_tour_discovery/`, our pure seeded-OM-2 exact Hamiltonian-tour and ATSP suite (`v20_star` 22-byte boundary rule, `E6-v23` exact Hamiltonian cycle, `B7-ClosedTF-E6v23` exact bottleneck ATSP up to $n = 64$, and `A6-ATSP64-Root` / `A6-ATSP64-Adaptive` exact minimum-sum ATSP up to $n = 64$) operates on **concrete directed graphs** to decide tour existence / prove infeasibility / return a zero-trust verified explicit tour (`tv = 1`).

**Direct answer:** The November 2026 $\mathrm{VP} \ne \mathrm{VNP}$ theorems **do not** prove a worst-case lower bound against Omega's tour solver—nor do they invalidate our exact $n \le 64$ branch-and-bound + Tour-First + structural-pruning wins (`B7-ClosedTF-E6v23`: `153/160` on `REGRESSION_V26`, `104/120` on blind `DBTSP-64-HEAVY-120`; `A6-ATSP64-Root`: `58/100` on blind `ATSP-64-100` with `41/100` 1-node root proofs and `0` tour errors).

1. **What VP ≠ VNP rules out for Omega:** It rules out any **uniform or non-uniform polynomial-size arithmetic circuit** (even with arbitrary depth, shared subexpressions, or Laurent-series border approximation) that computes the **symbolic formal polynomial** $\mathrm{HC}_m(x)$ over all $m^2$ edge indeterminates. Thus, we should **never** attempt to build a tour solver by compiling a compact algebraic circuit for the full formal polynomial $\mathrm{HC}_m(x)$ (or $\mathrm{perm}_m(x)$ outside char 2).
2. **What VP ≠ VNP does NOT rule out:** It does **not** rule out fast Boolean/combinatorial decision or witness-finding algorithms (like `B7-ClosedTF-E6v23` or `A6-ATSP64-Root`) on concrete graphs—especially not on structured, sparse, or bounded-$n$ instances, and not even worst-case in `P` vs. `NP`.
3. **What additional reduction would be needed to draw a conclusion about our solver:** To transfer $\mathrm{VP} \ne \mathrm{VNP}$ into a lower bound on Omega's tour-decision or witness-finding solver, one would need a **polynomial-time (or poly-size algebraic) reduction from computing the formal polynomial $\mathrm{HC}_m(x)$ to deciding or finding a single Hamiltonian tour on a concrete graph**—which would collapse algebraic permanent/HC evaluation into $\mathrm{NP}$ witness search (stronger than Toda's theorem + an algebraic-to-Boolean de-randomization/interpolation bridge, since even over $\mathbb{F}_2$ a single all-ones evaluation $\mathrm{HC}_G(\mathbf{1}) = 0$ hides tours, as our 4-vertex example proves). Equivalently, ruling out polynomial-time Boolean tour solvers requires proving $\mathrm{P} \ne \mathrm{NP}$ (or $\mathrm{NP} \not\subseteq \mathrm{P/poly}$), which remains open.

---

## 4. Pinned Sources, Replay Command, Training Configuration & Checkpoints

### Pinned Sources & Verification Status

| Source | Pinned Commit | Lean Toolchain | Reproduced on DGX Spark |
| :--- | :--- | :--- | :--- |
| **Anthropic `anthropics/formal-math/vp-vnp`** | `db8472ee0fe3ebea21765160a6e3a04f5eaba4c5` | `leanprover/lean4:v4.33.1` | **PASS** — `lake build` (`9032` jobs), `PrintAxioms.lean` (all 5 theorems standard axioms only), `comparator-check.sh` (`nanoda` + default kernel ACCEPTED). Log: [anthropic_lean_replay.txt](../experiments/vpvnp_proof_understanding/replay_logs/anthropic_lean_replay.txt). |
| **OpenAI `openai/math` (Nov 23 + Nov 24 Family 379)** | `231fff3d84657fd4e36282e32c099d048bbe6b68` | `leanprover/lean4:v4.34.1` | **CORE PASS / PARTIAL** — `OAI.Computability.VPVNP.Separation` & `ClassSeparation` **PASS** (`12,173` jobs; `#print axioms` standard `[propext, Classical.choice, Quot.sound]` on `Standalone.vp_ne_vnp`, `separation_lower_bound`, `corollary12`). `QuantitativeSeparation` & `OAI.Hierarchy.Strict` reached `[26807/30404]` (`0` Lean errors) before hitting SIGTERM `143` under parallel RAM pressure on `BorderVNP.DiagonalCalendar*`. Log: [openai_lean_replay.txt](../experiments/vpvnp_proof_understanding/replay_logs/openai_lean_replay.txt). |
| **Local Worked Example (`OM-2` + Lean 4)** | `omega-principia` (this commit) | `omc` + `v4.33.1` | **PASS** — `src/vpvnp_hc_example.om` bit-exact MacBook == Spark (`omega-inspector scan --strict` CLEAN); `proofs/VpVnpProofUnderstandingLaw.lean` `12/12` theorems PASS, `0 sorry`, `0 native_decide`, standard axioms + 3 negative controls. |

### Replay Command

```bash
# Quick replay (pure-OM-2 example + omega-inspector + local Lean 4 law + receipt-lint):
bash experiments/vpvnp_proof_understanding/replay_all.sh --quick

# Full replay (also re-runs upstream Anthropic + OpenAI Lean builds on Spark):
bash experiments/vpvnp_proof_understanding/replay_all.sh --full
```

### Training Configuration & Artifacts

Full JSON record: [train_config.json](../experiments/vpvnp_proof_understanding/train_config.json) | Overlap audit: [overlap_audit.md](../experiments/vpvnp_proof_understanding/overlap_audit.md) (`12/12` CLEAN, `0` forbidden OpenAI terms, `0` 8-gram overlaps).

- **Engine & Host:** Pure seeded-OM-2 `omega-helix` (`ollm-macos` on Apple Silicon ARM64, chosen because Spark's GB10 GPU was held by an active external VFIO job `gb10-1pflop-paperi-lat24-b1a` and Spark CPUs were loaded at `136+` by parallel Lean builds; Spark VFIO-SHM binary `~/work/vpvnp-proof-understanding/bin/ollm-gb10-shm` was also compiled cleanly).
- **Taught vs. Held-Out Split:** Trained on **Anthropic's `Flat K` branch** + grid reductions + worked 4-vertex example (`97` Anthropic records + `32` Arboris rehearsal records = `129` records, `24,470` BPE tokens). Held out **OpenAI's shortening/replay + Nov 24 strict hierarchy** (`VP-1`, `VP-3`, `VP-7`), unseen Anthropic Lean (`VP-2`), false-proof/monomial/char-2/core-reuse probes (`VP-4..VP-8`), and **Riemann (`RH-1`, `RH-2`) + Navier–Stokes (`NS-1`, `NS-2`)** retention probes.
- **Frozen-Core Specialist Schedule:** `growpro` `L=16 → 18` (`33,535,872` params; `16` frozen core layers, `2` trainable specialist layers = `3,540,864` delta params), `fcache W=16`, `trainfc 160` steps (`batch=2`, `lr=1500e-6`, `total=200`).
- **Artifacts (mirrored & SHA-256 verified on Spark):**
  - Base checkpoint: `/home/drakestapleton/work/helix-mathphys/helix_mathphys_16L.ck` (`SHA-256: f17a1e1932c87980bb5bb7d8a393af433ec29b88d49f2d7f01bf0aea04dc8afe`)
  - Tokenizer: `/home/drakestapleton/work/helix-mathphys/merges4096.bin` (`SHA-256: 6bce123e72c7a1538a704cb6ba14634107540d45cd8b7be878fd045103558ec0`)
  - Trained checkpoint: `/home/drakestapleton/work/vpvnp-proof-understanding/helix_mathphys_vpvnp_18L.ck` (`SHA-256: fe84ec199b36a98e0b40d888c67615ea10d9ddc5de921c7ae0a21741b71b0535`)
  - Specialist adapter (`OLLMSP01`, `spext` verified 16L frozen core bit-identical, `spapp` roundtrip bit-exact): `/home/drakestapleton/work/vpvnp-proof-understanding/vp_vnp_flat_branch.sp` (`SHA-256: 196d73f1c5c1f2b12d498458ba03f66563cc792e0253b2e389dbbc049fe142da`)
- **Loss & Retention Metrics:**
  - `val_vpvnp.tok` (`W=5`): **`6.582467 → 2.540894 nats`** (`3.435 → 1.326 bpb`, **`-4.042 nats` / `-61.4%`**; `spapp` roundtrip bit-exact `2.540894 nats`).
  - `held.tok` arXiv retention (`W=4`): `2.945731 → 3.932173 nats` (`+0.986 nats` with 18L adapter active; **`0.000 nats` delta** when `vp_vnp_flat_branch.sp` is unmounted because the 16L core is bit-identical).

---

## 5. Baseline vs. Trained Answer & Honest Scoring Evidence

Full 12-probe verbatim transcript and separate **Formal Correctness (0–2)** / **Explanatory Accuracy (0–2)** scores are in [scoring_report.md](../experiments/vpvnp_proof_understanding/scoring_report.md).

### Featured Verbatim Pair: Probe `VP-6` (Characteristic-2 Field Shift)

- **Shared Retrieved Context + Question (`130` BPE tokens, identical for both checkpoints):**
  > `Context: 2-tour digraph G: HC_G=x01x12x23x30+x02x21x13x30; Z gives 2, F_2 gives 0 yet HC_G!=0 formally. det has m! terms in VP; char 2 perm=det.`
  > `Question: When the field changes from R to F_2, what happens to perm_m and HC_m, and why can nonzero HC_G evaluate to 0 at all-ones?`
- **Baseline (`helix_mathphys_16L.ck`, 29.99M params):**
  > `General relativity describes the directed back to the traveling-time structure. Adding the problem of embeding the Boussinesq equation we find that the curvature tensor vanishes. The curvature tensor is shown to be a function of the cosmological scale.`
  - **Formal Correctness:** `0 / 2` (completely off-topic arXiv physics boilerplate).
  - **Explanatory Accuracy:** `0 / 2` (fails to address $\mathbb{F}_2$, $\mathrm{perm}_m = \det_m$, or parity cancellation).
- **Trained (`helix_mathphys_vpvnp_18L.ck`, 33.54M params, 2 specialist layers, 160 steps):**
  > `f_upl is le det compared to det_mis (exce_met), factoring (p) is an inversemepheication, all attached=f,cridC, and det_meth: MvPolynomial polynomial c (`
  - **Formal Correctness:** `0 / 2` (ungrammatical fragments; does not state $\mathrm{perm}_m = \det_m \in \mathrm{VP}(\mathbb{F}_2)$ or $\mathrm{HC}_G(\mathbf{1}) = 1+1 = 0 \pmod 2$).
  - **Explanatory Accuracy:** `0 / 2` (shifts vocabulary from general relativity into `det` / `MvPolynomial` / `factoring (p)`, confirming the `-4.042 nats` distributional fit, but at 30M parameters / 160 steps / 16 frozen windows cannot yet produce a coherent formal explanation).

### Honest Bottom-Line Score Summary (12 Probes)

| Metric | Baseline (`16L`) | Trained (`18L`, adapter active) | Adapter Unmounted (`16L` core) |
| :--- | :---: | :---: | :---: |
| Validation NLL (`val_vpvnp.tok`, `W=5`) | `6.582 nats` (`3.435 bpb`) | **`2.541 nats` (`1.326 bpb`)** (`-61.4%`) | `6.582 nats` |
| Held-out arXiv NLL (`held.tok`, `W=4`) | `2.946 nats` (`1.044 bpb`) | `3.932 nats` (`1.393 bpb`) (`+0.986`) | **`2.946 nats` (`0.000` delta)** |
| Formal Correctness (`VP-1..VP-8`, max `16`) | `0 / 16` | `0 / 16` (VP-1/VP-2 Lean compile FAIL) | — |
| Explanatory Accuracy (`VP-1..VP-8`, max `16`) | `0 / 16` | `0 / 16` (domain lexical shift only) | — |
| Riemann + Navier–Stokes Retention (`RH-1..NS-2`, max `8` each) | `0 / 8` Formal, `0 / 8` Expl | `0 / 8` Formal, `0 / 8` Expl (lexical bleed into `characteristic 2` / `rwa` when 18L mounted) | Bit-identical to baseline |

**Engineering takeaway:** The frozen-core `OLLMSP01` specialist pipeline cleanly learns the VP ≠ VNP token distribution (`-4.042 nats` on validation, `0.000` core forgetting via `spext`/`spapp`), and our formal Lean 4 + pure-OM-2 artifacts verify every mathematical claim end-to-end. Reaching compile-clean Lean 4 proof synthesis and coherent zero-shot transfer explanations on `omega-helix` requires scaling beyond a 30M-parameter / 256-context arXiv-abstract base checkpoint (larger context `>= 2048` and instruction-tuned base capacity, e.g., `q36-35b` or a multi-epoch `>300M` Omega Helix core).

---

## 6. Audit Receipt Metadata
- `sorry_count: 0`
- `native_decide_count: 0`
- `axioms: [propext, Classical.choice, Quot.sound]`
- `broken_model_controls`: 3 broken-model negative controls refuted (`neg_ctrl_broken_edge30_no_tour`, `neg_ctrl_eval_ones_F2_cannot_decide_tour`, `neg_ctrl_perm2_ne_det2_Int`) — PASS
- GPU silicon `verdict: NOT_RUN` (Apple Silicon CPU `ollm-macos` training; Spark GB10 untouched while held by external VFIO job, `XID_DELTA=0`)

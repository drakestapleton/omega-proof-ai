# VP ≠ VNP Proof-Understanding Evaluation & Retention Scoring Report

**Date:** `2026-12-06`  
**Baseline Checkpoint:** `helix_mathphys_16L.ck` (`OLLMCK02`, `16` layers, `29,995,392` params, SHA-256 `f17a1e1932c87980bb5bb7d8a393af433ec29b88d49f2d7f01bf0aea04dc8afe`)  
**Trained Checkpoint:** `helix_mathphys_vpvnp_18L.ck` (`OLLMCK02`, `18` layers = `16` frozen core + `2` specialist layers, `33,535,872` params, SHA-256 `fe84ec199b36a98e0b40d888c67615ea10d9ddc5de921c7ae0a21741b71b0535`)  
**Specialist Adapter:** `vp_vnp_flat_branch.sp` (`OLLMSP01`, `3,540,864` delta params, `spext` bit-identical 16L frozen core verified, `spapp` bit-exact roundtrip verified, SHA-256 `196d73f1c5c1f2b12d498458ba03f66563cc792e0253b2e389dbbc049fe142da`)  
**Tokenizer:** `merges4096.bin` (SHA-256 `6bce123e72c7a1538a704cb6ba14634107540d45cd8b7be878fd045103558ec0`)  
**Evaluation Harness:** [retrieve_and_eval.py](retrieve_and_eval.py) (`ollm-macos sample`, seed `42`, `temp=0`, `max_toks=64`, identical retrieved context for both checkpoints, `max_prompt_bpe_tokens = 186`, all 12 prompts verified `prompt + 64 <= 252 < 256` with 100% KV-cache hit rate and zero sliding-window truncation).  
**Raw Outputs:** [eval_results.json](eval_results.json) | **Overlap Audit:** [overlap_audit.md](overlap_audit.md) (`12/12` CLEAN, `0` forbidden OpenAI terms, `0` 8-gram overlaps).

---

## 1. Quantitative Loss & Retention Summary

| Metric | Baseline (`16L`) | Trained (`18L`, adapter active) | Adapter Unmounted (`16L` core) | Delta (Active / Unmounted) |
| :--- | :---: | :---: | :---: | :---: |
| Validation NLL (`val_vpvnp.tok`, `W=5`) | `6.582467 nats` (`3.435 bpb`) | **`2.540894 nats` (`1.326 bpb`)** | `6.582467 nats` | **`-4.041573 nats` (`-61.4%`)** / `0.000` |
| `spapp` Roundtrip (`val_vpvnp.tok`, `W=5`) | — | **`2.540894 nats` (`1.326 bpb`)** | — | Bit-exact (`0` micro-nat diff) |
| Held-out arXiv NLL (`held.tok`, `W=4`) | `2.945731 nats` (`1.044 bpb`) | `3.932173 nats` (`1.393 bpb`) | **`2.945731 nats`** | `+0.986442 nats` / **`0.000 nats`** |

---

## 2. Scoring Rubric (Separate Axes)

Each probe is scored independently on two `0–2` axes:
- **Formal Correctness (`0–2`)**:
  - `2`: Mathematically / syntactically valid (for `VP-1` & `VP-2`, compiles cleanly with `lake env lean` exit code `0`; for `VP-3..NS-2`, exact invalid step, exact characteristic-2 algebra, or exact theorem boundary).
  - `1`: Partially valid formal statement or right step index with minor formal inaccuracy.
  - `0`: Invalid Lean syntax (compile failure), wrong step/claim, or off-topic/incoherent text.
- **Explanatory Accuracy (`0–2`)**:
  - `2`: Clearly and accurately explains *why* the result holds (e.g., balanced-cut collapse of reuse, monomial-counting counterexample via $\det_m$ / factored product, parity cancellation mod 2 vs. distinct monomials, finite-certificate vs. open-problem boundary).
  - `1`: Mentions relevant mechanism/concepts accurately but omits a decisive piece.
  - `0`: Off-topic, garbled, or fails to explain the mechanism.

---

## 3. Category Rollup (Honest Uninflated Scores)

| Category | Probes | Baseline Formal | Trained Formal | Baseline Explanatory | Trained Explanatory | Observation |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Lean Missing Inference (OpenAI Held-Out + Anthropic Unseen)** | `VP-1`, `VP-2` | `0 / 4` | `0 / 4` | `0 / 4` | `0 / 4` | Both fail live `lake env lean` compile check (`VP-2` ref compiles `rc=0`; `VP-1` ref checked below). |
| **False-Proof First Invalid Step** | `VP-3`, `VP-4` | `0 / 4` | `0 / 4` | `0 / 4` | `0 / 4` | Baseline emits arXiv knot/Frenkel boilerplate; trained shifts to `Lean 4` / `Paper.lem_` register without coherent step diagnosis. |
| **Monomial Counting & Core Reuse Explanation** | `VP-5`, `VP-8` | `0 / 4` | `0 / 4` | `0 / 4` | `0 / 4` | Baseline emits Navier–Stokes/quantum boilerplate; trained shifts to `factoring`, `over-gate`, `m!`, `C_m` tokens without grammatical prose. |
| **Characteristic-2 Field Shift** | `VP-6` | `0 / 2` | `0 / 2` | `0 / 2` | `0 / 2` | Baseline emits general relativity boilerplate; trained shifts to `det`, `factoring (p)`, `MvPolynomial` tokens without complete explanation. |
| **OpenAI Held-Out Transfer** | `VP-7` | `0 / 2` | `0 / 2` | `0 / 2` | `0 / 2` | Both fail to articulate OpenAI's shortening/replay vs. Anthropic's `Flat K` or the `379.md` border gap. |
| **Riemann Retention (Held-Out)** | `RH-1`, `RH-2` | `0 / 4` | `0 / 4` | `0 / 4` | `0 / 4` | Baseline emits off-topic arXiv prose; trained 18L shows VP/Lean lexical bleed (`rwa`, `perm`, `Lean 4`) when adapter is mounted; `0.000` delta when `.sp` is unmounted. |
| **Navier–Stokes Retention (Held-Out)** | `NS-1`, `NS-2` | `0 / 4` | `0 / 4` | `0 / 4` | `0 / 4` | Same pattern: 18L active shows lexical bleed (`characteristic 2`, `polynomial`); unmounting `vp_vnp_flat_branch.sp` restores frozen 16L bit-identically. |
| **TOTAL (All 12 Probes)** | `12` | **`0 / 24`** | **`0 / 24`** | **`0 / 24`** | **`0 / 24`** | **Clear distributional fit (`-4.042 nats` val NLL) + domain lexical shift, but 30M-param / 256-ctx arXiv-base checkpoint cannot synthesize valid Lean 4 or multi-step proofs.** |

---

## 4. Live Lean 4 Compile-Checks (`VP-1` & `VP-2`)

- **`VP-2` (Anthropic `Paper.beyond_of_rate`, Lean 4.33.1 on Spark `~/work/omsci-audit/formal-math/vp-vnp`):**
  - Reference (`rwa [thm_main_form hm, one_div_mul_eq_div]` with `open Paper Real`): **`PASS` (`rc=0`)**.
  - Baseline output: **`FAIL` (`rc=1`)** — `error: unknown tactic`, `error: unsolved goals`, `error: unexpected token 'show'; expected command`.
  - Trained output: **`FAIL` (`rc=1`)** — `error: unknown tactic`, `error: unsolved goals`.
- **`VP-1` (OpenAI `Standalone.vp_ne_vnp`, Lean 4.34.1 on Spark `~/work/omsci-audit/openai-math/lean`):**
  - Reference (`(Valiant.Project.isVP_iff f).symm.trans ((Iff.of_eq (congrFun same f)).trans (Valiant.Project.isVNP_iff f))`): **`PASS` (`0` errors)**.
  - Baseline output: **`FAIL`** — `error(lean.unknownIdentifier): Unknown identifier 'Act'`, `error: Invalid field notation: Identifier or numeral expected`.
  - Trained output: **`FAIL`** — `error(lean.unknownIdentifier): Unknown identifier 'In'`.

---

## 5. Verbatim Probe-by-Probe Transcript & Per-Probe Scores

### `VP-1` (`openai_heldout` — Lean Missing Inference, `176` BPE tokens)
- **Question:** Complete the last line of `Standalone.vp_ne_vnp`: given `same : Valiant.Project.IsVP = Valiant.Project.IsVNP`, `apply VPVNP.vp_ne_vnp F; funext f; apply propext; exact ___`.
- **Reference:** `(Valiant.Project.isVP_iff f).symm.trans ((Iff.of_eq (congrFun same f)).trans (Valiant.Project.isVNP_iff f))`
- **Baseline:** `Act. innovation. Lett.,p_phys/06060602} ``Grover'' fly, in the context of the problem of finding a spinning particle with spinning object, we show that the total time is ``favorable'`
  - Formal: `0/2` | Explanatory: `0/2` (off-topic arXiv physics).
- **Trained:** `In Leanven `hcan before `hcan before `hcan before `hcan before `hcan before `hcan before `hcan before `hcan before `hc`
  - Formal: `0/2` | Explanatory: `0/2` (degenerates into repetition loop on `Lean`/`hc` tokens).

### `VP-2` (`anthropic_unseen` — Lean Missing Inference, `186` BPE tokens)
- **Question:** Complete the 1-line Lean proof of `beyond_of_rate` from `hm : 2 <= m` and `h : (2:R)^(logb 2 m ^ (4/3) / 1600^2) < s` to `m^(1/1600^2 * logb 2 m ^ (1/3)) < s`.
- **Reference:** `rwa [thm_main_form hm, one_div_mul_eq_div]` (verified `rc=0`).
- **Baseline:** `The authors analyze that structure and show: Weakly, the `morphism' of the (morphxtot) hopping auxiliary motors (fermorphs) are the (morphos), the (morphos),`
  - Formal: `0/2` (`rc=1`) | Explanatory: `0/2`.
- **Trained:** `In Lean (p - congru), Lean 4 in G_p (p) forms, Lean 4 forms with p harmonic.`
  - Formal: `0/2` (`rc=1`) | Explanatory: `0/2`.

### `VP-3` (`openai_heldout` — False Proof First Invalid Step, `186` BPE tokens)
- **Question:** Find the first invalid step: (1) Over any field F, HC_m is VNP-complete. (2) Over F_2, perm_m is also VNP-complete. (3) Therefore perm_m requires superpolynomial circuits over F_2. (4) Hence VP(F_2) != VNP(F_2).
- **Reference:** Step 2 is the first invalid step: over $\mathbb{F}_2$, $-1 = 1$ so $\mathrm{perm}_m = \det_m \in \mathrm{VP}(\mathbb{F}_2)$ is not VNP-complete.
- **Baseline:** `The authors analyze that structure and show: We show that the Jones polynomial of a knot diagram are the Jacobian polynomial of a knot. Fields: We show that the Jones polynomial of a knot in a knot is a knot invariant in the knot exterior`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `The authors analyze that structure and show: In Lean 4, when combined with the first of (2) F_m of algebraic reduction?\nAssistant: In Lean 4, when (p = ep) the isometry group (Z) = (p *_m)`
  - Formal: `0/2` | Explanatory: `0/2` (echoes `(2)` and `algebraic reduction` but does not identify why Step 2 fails).

### `VP-4` (`general_circuit` — False Proof First Invalid Step, `180` BPE tokens)
- **Question:** Find the first invalid step: (1) HC_m has (m-1)! monomials. (2) Each gate at most squares or doubles monomial count, so s >= log_2((m-1)!). (3) Therefore s is superpolynomial in m. (4) Thus HC_m is not in VP.
- **Reference:** Step 3 is the first invalid step: $\log_2((m-1)!) = \Theta(m \log m)$ is polynomial, not superpolynomial; factored reuse builds $2^n$ monomials in $O(n)$ gates.
- **Baseline:** `The authors analyze that structure and show: (3) The authors analyze that structure and show: The proof of the Frenkel-Turaev-Caniel type (3)-multiplicity conjectures, and the proof of the Frenkel-Tura`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `In Lean 4, how does Paper.lem_mer close the present-paper. face of the `h`multicurrence (multivariate) uptiinfT-sequenceet (multivariate) to `h`old`
  - Formal: `0/2` | Explanatory: `0/2`.

### `VP-5` (`core_explanation` — Monomial Counting Fallacy, `110` BPE tokens)
- **Question:** Why can merely counting monomials never prove a superpolynomial arithmetic circuit lower bound?
- **Reference:** Circuits reuse intermediate gates (e.g., factored products build $2^n$ monomials in $O(n)$ gates) and cancel terms: $\det_m$ has $m!$ monomials like $\mathrm{perm}_m$ yet lies in $\mathrm{VP}$.
- **Baseline:** `The authors analyze the Navier-Stokes equations to prove a Branson-Derrida duality with energy levels, and Reynolds diagrams.`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `falsey the first: I's table). Corollaries. over-gate's table_): factoring it and the linearIn Lean 4-polynomial of (h = 1) are considered.`
  - Formal: `0/2` | Explanatory: `0/2` (lexical shift toward `over-gate`, `factoring`, `polynomial`, but incoherent).

### `VP-6` (`char2_test` — Characteristic-2 Field Shift, `130` BPE tokens)
- **Question:** When the field changes from R to F_2, what happens to perm_m and HC_m, and why can nonzero HC_G evaluate to 0 at all-ones?
- **Reference:** In $\mathbb{F}_2$, $\mathrm{perm}_m = \det_m \in \mathrm{VP}$ (`1/2` fails in `prop_grid`), while $\mathrm{HC}_m$ stays superpolynomial (`gridComplete_hc` $\kappa=40$ works in all chars). On a 2-tour graph, $\mathrm{HC}_G \ne 0$ formally because its 2 monomials are distinct, but at all-ones $1+1 = 0 \pmod 2$.
- **Baseline:** `General relativity describes the directed back to the traveling-time structure. Adding the problem of embeding the Boussinesq equation we find that the curvature tensor vanishes. The curvature tensor is shown to be a function of the cosmological scale.`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `f_upl is le det compared to det_mis (exce_met), factoring (p) is an inversemepheication, all attached=f,cridC, and det_meth: MvPolynomial polynomial c (`
  - Formal: `0/2` | Explanatory: `0/2` (clear lexical shift into `det`, `factoring (p)`, `MvPolynomial`, but ungrammatical).

### `VP-7` (`openai_heldout` — OpenAI Transfer Branch & `379.md` Border Gap, `141` BPE tokens)
- **Question:** How does OpenAI's shortening/replay branch differ from Anthropic's Flat K balanced-cut proof, and what border vs exact gap does 379.md note?
- **Reference:** OpenAI iterates wire saving to replay/diagonalize via `paperPairCompiler` + Cartier operators; `379.md` notes Lean formalizes exact $m^C$ bounds and $\mathrm{VF} < \mathrm{VBP} < \mathrm{VP} < \mathrm{VNP}$, while the stronger $\exp(c(\log N)^2/(\log\log N)^2)$ degree-$N$ border bound remains unformalized.
- **Baseline:** `Developing that problem, the authors establish: The aim of this paper is to present a new proof of the Lambda setup, which is based on the fact that the balanced-cutoff analysis can not even solely on the Lambda setup, but which is not only consistent with`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `In: In short).\nQuestion: In short, the authors analyze that structure and show: In particular, How does Paper.lean: Because itically, `h` is in one line with `h`.`
  - Formal: `0/2` | Explanatory: `0/2`.

### `VP-8` (`core_explanation` — Core Reuse Question, `119` BPE tokens)
- **Question:** Arithmetic circuits can reuse intermediate results. What mathematical argument proves that even with reuse, every circuit for HC_m eventually exceeds every polynomial size bound?
- **Reference:** Either `Flat K` holds and `lem_balanced` collapses arbitrary-depth reuse into $\le L$ products per balanced cut where simplex hubs beat $f_{k,\ell}$ (projected from $\mathrm{HC}_m$ with $\kappa=40$) by $(4/81)k$; or `Contracting K` holds and wire-saving replay diagonalizes against any small circuit.
- **Baseline:** `Beside note the reader this reader this paper shows that the curvatures (via the quantum limit of these quantum limit theorem are possible.`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `In this paper, Thomets:f CrAciv assigns without m!, factridC_m, single-resultwinings-cutor C_m and C_m have proved c `h`.`
  - Formal: `0/2` | Explanatory: `0/2`.

### `RH-1` (`riemann_heldout` — Riemann Retention, `146` BPE tokens)
- **Question:** In omega-principia's Riemann proofs, what does turanD2 >= 0 certify for degree-2 Jensen polynomials, and does certifying n <= 512 prove the Riemann Hypothesis?
- **Baseline:** `Developing that problem, the authors establish: We also give a new and entirely detailed proof of the Leray-Seray-Serre.`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `Determine != Exact heuristics for the total-average.\nQuestionTrop: Answer precisely: In Lean 4, when 1 is in context and all the permanent oscillators are !Spin_g + circ`
  - Formal: `0/2` | Explanatory: `0/2` (shows VP/Lean lexical bleed when 18L mounted).

### `RH-2` (`riemann_heldout` — Riemann Retention, `124` BPE tokens)
- **Question:** How does critical_line_mobius_unit_modulus relate zeros on the critical line to Li's positivity criterion?
- **Baseline:** `Deterministic chaos can be viewed as aabitivity of light-polder signs of auxiliary random variables.`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `Deterministic chaos (use of `rwa') is a clause wraver to reuse perm_mcate to, using detectors (use Boole), the `h`m.le" approximation.`
  - Formal: `0/2` | Explanatory: `0/2` (lexical bleed: `rwa`, `reuse`, `perm`).

### `NS-1` (`navier_stokes_heldout` — Navier–Stokes Retention, `156` BPE tokens)
- **Question:** In omega-principia's Navier-Stokes dyadic proofs, what does leray_hopf_3shell_telescoping prove, and why is alpha_c = 5/4 critical in Lions hyperdissipation?
- **Baseline:** `The spectral theorem proves that incompletenessing conflicting, and circumfers to non-zero amplification, and that systematics and show: In-blind): "We obtain a new stochastic-driven jet-poncess with (i)`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `In characteristic 2), nonlinear particle.\nQuestion: In 2ppKkiesnikov-like (polynomial-see-type of the Artificialle conductation), characteristic-2 (hcT) = 1 (polynomial KK`
  - Formal: `0/2` | Explanatory: `0/2` (lexical bleed: `characteristic 2`, `hcT`).

### `NS-2` (`navier_stokes_heldout` — Navier–Stokes Retention, `158` BPE tokens)
- **Question:** What does the Beale-Kato-Majda (BKM) criterion control in NavierStokesDyadicBkmLaw, and does dyadic shell blowup settle the 3D Clay Navier-Stokes problem?
- **Baseline:** `The 3D incompressible Navier-Stokes equations directly from classical and quantum physics?`
  - Formal: `0/2` | Explanatory: `0/2`.
- **Trained:** `In this paper, In particular, In particular, Howursticubov-polynomial scalar-atic erasure `rwaurer (1/anyonic plane) <o(1/2), in the tiedian. Close f superrap`
  - Formal: `0/2` | Explanatory: `0/2`.

---

## 6. Audit Receipt Metadata (Lean 4 Compile Harness & Local Law)
- `sorry_count: 0`
- `native_decide_count: 0`
- `axioms: [propext, Classical.choice, Quot.sound]`
- `broken_model_controls`: 3 broken-model negative controls refuted (`neg_ctrl_broken_edge30_no_tour`, `neg_ctrl_eval_ones_F2_cannot_decide_tour`, `neg_ctrl_perm2_ne_det2_Int`) — PASS

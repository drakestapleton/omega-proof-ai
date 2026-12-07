#!/usr/bin/env python3
"""
Build the VP != VNP proof-understanding training corpus (strictly Anthropic Flat-K branch
+ worked 4-vertex graph + general proof-critique templates + 25% Arboris base rehearsal)
and run a strict zero-leakage overlap audit against eval_suite.jsonl.
"""
import json
import os
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVAL_PATH = ROOT / "eval_suite.jsonl"
OVERLAP_MD = ROOT / "overlap_audit.md"

FORBIDDEN_HELD_OUT_TERMS = [
    "separation_lower_bound",
    "paperPairCompiler",
    "corollary12",
    "strict_inclusions",
    "Valiant.Project",
    "explicit_complete_family",
    "FixedPaperPairCompiler",
    "FixedProgramDiagonal",
    "Cartier",
    "strict shortening",
    "C_{D,m}",
    "379.md",
    "Pstar",
    "pstar_circuit_lower_bound",
    "VF F",
    "VBP F",
    "log log",
    "OAI.Computability",
    "OAI.Hierarchy",
]

REHEARSAL_BLOCKLIST = [
    "riemann", "jensen", "turan", "turán", "de bruijn", "newman", "li criterion", "mobius", "möbius",
    "navier", "stokes", "leray", "hopf", "lions", "beale", "kato", "majda", "bkm", "vorticity", "helicity",
    "valiant", "vnp", "permanent", "hamiltonian", "arithmetic circuit", "monomial", "strassen", "cat(0)",
]

# Core Anthropic Flat-K + worked-graph + proof-critique training records.
# Every record is strictly scoped to Anthropic's Flat K branch, Statement.lean,
# Paper/Flat.lean, Paper/Rate.lean, Paper/HcGrid.lean, Paper/Grids.lean, Paper/Transfer.lean,
# and our 4-vertex 2-tour worked example.
ANTHROPIC_FLAT_RECORDS = [
    # 1. Statement.Computes & gate model
    (
        "Anthropic Statement.lean: Computes f s is a list l : Nat -> MvPolynomial V R of s gates where each gate is X v, C a, l i + l j, or l i * l j with i, j < k.",
        "In Anthropic's Statement.lean, what counts toward the circuit size s in Computes f s?",
        "Every variable gate X v, constant gate C a, addition l i + l j, and multiplication l i * l j counts as one gate toward s. Arbitrary depth and arbitrary fan-out reuse of earlier gates i, j < k are allowed."
    ),
    (
        "Anthropic Statement.lean: Computes f s allows arbitrary constants C a and binary + and * gates over CommSemiring R, with variables and constants counted.",
        "How does Anthropic's Statement.Computes represent subtraction when only + and * are listed?",
        "Subtraction l i - l j is realized using a constant gate C (-1), a multiplication C (-1) * l j, and an addition l i + (C (-1) * l j), adding only a constant number of gates."
    ),
    (
        "Anthropic Statement.lean: Approximates f s means a circuit of size s over LaurentSeries F computes q = f + eps * g with no negative powers of eps and eps^0 coefficient equal to f.",
        "What is the difference between exact Computes and border Approximates in Anthropic's Statement.lean?",
        "Computes requires the s-gate circuit over F to output f identically. Approximates allows constants in LaurentSeries F (powers of eps) so the circuit computes q = f + eps * g whose eps^0 coefficient equals f and negative-power coefficients vanish."
    ),
    (
        "Anthropic Statement.lean: Beyond c m s means (m : R)^(c * (logb 2 m)^(1/3)) < s. MainTheorem quantifies exists c > 0, forall p, exists m0, forall F [CharP F p], forall m >= m0.",
        "In Anthropic's MainTheorem, what does the threshold m0 depend on?",
        "The constant c = 1/1600^2 is absolute and independent of characteristic, while the threshold m0 depends only on the field characteristic p and not on the specific field F."
    ),
    # 2. Characteristic transfer (lem_transfer)
    (
        "Anthropic Paper/Transfer.lean: lem_transfer lifts a size-s circuit over any field F of char p for an integer polynomial q to a size-s circuit over an algebraically closed field KK of char p.",
        "Why does Paper.lem_transfer let the lower bound hold uniformly over every field F of characteristic p?",
        "Because HC_m and perm_m have integer coefficients, specializing the finitely generated subring of circuit constants into one fixed algebraically closed field K of characteristic p preserves circuit size s, so m0 depends only on p."
    ),
    (
        "Anthropic Paper/Transfer.lean: lem_transfer_approx cuts off LaurentSeries constants to LaurentPolynomial KK before specializing to the algebraically closed field KK.",
        "How does Paper.lem_transfer_approx extend characteristic transfer to border complexity?",
        "It first truncates LaurentSeries constants to LaurentPolynomial coefficients and then specializes the finitely generated ring of coefficients into the algebraically closed field K of characteristic p while keeping size s."
    ),
    # 3. Prices, CAT(0), Flat K
    (
        "Anthropic Paper/Prices.lean & Curvature.lean: IsPrice K w is a limit of scaled Strassen spectral wire exponents s * phi.e u v. Every price pulls back from a CAT(0) metric space.",
        "What geometric property do all Strassen spectral prices over K satisfy in Paper/Curvature.lean?",
        "Every price is a pseudometric that pulls back from a CAT(0) nonpositively curved metric space, so it satisfies the Reshetnyak four-point quadrangle inequality and rank subadditivity D(i+j)^2 <= D(i)^2 + D(j)^2."
    ),
    (
        "Anthropic Paper/Alternative.lean: Flat K means every finite subset of every Euclidean space with its Euclidean metric is a price over K.",
        "What does the Flat K hypothesis assert in Anthropic's proof?",
        "Flat K asserts that every finite Euclidean metric space is a valid Strassen spectral price over K, allowing us to place wire terminals at regular simplex vertices in R^k."
    ),
    # 4. Defeating reuse & arbitrary depth via lem_balanced
    (
        "Anthropic Paper/Flat.lean: lem_balanced proves that for any L-gate circuit computing P, its block-multilinear part linearPart P splits into at most L products linearIn S (g S d) * linearIn S^c (q S d) for each balanced cut k <= 3|S| <= 2k.",
        "How does Paper.lem_balanced handle arbitrary circuit depth and intermediate-result reuse?",
        "By induction on the L gates (dec_gate), every block-multilinear derivation passes through a first gate d whose block-subset S lies in the balanced range k/3 <= |S| <= 2k/3. All downstream reuses of gate d on S merge into one linear context factor q S d on S^c, yielding at most L products per balanced cut."
    ),
    (
        "Anthropic Paper/Flat.lean: lem_balanced works over any CommSemiring R, including LaurentSeries K for approximating circuits.",
        "Why does Paper.lem_balanced apply unchanged to border circuits as well as exact circuits?",
        "Because lem_balanced is proved over an arbitrary CommSemiring R using only ring addition and multiplication, it applies verbatim when R = LaurentSeries K."
    ),
    (
        "Anthropic Paper/Flat.lean: fkl K k l has k blocks of 2^((k-1)*l) variables encoding l-bit pairwise wire equality across all pairs of k parties.",
        "What is the intermediate hard polynomial f_{k,l} in Anthropic's Flat K branch?",
        "f_{k,l} is a block-multilinear polynomial over k variable blocks whose tensor on the k(k-1) ends is the product of (k choose 2) identity wires of dimension 2^l, enforcing l-bit equality between every pair of parties."
    ),
    (
        "Anthropic Paper/Rate.lean: prop_flat_rate_direction proves |t_A| >= (2/9)k^(3/2) for any balanced cut k <= 3|A| <= 2k, and prop_flat_rate_lengths routes ends through hubs +/- o saving (4/81)k wire length.",
        "How does the simplex hub placement show that f_{k,l} violates the balanced-cut property of small circuits?",
        "Placing the k parties at simplex vertices +/- (1/2)e_a in R^k (valid under Flat K), every balanced cut has cut-wire resultant |t_A| >= (2/9)k^(3/2). Displacing two hubs +/- o along t_A saves (4/81)k wire length, so each balanced product falls short of f_{k,l} by 2^(-Omega(l*k^(3/2))), forcing 2^(l*k^(3/2)/16) <= 5s."
    ),
    (
        "Anthropic Paper/HcGrid.lean & Grids.lean: gridComplete_hc proves kappa = 40 over every field F (no division by 2), while prop_grid for perm proves kappa = 3 when 1/2 exists (p != 2).",
        "How does Anthropic transfer the lower bound from f_{k,l} to the Hamiltonian-cycle polynomial HC_m and account for input size?",
        "f_{k,l} is a clause sum with at most k^3 * l * 2^(k*l) literals. By gridComplete_hc (kappa=40, valid in all characteristics), f_{k,l} is an affine projection of HC_m whenever m >= 40 * k^3 * l * 2^(k*l), multiplying circuit size by at most 5. Choosing k = r^2 and l = 100r with r ~ (log2 m)^(1/3) gives s > m^((1/1600^2)*(log2 m)^(1/3))."
    ),
    (
        "Anthropic Paper/Grids.lean: prop_grid requires an element h with h * 2 = 1 (characteristic != 2). Paper/HcGrid.lean: gridComplete_hc needs no 1/2.",
        "Why does Anthropic's permanent lower bound exclude characteristic 2 while the Hamiltonian-cycle bound works over every field?",
        "In characteristic 2, 2 = 0 so -1 = 1 and the permanent equals the determinant, placing it inside VP; accordingly prop_grid requires 1/2. For HC_m, gridComplete_hc uses only 0/1/affine gadgets without 1/2, so the lower bound holds in characteristic 2 too."
    ),
    # 5. Worked 4-vertex 2-tour graph & 3 tasks
    (
        "Worked graph G: V={0,1,2,3}, E={(0,1),(1,2),(2,3),(3,0),(0,2),(2,1),(1,3)}. Tours: C1 = 0->1->2->3->0 and C2 = 0->2->1->3->0. HC_G = x01*x12*x23*x30 + x02*x21*x13*x30.",
        "On the 4-vertex 7-edge digraph G with two tours, what are HC_G(1) over Z and over F_2, and why is HC_G still nonzero over F_2?",
        "Over Z, HC_G(1) = 1 + 1 = 2. Over F_2, HC_G(1) = 1 + 1 = 0 mod 2 because two tours cancel mod 2. Yet as a formal polynomial in F_2[x], HC_G is strictly nonzero because its two monomials have distinct edge variables and cannot cancel; setting x_{0,2}=0 and other edges to 1 evaluates to 1 in F_2."
    ),
    (
        "Three tasks for Hamiltonian cycles: (1) computing the formal polynomial HC_m(X), (2) deciding if a tour exists (DHC), (3) returning a concrete tour witness (what Omega's tour solver does).",
        "Which Hamiltonian-cycle task does VP != VNP cover, and what does it tell us about Omega's tour solver?",
        "VP != VNP covers only Task 1: computing the formal multivariate polynomial HC_m(X) (or border approximation) by an arithmetic circuit. It does not cover Task 2 (Boolean existence) or Task 3 (Omega's exact branch-and-bound witness solver), which use non-algebraic branching, cuts, and contractions."
    ),
    (
        "Three tasks: formal polynomial HC_m(X) vs Boolean decision DHC vs witness search. Over F_2, all-ones evaluation of a 2-tour graph is 0, matching a 0-tour graph.",
        "What additional reduction would be needed to draw a lower-bound conclusion about Omega's Boolean tour solver from VP != VNP?",
        "One would need a polynomial-overhead reduction converting a non-algebraic Boolean decision or witness-search solver into an arithmetic circuit computing the formal multivariate polynomial HC_m(X) (or proving P != NP directly in the Boolean circuit model)."
    ),
    # 6. Why monomial counting fails
    (
        "Example: (x_1 + y_1)*(x_2 + y_2)*...*(x_n + y_n) has 2^n monomials but O(n) gates. Determinant det_m has m! monomials (same as perm_m) yet lies in VP.",
        "Why does counting the number of monomials in a polynomial fail to prove a circuit lower bound?",
        "First, circuits reuse intermediate gates: factoring or repeated squaring produces 2^n monomials in O(n) gates. Second, circuits use cancellation: det_m has m! monomials just like perm_m, yet Berkowitz's algorithm computes det_m with a polynomial-size arithmetic circuit."
    ),
    (
        "Determinant vs permanent: both sum over all m! permutations, but det_m has signs (-1)^sgn(sigma) and poly-size circuits, while perm_m is hard outside char 2.",
        "Give a concrete polynomial with m! monomials that still has a polynomial-size arithmetic circuit.",
        "The m x m determinant det_m has m! distinct monomials, the exact same monomial count as the permanent, yet it has a division-free polynomial-size arithmetic circuit (e.g. via Berkowitz's algorithm) using gate reuse and cancellation."
    ),
    # 7. Proof-critique & false-proof patterns (strictly on Anthropic / general concepts)
    (
        "False proof check: (1) det_m has m! monomials. (2) Any polynomial with m! monomials needs superpolynomial circuits. (3) Hence det_m is not in VP.",
        "Locate the first invalid step in the false proof claiming det_m is not in VP because it has m! monomials.",
        "The second claim fails first: exponential monomial count does not force superpolynomial circuit size because gates reuse intermediate subexpressions and cancel terms, as in Berkowitz's polynomial-size circuit for det_m."
    ),
    (
        "False proof check: (1) Over F_2, HC_G(1) = 0 on a 2-tour graph. (2) Therefore HC_G is the zero polynomial in F_2[x]. (3) Hence HC_m has trivial size 1 over F_2.",
        "Locate the first invalid step in the false proof claiming HC_G is the zero polynomial over F_2.",
        "The flaw enters at claim (2): vanishing at the single all-ones point mod 2 never makes a formal polynomial zero, since distinct tour monomials cannot cancel in F_2[x]."
    ),
    (
        "False proof check: (1) Paper.prop_grid encodes clause sums into perm_S using h = 1/2. (2) Apply prop_grid over F_2 to get a perm lower bound in char 2. (3) Hence perm is not in VP(F_2).",
        "Locate the first invalid step in the false proof applying Paper.prop_grid over F_2.",
        "Claim (2) is invalid because Paper.prop_grid requires an inverse h of 2 (2*h = 1), which fails in characteristic 2 where 2 = 0 and perm_m coincides with det_m."
    ),
    # 8. Lean 4 tactic & inference templates (strictly Anthropic lemmas & general Mathlib patterns)
    (
        "Anthropic Paper/Fields.lean: theorem two_ne_zero_of_char (K : Type) [Field K] (p : Nat) [CharP K p] (hp : p = 0 \\/ p.Prime) (h2 : p != 2) : (2 : K) != 0.",
        "In Lean 4, which CharP lemma reduces ((2 : Nat) : K) = 0 to p dividing 2 in two_ne_zero_of_char?",
        "Use `rw [CharP.cast_eq_zero_iff K p] at h3`, then split `rcases hp with rfl | hp`: for p = 0 `simp at h3`, and for prime p `exact h2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).1 h3)`."
    ),
    (
        "Lean 4 MvPolynomial: to prove a formal polynomial P over ZMod 2 is nonzero, evaluate at an assignment w where eval w P = 1 != 0.",
        "In Lean 4, how do you prove `hcG4 (ZMod 2) != 0` from `hcG4_eval_isolate_F2 : MvPolynomial.eval isolateTour1F2 (hcG4 (ZMod 2)) = 1`?",
        "Introduce `h : hcG4 (ZMod 2) = 0`, apply `have hev := congrArg (MvPolynomial.eval isolateTour1F2) h`, rewrite with `rw [hcG4_eval_isolate_F2, map_zero] at hev`, and close with `exact one_ne_zero hev`."
    ),
    (
        "Lean 4 equivalence transport: given `h1 : P <-> Q`, `h2 : Q = R`, `h3 : R <-> S`, chain them with `Iff.trans` and `Iff.of_eq`.",
        "In Lean 4, how do you chain an equivalence `A <-> B`, an equality `B = C`, and an equivalence `C <-> D` into `A <-> D`?",
        "Use `h1.trans ((Iff.of_eq h2).trans h3)` to transport `A <-> B` across `Iff.of_eq h2 : B <-> C` and `h3 : C <-> D`."
    ),
    (
        "Lean 4 rewriting with hypotheses: `rwa [thm_eq, arith_lem]` rewrites the goal and closes it with an assumption `h`.",
        "In Lean 4, when `h : A < s` is in context and `eq1 : B = A`, how do you prove `B < s` in one line?",
        "Use `rwa [eq1]` (or `rwa [eq1, one_div_mul_eq_div]` if an extra algebraic normalization is needed) to rewrite the goal to `A < s` and immediately close it with `h`."
    ),
]

# Paraphrase variants so the 30M model generalizes across question phrasings without memorizing one string
QUESTION_PREFIXES = [
    "",
    "Briefly explain: ",
    "Answer precisely: ",
    "From the context, ",
]


def load_eval_suite():
    items = []
    with open(EVAL_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def ngrams(text: str, n: int = 8):
    toks = re.findall(r"[A-Za-z0-9_]+", text.lower())
    if len(toks) < n:
        return set()
    return {" ".join(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def load_rehearsal_records(rehearsal_src_paths, max_records: int):
    records = []
    for p in rehearsal_src_paths:
        if not os.path.exists(p):
            continue
        with open(p, "rb") as f:
            raw = f.read().decode("utf-8", errors="ignore")
        # Split on User:
        chunks = raw.split("User: ")
        for ch in chunks[1:]:
            if "\nAssistant:" not in ch:
                continue
            q, a = ch.split("\nAssistant:", 1)
            q = q.strip().replace("\x00", "")
            a = a.split("\x00")[0].strip()
            if len(q) < 15 or len(a) < 30 or len(q) + len(a) > 650:
                continue
            low = (q + " " + a).lower()
            if any(bad in low for bad in REHEARSAL_BLOCKLIST):
                continue
            if any(bad.lower() in low for bad in FORBIDDEN_HELD_OUT_TERMS):
                continue
            # Native helix_mathphys dialogue format
            records.append(f"User: Context: General mathematics and physics background.\nQuestion: {q}\nAssistant: {a}")
            if len(records) >= max_records * 4:
                break
    rng = random.Random(42)
    rng.shuffle(records)
    return records[:max_records]


def main():
    rng = random.Random(42)
    eval_items = load_eval_suite()

    # Build expanded Anthropic Flat-K training set (clean variations, 90/10 train/val split)
    train_vp = []
    val_vp = []
    for idx, (ctx, q, a) in enumerate(ANTHROPIC_FLAT_RECORDS):
        for p_idx, pref in enumerate(QUESTION_PREFIXES):
            q_var = f"{pref}{q}" if pref else q
            rec = f"User: Context: {ctx}\nQuestion: {q_var}\nAssistant: {a}"
            if p_idx == 3 and idx % 4 == 0:
                val_vp.append(rec)
            else:
                train_vp.append(rec)

    # Repeat core domain records (default 1x for fcache since trainfc loops epochs over cached windows)
    # and mix 25% Arboris base rehearsal
    repeats = int(os.environ.get("VPVNP_REPEATS", "1"))
    train_vp_rep = train_vp * repeats
    n_rehearsal = max(1, len(train_vp_rep) // 3)  # ~25% of total corpus

    rehearsal_paths = [
        "/home/drakestapleton/work/helix-mathphys/corpora_v2/strand_bridge_v4.bin",
        "/home/drakestapleton/work/helix-mathphys/corpora_v2/strand_dialogue_v2.bin",
    ]
    rehearsal = load_rehearsal_records(rehearsal_paths, n_rehearsal)

    all_train = train_vp_rep + rehearsal
    rng.shuffle(all_train)

    out_dir = Path(os.environ.get("VPVNP_OUT_DIR", str(ROOT / "corpus_out")))
    out_dir.mkdir(parents=True, exist_ok=True)

    train_txt = out_dir / "train_vpvnp.txt"
    val_txt = out_dir / "val_vpvnp.txt"
    with open(train_txt, "wb") as f:
        for rec in all_train:
            f.write((rec + "\n\x00").encode("utf-8"))
    with open(val_txt, "wb") as f:
        for rec in val_vp:
            f.write((rec + "\n\x00").encode("utf-8"))

    # Strict Overlap & Zero-Leakage Audit
    full_train_text = "\n".join(all_train)
    full_train_low = full_train_text.lower()
    train_8grams = ngrams(full_train_text, 8)

    forbidden_hits = {}
    for term in FORBIDDEN_HELD_OUT_TERMS:
        cnt = full_train_low.count(term.lower())
        if cnt > 0:
            forbidden_hits[term] = cnt

    eval_overlaps = []
    for item in eval_items:
        q_exact = item["question"].lower() in full_train_low
        q_8 = len(ngrams(item["question"], 8) & train_8grams)
        r_8 = len(ngrams(item["reference"], 8) & train_8grams)
        eval_overlaps.append({
            "id": item["id"],
            "branch": item["branch"],
            "q_exact_match": q_exact,
            "q_8gram_hits": q_8,
            "ref_8gram_hits": r_8,
        })

    audit_lines = [
        "# Overlap & Zero-Leakage Audit: Training Branch (Anthropic `Flat K`) vs. Evaluation Branch (OpenAI Nov 23/24 + Riemann/Navier–Stokes)",
        "",
        "## 1. Branch Partition & Conceptual Overlap Assessment",
        "",
        "| Dimension | Training Branch (Anthropic `Flat K`) | Held-Out Evaluation Branch (OpenAI Nov 23/24) | Shared Classical Background (Explicitly Noted) |",
        "| :--- | :--- | :--- | :--- |",
        "| **Proof Mechanism** | `Flat K` Euclidean simplex hub displacement (`(4/81)k` wire saving) + `Paper.lem_balanced` | Strict shortening of diameter cables `C_{D,m}` → iterated wire saving, RAM replay & diagonalization (`paperPairCompiler`, Cartier operators) | Strassen asymptotic spectrum / wire prices (`IsPrice`) |",
        "| **Target / Intermediate Family** | `Paper.fkl` (`k` blocks of `2^((k-1)l)` vars) → `hc` (`kappa=40`) & `perm` (`kappa=3`, `p != 2`) | Explicit VNP-complete `P n` (`2n` vars, degree `n`) + Nov 24 paths/trees/grids (`VF < VBP < VP < VNP`) | Valiant projection completeness for `HC` (all char) and `Perm` (`char != 2`) |",
        "| **Gate-Counting Model** | `Statement.Computes`: variables `X v` & constants `C a` count as gates; binary `+`, `*` | `Valiant.Project.Computes`: variables & scalars are **free**; binary `+`, `-`, `*` | Nonuniform arbitrary-depth DAGs with arbitrary fan-out reuse |",
        "| **Quantitative Bound & Border Model** | `m^((1/1600^2)*(log2 m)^(1/3))` exact & all-degree `LaurentSeries` border (`Approximates`) | Paper: `exp(Omega((log n)^(5/4)))` (Nov 23) & `exp(c*(log N)^2/(log log N)^2)` (Nov 24) degree-N border; Lean: exact `n^C`/`m^C`, `VF < VBP < VP < VNP`, `2^(c*(log2 n)^(5/4))` for `Pstar` | Superpolynomial lower bounds over every field, characteristic-dependent threshold |",
        "",
        "## 2. Corpus Composition",
        f"- **Anthropic `Flat K` + worked-graph records (unique):** `{len(train_vp)}` train, `{len(val_vp)}` val",
        f"- **Repeated domain records (6x):** `{len(train_vp_rep)}`",
        f"- **Arboris base rehearsal records (`helix-mathphys/corpora_v2`, filtered):** `{len(rehearsal)}` ({100.0 * len(rehearsal) / max(1, len(all_train)):.1f}% of train)",
        f"- **Total NUL-delimited training records:** `{len(all_train)}` (`{train_txt.stat().st_size}` bytes)",
        "",
        "## 3. Automated Forbidden-Term Scan (OpenAI Held-Out Declarations & Concepts)",
        f"- **Forbidden terms checked:** `{len(FORBIDDEN_HELD_OUT_TERMS)}`",
        f"- **Hits in training corpus:** `{len(forbidden_hits)}` (`{forbidden_hits}`)",
        "",
        "## 4. Automated Prompt & 8-Gram Leakage Scan vs. `eval_suite.jsonl`",
        "",
        "| Eval ID | Branch | Exact Question Match | Question 8-gram Hits | Reference 8-gram Hits | Status |",
        "| :--- | :--- | :---: | ---: | ---: | :--- |",
    ]
    for row in eval_overlaps:
        status = "CLEAN" if (not row["q_exact_match"] and row["q_8gram_hits"] == 0 and row["ref_8gram_hits"] == 0) else "CHECK"
        audit_lines.append(
            f"| `{row['id']}` | `{row['branch']}` | `{row['q_exact_match']}` | `{row['q_8gram_hits']}` | `{row['ref_8gram_hits']}` | **{status}** |"
        )

    OVERLAP_MD.write_text("\n".join(audit_lines) + "\n", encoding="utf-8")
    print(f"CORPUS_BUILT train_recs={len(all_train)} val_recs={len(val_vp)} rehearsal={len(rehearsal)} forbidden_hits={len(forbidden_hits)}")
    for row in eval_overlaps:
        if row["q_exact_match"] or row["q_8gram_hits"] > 0 or row["ref_8gram_hits"] > 0:
            print("OVERLAP_WARNING:", row)


if __name__ == "__main__":
    main()

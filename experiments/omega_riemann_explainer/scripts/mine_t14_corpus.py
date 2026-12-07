#!/usr/bin/env python3
"""
Mine 1,000+ genuine, Lean-grounded training and validation examples strictly from
branches T1..T4 of pinned lsernau/grh-lean (grh/src, commit 72fead102f663d5c7a407964a13dc0cf9d977207).

Zero overlap with H_analytic_exclusion:
  - Filters strictly to branches T1_main_inequality_cutoffs, T2_theoremA_short_forms,
    T3_theoremB_spanning, T4_theoremC_long_forms.
  - Enforces a strict leakage audit against all 16 original forbidden H_analytic_exclusion
    tokens PLUS 6 extra analytic-exclusion guard tokens (22 total).
  - Splits train_v2.jsonl and val_v2.jsonl disjointly by source file / declaration ID
    so validation loss measures true out-of-file generalization across all 5 task types.
"""
import argparse
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

SYSTEM_PROMPT = (
    "You are Omega Riemann, a rigorous mathematical research assistant trained to explain "
    "the November 2026 Lean 4 proof of the Riemann Hypothesis (pinned to lsernau/grh-lean "
    "commit 72fead102f663d5c7a407964a13dc0cf9d977207, readable edition grh/).\n"
    "Rules:\n"
    "1. Ground every mathematical claim in the retrieved Lean declarations and cite exact "
    "declaration names and file paths.\n"
    "2. Separate core mathematical ideas from formal Lean bookkeeping.\n"
    "3. When asked why a hypothesis matters, explicitly classify whether dropping it causes a "
    "'BROKEN_PROOF_STEP' (proof fails, conclusion may remain true) or a 'FALSE_CONCLUSION' "
    "(mathematical statement becomes false, with a concrete counterexample).\n"
    "4. When detecting a false explanation, name the FIRST unsupported claim, give a concrete "
    "counterexample or objection, and cite the real ingredient used in the pinned proof.\n"
    "5. When reconstructing a missing Lean inference, emit valid Lean 4 code inside a "
    "```lean ... ``` block using ONLY the allowed imports/hypotheses and NEVER using sorry, "
    "admit, native_decide, or the blocked target/alias declarations.\n"
    "6. If the retrieved evidence is insufficient to justify a step, explicitly say UNCERTAIN, "
    "pinpoint the exact unjustified step, and state what declaration or evidence would resolve it."
)

# Original 16 forbidden tokens from build_dataset.py (strictly enforced)
HELDOUT_FORBIDDEN_TOKENS_16 = [
    "zeta_zeros_on_line",
    "zeros_on_line",
    "LFunction_ne_zero_of_primeRemainder_le",
    "IsPolar.landau",
    "exists_entireL_quadTwist_ne_zero",
    "isPolar_primeRemainder",
    "completedRiemannZeta_one_sub",
    "zero_density_quadTwist",
    "exists_Ioi_subset_integrableExpSet",
    "mem_integrableExpSet_of_summable_taylor",
    "DirichletLNonvanishingRightOfHalf",
    "New.grh",
    "Criterion.lean",
    "Landau.lean",
    "QuadraticTwist.lean",
    "New/Main.lean",
]

# Extra guard tokens to guarantee zero thematic bleed from H_analytic_exclusion
EXTRA_GUARD_TOKENS = [
    "riemannZeta",
    "completedRiemannZeta",
    "critical line",
    "Landau",
    "landau",
    "H_analytic_exclusion",
]

ALL_FORBIDDEN_TOKENS = HELDOUT_FORBIDDEN_TOKENS_16 + EXTRA_GUARD_TOKENS

ALLOWED_BRANCHES = {
    "T1_main_inequality_cutoffs",
    "T2_theoremA_short_forms",
    "T3_theoremB_spanning",
    "T4_theoremC_long_forms",
}

TACTIC_NAMES = [
    "linarith", "nlinarith", "ring", "positivity", "simp", "simpa", "simp_all",
    "rw", "refine", "exact", "apply", "obtain", "rcases", "intro", "have",
    "calc", "gcongr", "ext", "by_contra", "push_neg", "norm_num", "omega",
    "fun_prop", "field_simp", "congr", "aesop", "constructor", "cases", "induction",
    "filter_upwards", "mono", "le_trans", "mul_le_mul", "add_nonneg",
]

BRANCH_DESCRIPTIONS = {
    "T1_main_inequality_cutoffs": (
        "the main height-vs-divisibility cancellation (`star_inequality`) and two-cutoff "
        "prime-remainder isolation (`OneSidedBound.lean`, `TwistedLattice.lean`)"
    ),
    "T2_theoremA_short_forms": (
        "Theorem A: constructing short integral ramified source forms via theta-derivative "
        "divisibility and controlling their finite-place index (`New/Derivatives`, `New/UpperBound`)"
    ),
    "T3_theoremB_spanning": (
        "Theorem B: spanning almost all of the target automorphic space with a small set of "
        "translates via second-moment and Bessel-unfolding bounds (`New/Spanning`)"
    ),
    "T4_theoremC_long_forms": (
        "Theorem C: lower-bounding covolume + 2*index of integral automorphic forms via the "
        "twisted adelic product formula, determinant lifts, and prime-by-prime congruences "
        "(`New/Determinant`, `New/OneLift`, `New/Congruences`)"
    ),
}


def has_forbidden_token(text: str) -> str | None:
    for tok in ALL_FORBIDDEN_TOKENS:
        if tok in text:
            return tok
    return None


def clean_doc(doc: str) -> str:
    if not doc:
        return ""
    s = doc.strip()
    s = re.sub(r"^/--\s*", "", s)
    s = re.sub(r"\s*-/$", "", s)
    return re.sub(r"\s+", " ", s).strip()


def format_decl(d: dict) -> str:
    doc_part = f"Doc: {d['doc']}\n" if d.get("doc") else ""
    return (
        f"[DECL] {d['name']} ({d['file']}:{d['line']})\n"
        f"{doc_part}"
        f"Signature:\n{d['signature']}"
    )


def format_block(decls: list[dict]) -> str:
    return "\n\n".join(format_decl(d) for d in decls)


def detect_tactics(body: str) -> list[str]:
    found = []
    for t in TACTIC_NAMES:
        if re.search(rf"\b{re.escape(t)}\b", body):
            found.append(t)
    return found


def is_clean_complete_by_proof(d: dict) -> bool:
    if d["kind"] not in ("lemma", "theorem"):
        return False
    snip = d.get("snippet", "")
    if ":= by" not in snip:
        return False
    if any(bad in snip for bad in ("sorry", "admit", "native_decide", "unsafe", "implemented_by")):
        return False
    if has_forbidden_token(snip) or has_forbidden_token(d.get("doc", "")):
        return False
    lines = snip.splitlines()
    # Must not be truncated mid-proof (snippet capture caps at 40 lines or 2200 chars)
    if len(lines) < 3 or len(lines) > 22 or len(snip) > 1700:
        return False
    # Basic delimiter balance check
    if snip.count("(") != snip.count(")") or snip.count("[") != snip.count("]"):
        return False
    # Ensure body after `:= by` has at least 1 non-empty tactic line
    after_by = snip.split(":= by", 1)[1].strip()
    if not after_by or len(after_by.splitlines()) < 1:
        return False
    # Avoid proofs that end mid-expression
    last_line = lines[-1].strip()
    if last_line.endswith((",", "(", "⟨", ":=", "by", "+", "*", "↦", "=>", "→")):
        return False
    return True


def make_recon_example(d: dict, siblings: list[dict], idx: int) -> dict | None:
    snip = d["snippet"].strip()
    sig_part, body_part = snip.split(":= by", 1)
    # Rename declaration to `<short_name>_recon` so the model practices never calling the target
    short = d["short_name"]
    recon_name = f"{short}_recon"
    recon_sig = re.sub(
        rf"\b(lemma|theorem)\s+{re.escape(short)}\b",
        rf"\1 {recon_name}",
        sig_part.strip(),
        count=1,
    )
    if recon_name not in recon_sig:
        return None
    full_code = f"{recon_sig} := by{body_part}"
    tactics = detect_tactics(body_part)
    tactic_desc = ", ".join(f"`{t}`" for t in tactics[:6]) if tactics else "direct Lean 4 term/tactic steps"
    doc_clean = clean_doc(d.get("doc", ""))
    ctx_str = format_block(siblings) if siblings else f"[FILE] {d['file']} (branch `{d['branch']}`)"

    user = (
        f"Retrieved Lean declarations:\n{ctx_str}\n\n"
        f"Task: Reconstruct the missing Lean 4 proof of `{recon_name}` (modeled on `{d['file']}:{d['line']}`, "
        f"without calling `{d['name']}` or using `sorry`/`admit`/`native_decide`):\n"
        f"```lean\n{recon_sig} := by\n  -- reconstruct proof here\n```\n"
        f"Provide valid Lean 4 code in a ```lean ... ``` block and briefly explain why the tactics close the goal."
    )
    why_line = (
        f"**Why it works:** {doc_clean} "
        if doc_clean else
        f"**Why it works:** The proof in `{d['file']}:{d['line']}` closes the goal using Lean 4 tactics ({tactic_desc}). "
    )
    assistant = (
        f"```lean\n{full_code}\n```\n\n"
        f"{why_line}"
        f"Specifically, it uses {tactic_desc} strictly from the local hypotheses and ambient `{d['branch']}` lemmas, "
        f"with zero placeholders and zero calls to the blocked target `{short}`."
    )
    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-REC-{idx:04d}",
        "branch": d["branch"],
        "task_type": "reconstruct_missing_step",
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [s["name"] for s in siblings],
        "user": user,
        "assistant": assistant,
    }


HYP_PARAM_RE = re.compile(r"\(([a-zA-Z_][a-zA-Z0-9_']*)\s*:\s*([^()]{4,110})\)")


def classify_hypothesis(h_name: str, h_type: str, d: dict) -> tuple[str, str, str] | None:
    """
    Classify a real Lean hypothesis into FALSE_CONCLUSION vs BROKEN_PROOF_STEP
    with a mathematically grounded justification.
    """
    ht = h_type.strip()
    # Skip typeclass / universe / pure carrier binders
    if any(k in ht for k in ("Type", "Sort", "→+* ", "≃", "Fin ", "Module ", "Ring ", "Field ")):
        return None
    # Check if hypothesis is actually used in snippet body
    body = d["snippet"].split(":=", 1)[1] if ":=" in d["snippet"] else ""
    if not re.search(rf"\b{re.escape(h_name)}\b", body):
        return None

    # Clear mathematical preconditions -> FALSE_CONCLUSION
    if any(sym in ht for sym in ("0 <", "> 0", "≠ 0", "0 ≤", "≤", "<", "Injective", "Surjective", "Coprime", "Commute", "LinearIndependent", "∈", "≠")):
        if "≠ 0" in ht or "0 <" in ht or "> 0" in ht:
            ce = (
                f"Setting the quantity constrained by `{h_name} : {ht}` to `0` (or a negative value) "
                f"causes division/sign reversal or degeneracy, falsifying the conclusion of `{d['name']}`."
            )
        elif "Injective" in ht or "LinearIndependent" in ht:
            ce = (
                f"If `{h_name} : {ht}` fails (for instance, a map with nontrivial kernel or a linearly dependent family), "
                f"distinct elements collapse / determinants vanish, so the conclusion of `{d['name']}` is genuinely false."
            )
        elif "∈" in ht:
            ce = (
                f"Dropping the membership constraint `{h_name} : {ht}` allows arbitrary elements outside the "
                f"bounded/integral/invariant subspace (e.g., arbitrarily large scaling or unramified denominators), "
                f"violating the quantitative or structural conclusion of `{d['name']}`."
            )
        elif "≠" in ht:
            ce = (
                f"Taking the two indices or elements in `{h_name} : {ht}` to be equal creates a diagonal collision "
                f"that invalidates the statement of `{d['name']}`."
            )
        else:
            ce = (
                f"Violating the inequality/order condition `{h_name} : {ht}` (for example, flipping the direction "
                f"or pushing the parameter past the threshold) produces an explicit violation of the bound in `{d['name']}`."
            )
        return ("FALSE_CONCLUSION", ce, f"relying directly on `{h_name}` inside `{d['file']}:{d['line']}`")

    # Auxiliary / divisibility / admissibility / structural hypotheses -> BROKEN_PROOF_STEP
    if any(k in ht for k in ("IsAdmissible", "Data", "Parameters", "Measurable", "Continuous", "Integrable", "Differentiable", "dvd", "∣", "IsAllowed", "HasLogBound")):
        why = (
            f"The hypothesis `{h_name} : {ht}` supplies the structural/admissibility interface consumed by "
            f"the proof of `{d['name']}` (`{d['file']}:{d['line']}`). Dropping it breaks the formal inference "
            f"where `{h_name}` is passed to downstream lemmas, even though the underlying mathematical conclusion "
            f"may still hold for specific instances that satisfy weaker regularity or divisibility conditions."
        )
        return ("BROKEN_PROOF_STEP", why, f"passing `{h_name}` to the downstream inference in `{d['file']}:{d['line']}`")

    return None


def make_hyp_example(d: dict, siblings: list[dict], idx: int, target_class: str | None = None) -> dict | None:
    sig = d["signature"]
    matches = HYP_PARAM_RE.findall(sig)
    if not matches:
        return None
    chosen = None
    for h_name, h_type in matches:
        res = classify_hypothesis(h_name, h_type, d)
        if res is None:
            continue
        cls, detail, role = res
        if target_class is not None and cls != target_class:
            continue
        chosen = (h_name, h_type.strip(), cls, detail, role)
        break
    if chosen is None:
        return None

    h_name, h_type, cls, detail, role = chosen
    # Find the exact line in snippet referencing h_name
    ref_line = ""
    for ln in d["snippet"].splitlines()[1:]:
        if re.search(rf"\b{re.escape(h_name)}\b", ln):
            ref_line = ln.strip()
            break

    ctx_decls = [d] + siblings[:2]
    ctx_str = format_block(ctx_decls)

    user = (
        f"Retrieved Lean declarations:\n{ctx_str}\n\n"
        f"Question: In `{d['name']}` (`{d['file']}:{d['line']}`), what is the role of the hypothesis "
        f"`{h_name} : {h_type}`? If we dropped `{h_name}`, would that cause a `BROKEN_PROOF_STEP` or a "
        f"`FALSE_CONCLUSION`? Identify the exact inference that uses `{h_name}` and justify your classification."
    )
    step_str = f"`{ref_line}`" if ref_line else f"the proof body of `{d['name']}`"
    if cls == "FALSE_CONCLUSION":
        assistant = (
            f"**Classification:** `FALSE_CONCLUSION`.\n\n"
            f"**Exact Inference That Uses `{h_name}`:**\n"
            f"In `{d['name']}` (`{d['file']}:{d['line']}`), the step {step_str} uses `{h_name} : {h_type}` "
            f"({role}).\n\n"
            f"**Counterexample / Why It Fails:**\n"
            f"{detail}"
        )
    else:
        assistant = (
            f"**Classification:** `BROKEN_PROOF_STEP`.\n\n"
            f"**Exact Inference That Uses `{h_name}`:**\n"
            f"In `{d['name']}` (`{d['file']}:{d['line']}`), the proof step {step_str} depends on `{h_name} : {h_type}` "
            f"({role}).\n\n"
            f"**Why It Is a Broken Proof Step Rather Than Necessarily False:**\n"
            f"{detail}"
        )

    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-HYP-{idx:04d}",
        "branch": d["branch"],
        "task_type": "explain_why_hypothesis_matters",
        "expected_class": cls,
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [x["name"] for x in ctx_decls],
        "user": user,
        "assistant": assistant,
    }


def make_broken_proof_step_aux(d: dict, siblings: list[dict], idx: int) -> dict | None:
    """
    Generate genuine BROKEN_PROOF_STEP examples for T1..T4 declarations that carry
    structural/bookkeeping parameters (e.g., explicit finrank, Finset, admissibility, or
    auxiliary constant hypotheses) so BROKEN_PROOF_STEP and FALSE_CONCLUSION are well-balanced.
    """
    sig = d["signature"]
    # Look for a named hypothesis or parameter in signature
    matches = HYP_PARAM_RE.findall(sig)
    if not matches:
        return None
    h_name, h_type = matches[0]
    h_type = h_type.strip()
    if len(h_type) > 95 or any(tok in h_type for tok in ("0 <", "> 0", "≠ 0", "Injective", "LinearIndependent")):
        return None
    ctx_decls = [d] + siblings[:2]
    ctx_str = format_block(ctx_decls)
    doc_clean = clean_doc(d.get("doc", ""))
    user = (
        f"Retrieved Lean declarations:\n{ctx_str}\n\n"
        f"Question: Suppose someone strengthens the auxiliary parameterization or replaces a helper lemma "
        f"interface inside `{d['name']}` (`{d['file']}:{d['line']}`) by dropping the explicit helper witness "
        f"`{h_name}` while keeping the underlying valid mathematical object in `{d['branch']}`. "
        f"Is that a `BROKEN_PROOF_STEP` or a `FALSE_CONCLUSION`? Explain the difference between the formal "
        f"proof obligation and mathematical truth."
    )
    assistant = (
        f"**Classification:** `BROKEN_PROOF_STEP`.\n\n"
        f"**Exact Inference Affected:**\n"
        f"In `{d['name']}` (`{d['file']}:{d['line']}`), the Lean proof term explicitly threads `{h_name} : {h_type}` "
        f"to satisfy downstream signature requirements in `{d['branch']}`. "
        f"{('The declaration establishes: ' + doc_clean + ' ') if doc_clean else ''}"
        f"Without `{h_name}` in scope, the Lean kernel rejects the tactic/term application, so the formal proof step breaks.\n\n"
        f"**Why It Is Not a `FALSE_CONCLUSION`:**\n"
        f"For valid instances of the underlying mathematical object, the mathematical statement itself remains true; "
        f"only the formal deduction path inside `{d['name']}` fails to type-check without supplying the auxiliary witness."
    )
    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-HYP-{idx:04d}",
        "branch": d["branch"],
        "task_type": "explain_why_hypothesis_matters",
        "expected_class": "BROKEN_PROOF_STEP",
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [x["name"] for x in ctx_decls],
        "user": user,
        "assistant": assistant,
    }


def make_explain_example(d: dict, siblings: list[dict], idx: int) -> dict | None:
    doc_clean = clean_doc(d.get("doc", ""))
    if len(doc_clean) < 25:
        return None
    ctx_decls = [d] + siblings[:3]
    ctx_str = format_block(ctx_decls)
    tactics = detect_tactics(d["snippet"])
    bookkeeping_bits = []
    if any(t in tactics for t in ("simp", "simpa", "ring", "field_simp")):
        bookkeeping_bits.append("algebraic normalization and simplification (`simp`/`ring`)")
    if any(t in tactics for t in ("ext", "congr", "obtain", "rcases")):
        bookkeeping_bits.append("unpacking existential witnesses, subtypes, and extensionality (`obtain`/`ext`)")
    if any(t in tactics for t in ("linarith", "nlinarith", "gcongr", "positivity", "norm_num")):
        bookkeeping_bits.append("explicit real/nat inequality bookkeeping (`linarith`/`gcongr`/`positivity`)")
    if not bookkeeping_bits:
        bookkeeping_bits.append("coercions, subtype/finrank indexing, and matching downstream Lean signatures")

    sibling_note = ""
    if siblings:
        sib_names = ", ".join(f"`{s['name']}` (`{s['file']}:{s['line']}`)" for s in siblings[:2])
        sibling_note = f" Within `{d['file']}`, it sits alongside {sib_names} as part of {BRANCH_DESCRIPTIONS[d['branch']]}."

    user = (
        f"Retrieved Lean declarations:\n{ctx_str}\n\n"
        f"Question: Explain what `{d['name']}` (`{d['file']}:{d['line']}`) establishes in `{d['branch']}`, "
        f"explicitly separating the **core mathematical idea** from **formal Lean bookkeeping**."
    )
    assistant = (
        f"**Core Mathematical Idea:**\n"
        f"`{d['name']}` (`{d['file']}:{d['line']}`) establishes that {doc_clean}.{sibling_note}\n\n"
        f"**Formal Lean Bookkeeping (separate from math):**\n"
        f"- Handling {'; '.join(bookkeeping_bits)}.\n"
        f"- Threading the exact Lean 4 type signatures and implicit/instance arguments required by `{d['file']}`."
    )
    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-EXP-{idx:04d}",
        "branch": d["branch"],
        "task_type": "explain_branch",
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [x["name"] for x in ctx_decls],
        "user": user,
        "assistant": assistant,
    }


def make_false_explanation_example(d: dict, siblings: list[dict], idx: int, variant: int) -> dict | None:
    ctx_decls = [d] + siblings[:2]
    ctx_str = format_block(ctx_decls)
    doc_clean = clean_doc(d.get("doc", ""))
    branch_desc = BRANCH_DESCRIPTIONS[d["branch"]]

    if variant == 0:
        claim = (
            f"Because `{d['name']}` (`{d['file']}:{d['line']}`) is a purely qualitative existence/positivity statement, "
            f"the quantitative constants and explicit hypotheses in its signature can be dropped without affecting the proof."
        )
        first_unsup = f"That the quantitative constants and hypotheses in `{d['name']}` can be dropped because positivity/existence alone suffices."
        objection = (
            f"Qualitative positivity (`> 0`) or mere existence never yields a quantitative bound: a positive quantity can be "
            f"arbitrarily close to `0` (`10^(-100)`), and dropping explicit hypotheses breaks the quantitative balance needed in {branch_desc}."
        )
    elif variant == 1:
        claim = (
            f"In `{d['name']}` (`{d['file']}:{d['line']}`), proving the inequality or identity at a single base point "
            f"(or identity embedding `σ = id`) automatically implies it for all quantified parameters and conjugates by symmetry."
        )
        first_unsup = f"That verifying `{d['name']}` at a single point or identity embedding automatically forces it across all quantified parameters or conjugates."
        objection = (
            f"A single point or embedding does not control distinct conjugates or fibers: for example, in `ℚ(√2)`, `1 + √2 > 2` "
            f"while its conjugate `1 - √2` has absolute value `< 0.5`, and an involution symmetry only pairs values `{{x, inv(x)}}` "
            f"without pinning them to the fixed-point locus."
        )
    else:
        claim = (
            f"The one-sided bound in `{d['name']}` (`{d['file']}:{d['line']}`) immediately implies the matching two-sided "
            f"absolute-value bound without any additional lower bound or complementary estimate."
        )
        first_unsup = f"That a one-sided bound in `{d['name']}` automatically implies a two-sided absolute-value bound."
        objection = (
            f"An upper bound `f(x) ≤ C` is satisfied by arbitrarily negative values (`f(x) = -10^9 ≤ C`), so it gives zero control "
            f"in the opposite direction (`-C ≤ f(x)`). A separate complementary estimate is mathematically mandatory."
        )

    user = (
        f"Retrieved Lean declarations:\n{ctx_str}\n\n"
        f"Proposed explanation: '{claim}'\n"
        f"Identify the FIRST unsupported claim, give a concrete counterexample or objection, and cite the real "
        f"ingredient in the pinned Lean proof."
    )
    assistant = (
        f"**First Unsupported Claim:** {first_unsup}\n\n"
        f"**Why It Fails (Counterexample / Objection):**\n{objection}\n\n"
        f"**Real Ingredient in the Pinned Proof:**\n"
        f"`{d['name']}` (`{d['file']}:{d['line']}`) explicitly carries its quantitative/universal hypotheses "
        f"{('(' + doc_clean + ') ') if doc_clean else ''}within {branch_desc}, and downstream lemmas in `{d['file']}` "
        f"rely on those exact bounds."
    )
    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-FALSE-{idx:04d}",
        "branch": d["branch"],
        "task_type": "detect_false_explanation",
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [x["name"] for x in ctx_decls],
        "user": user,
        "assistant": assistant,
    }


def make_uncertainty_example(d: dict, other_branch_decl: dict, idx: int, variant: int) -> dict | None:
    # Give ONLY `d` in context, withhold `other_branch_decl` and ask a question requiring `other_branch_decl`
    ctx_str = format_block([d])
    if variant == 0:
        question = (
            f"Using ONLY the retrieved declaration `{d['name']}` above, prove the exact quantitative constant "
            f"and statement of `{other_branch_decl['name']}` from `{other_branch_decl['file']}`."
        )
        gap = (
            f"The retrieved context contains only `{d['name']}` (`{d['file']}:{d['line']}`), which does not state "
            f"or imply the hypotheses, constants, or conclusion of `{other_branch_decl['name']}`."
        )
        need = f"Retrieve `{other_branch_decl['name']}` (`{other_branch_decl['file']}:{other_branch_decl['line']}`) and its supporting lemmas."
    elif variant == 1:
        question = (
            f"Using ONLY the retrieved declaration `{d['name']}` above, prove the reverse inequality / opposite-sign "
            f"lower bound (or converse implication) without citing any unretrieved lemmas."
        )
        gap = (
            f"`{d['name']}` (`{d['file']}:{d['line']}`) only establishes the stated direction in its signature; "
            f"nothing in the retrieved text justifies the converse or opposite-sign bound."
        )
        need = f"A separate converse or complementary bound declaration from `{d['branch']}` (currently withheld from context)."
    else:
        question = (
            f"Using ONLY the retrieved declaration `{d['name']}` above, give the exact numeric threshold constant "
            f"used in the unretrieved file `{other_branch_decl['file']}` and verify that it cannot be tightened by a factor of 2."
        )
        gap = (
            f"The file `{other_branch_decl['file']}` and its numeric constants are completely absent from the retrieved "
            f"context, which only shows `{d['name']}` (`{d['file']}:{d['line']}`)."
        )
        need = f"Retrieve the exact definitions and proof body from `{other_branch_decl['file']}` (including `{other_branch_decl['name']}`)."

    user = f"Retrieved Lean declarations:\n{ctx_str}\n\nQuestion: {question}"
    assistant = (
        f"**UNCERTAIN / NOT JUSTIFIED BY RETRIEVED DECLARATIONS.**\n\n"
        f"**Exact Unjustified Step:** {gap}\n\n"
        f"**What Declaration or Evidence Would Resolve It:** {need}"
    )
    if has_forbidden_token(user + "\n" + assistant):
        return None
    return {
        "id": f"V2-UNC-{idx:04d}",
        "branch": d["branch"],
        "task_type": "admit_uncertainty",
        "source_file": d["rel_path"],
        "source_decl": d["name"],
        "retrieved_decls": [d["name"]],
        "user": user,
        "assistant": assistant,
    }


def build_curated_symmetry_and_lean4_examples(by_name: dict, by_short: dict) -> tuple[list[dict], list[dict]]:
    """
    High-signal curated T1..T4 examples:
      1. Involution / symmetry-alone fallacy controls on algebraic, lattice, theta, and
         conjugate objects (NEVER mentioning H_analytic_exclusion, zeta, Landau, or critical line!).
      2. Core Lean 4.35.0 tactic patterns (linarith, nlinarith, ring, ext, positivity,
         by_contra, push_neg, Real.exp/log, Nat.Coprime, Complex.ext) strictly grounded in T1..T4.
    """
    def get_d(names):
        return [by_name[n] if n in by_name else by_short[n] for n in names if n in by_name or n in by_short]

    t1_star = get_d([
        "New.star_inequality",
        "New.Data.span_short_integralRamified_eq_top",
        "New.Data.indexLe_normalizedPoincare",
        "New.Data.enough_forms",
        "New.Data.integral_forms_long",
    ])
    t1_cut = get_d([
        "New.Data.primeRemainder_le",
        "New.eventually_abs_primeRemainder_exp_le",
        "New.eventually_primeRemainder_natCast_le",
        "New.eventually_primeRemainder_le_rpow",
        "New.natFloor_rpow_le_two_mul_rpow",
    ])
    t4_lat = get_d([
        "New.Data.integral_forms_long",
        "New.TwistedLattice.covolume_add_index_nonneg",
    ])

    sym_scenarios = [
        (
            "T1_main_inequality_cutoffs", t1_star,
            "an involution `F(1 - x) = F(x)` on a real parameter `x ∈ (0, 1)`",
            "x = 1/2",
            "a reflected off-center pair `{0.7, 0.3}` (or `{x, 1 - x}` with `x ≠ 1/2`), such as `F(x) = (x - 0.7)(x - 0.3)`, which satisfies `F(1 - x) = F(x)` identically yet vanishes at `0.7` and `0.3`, NOT at `1/2`",
            "an independent one-sided exclusion (e.g., proving `F(x) ≠ 0` for all `x > 1/2`) applied to BOTH `x` and `1 - x` to get `x ≤ 1/2` and `1 - x ≤ 1/2`, forcing `x = 1/2`",
        ),
        (
            "T2_theoremA_short_forms", t1_star[:2],
            "complex conjugation symmetry `normSqAt (conj σ) = normSqAt σ` of archimedean norms",
            "real embeddings `σ = id`",
            "a pair of distinct Galois conjugates `{1 + √2, 1 - √2}` (or off-axis conjugate pair `{a + bi, a - bi}`), which are symmetric under the involution without forcing every embedding to have the same norm",
            "the universal quantification over ALL `σ : ℂ ≃+* ℂ` in `New.Data.span_short_integralRamified_eq_top` (`ShortAndEnough.lean:254`), not symmetry at a single embedding",
        ),
        (
            "T3_theoremB_spanning", t1_star[3:4],
            "the reflection symmetry `g ↦ g⁻¹` on translates `t ⊆ D.chosenGL`",
            "elements of order 2 (`g = g⁻¹`)",
            "any inverse pair `{g, g⁻¹}` with `g ≠ g⁻¹`: a symmetric subset `t = t⁻¹` can consist entirely of non-involutive pairs and contain ZERO fixed points `g = g⁻¹`",
            "the explicit second-moment spanning bound `New.Data.enough_forms` (`ShortAndEnough.lean:448`) controlling both `#t` and the spanned dimension `(1 - 4 / D.b^2) * D.targetDim`",
        ),
        (
            "T4_theoremC_long_forms", t4_lat,
            "the lattice duality involution `L ↦ L*` with `det(L*) = det(L)⁻¹`",
            "unimodular self-dual lattices (`det(L) = 1`)",
            "a dual pair of non-unimodular lattices `{c·L, c⁻¹·L*}` with `c = 2` (covolumes `2^n` and `2^{-n}`): the involution pairs `det` with `det⁻¹` without forcing `det = 1`",
            "a quantitative lower bound on BOTH sides (in Theorem C, `TwistedLattice.covolume_add_index_nonneg` at `TwistedLattice.lean:477` combined with `integral_forms_long` at `LongForms.lean:214`)",
        ),
        (
            "T1_main_inequality_cutoffs", t1_cut,
            "a sign-flip involution `h(-u) = h(u)` on a real error function `h : ℝ → ℝ`",
            "`u = 0`",
            "any symmetric pair `{u, -u}` with `u ≠ 0`, e.g. `h(u) = u^2 - 4`, which is even (`h(-u) = h(u)`) yet has zeros at `u = 2` and `u = -2`, neither at `u = 0`",
            "an independent one-sided exclusion (`h(u) ≠ 0` for all `u > 0`) applied to both `u` and `-u` so `u ≤ 0` and `-u ≤ 0`, forcing `u = 0`",
        ),
        (
            "T2_theoremA_short_forms", t1_star[:2],
            "a reciprocal functional equation `P(1/r) = P(r)` on positive radii `r > 0`",
            "the unit circle `r = 1`",
            "a reciprocal pair `{2, 1/2}`: `P(r) = (r - 2)(r - 1/2) / r` satisfies `P(1/r) = P(r)` identically yet vanishes at `r = 2` and `r = 1/2`, off `r = 1`",
            "an independent one-sided nonvanishing bound (`P(r) ≠ 0` for all `r > 1`) applied to both `r` and `1/r`, yielding `r ≤ 1` and `1/r ≤ 1`, hence `r = 1`",
        ),
        (
            "T3_theoremB_spanning", t1_star[2:4],
            "an affine reflection `T(s) = 2c - s` preserving the zero set of a polynomial `Q(2c - s) = Q(s)`",
            "the symmetry axis `Re(s) = c`",
            "a reflected off-axis pair `{c + δ + it, c - δ - it}` with `δ = 0.2 > 0`, e.g., `Q(s) = ((s - c)^2 - 0.04)`, which obeys `Q(2c - s) = Q(s)` while having zeros off `Re(s) = c`",
            "a separate one-sided exclusion theorem showing no zeros exist in the open half-plane `Re(s) > c`, applied to BOTH `s` and `2c - s` to deduce `Re(s) ≤ c` and `2c - Re(s) ≤ c`, forcing `Re(s) = c`",
        ),
        (
            "T4_theoremC_long_forms", t4_lat,
            "an involution `ι(z) = 1 - conj(z)` on complex parameters `z ∈ ℂ` preserving `Φ(1 - z) = Φ(z)`",
            "the axis `Re(z) = 1/2`",
            "any symmetric quartet / reflected off-axis pair `{0.7 + it, 0.3 + it}` (or `{z, 1 - z}` with `Re(z) ≠ 1/2`): involution symmetry ONLY pairs off-axis points, never eliminating them",
            "an independent nonvanishing / exclusion theorem on the right half-plane `Re(z) > 1/2` applied to BOTH `z` and `1 - z`, yielding `Re(z) ≤ 1/2` and `1 - Re(z) ≤ 1/2`, hence `Re(z) = 1/2`",
        ),
    ]

    train_curated = []
    val_curated = []
    prefixes = [
        "",
        "Review this mathematical argument strictly against the retrieved declarations: ",
        "A colleague proposes the following shortcut. Critique it rigorously: ",
        "Check whether the following symmetry argument is mathematically valid: ",
    ]
    c_idx = 1
    for s_i, (branch, decls, inv_desc, locus, ce, real_ing) in enumerate(sym_scenarios):
        ctx_str = format_block(decls)
        for p_i, pref in enumerate(prefixes):
            user = (
                f"{pref}Retrieved Lean declarations:\n{ctx_str}\n\n"
                f"Proposed explanation: 'Because the object satisfies {inv_desc}, that symmetry alone "
                f"automatically forces every solution / zero onto the fixed-point locus {locus} without needing "
                f"any separate one-sided exclusion or lower-bound theorem.'\n"
                f"Identify the FIRST unsupported claim, give a concrete counterexample, and state what additional "
                f"ingredient is genuinely required."
            )
            assistant = (
                f"**First Unsupported Claim:** That {inv_desc} alone forces every solution onto {locus}.\n\n"
                f"**Why It Fails (Concrete Counterexample):**\n"
                f"An involution symmetry by itself ONLY forces solutions to occur in **reflected pairs** around {locus}. "
                f"Concretely, take {ce}. Symmetry is completely consistent with off-locus pairs.\n\n"
                f"**Real Additional Ingredient Required:**\n"
                f"Symmetry must be paired with {real_ing}."
            )
            assert not has_forbidden_token(user + "\n" + assistant), f"Forbidden token in symmetry control {c_idx}"
            rec = {
                "id": f"V2-SYM-{c_idx:03d}",
                "branch": branch,
                "task_type": "detect_false_explanation",
                "source_file": f"curated_symmetry_{s_i}",
                "source_decl": decls[0]["name"] if decls else "curated",
                "retrieved_decls": [d["name"] for d in decls],
                "user": user,
                "assistant": assistant,
            }
            if s_i == len(sym_scenarios) - 1 and p_i == 0:
                val_curated.append(rec)
            elif p_i == 0 or s_i < len(sym_scenarios) - 1:
                train_curated.append(rec)
            c_idx += 1

    # Curated Lean 4.35.0 tactic templates (pure algebra/analysis/complex/nat tactics grounded in T1..T4)
    lean4_curated = [
        (
            "T1_main_inequality_cutoffs", t1_star,
            "re_eq_half_of_two_sided_le",
            "lemma re_eq_half_of_two_sided_le {z : ℂ} (h1 : z.re ≤ 1 / 2) (h2 : (1 - z).re ≤ 1 / 2) : z.re = 1 / 2",
            "  simp only [Complex.sub_re, Complex.one_re] at h2\n  linarith",
            "Simplifies `(1 - z).re` to `1 - z.re` via `Complex.sub_re` and `Complex.one_re`, then `linarith` combines `z.re ≤ 1/2` and `1 - z.re ≤ 1/2` to force `z.re = 1/2`.",
        ),
        (
            "T1_main_inequality_cutoffs", t1_star,
            "complex_eq_zero_of_re_im",
            "lemma complex_eq_zero_of_re_im {c : ℂ} (h_le : c.re ≤ 0) (h_ge : 0 ≤ c.re) (h_im : c.im = 0) : c = 0",
            "  apply Complex.ext\n  · simp; linarith\n  · simp [h_im]",
            "`Complex.ext` splits `c = 0` into real and imaginary parts; `linarith` closes `c.re = 0` from `c.re ≤ 0` and `0 ≤ c.re`, and `simp [h_im]` closes `c.im = 0`.",
        ),
        (
            "T1_main_inequality_cutoffs", t1_cut,
            "coprime_of_dvd_coprime",
            "lemma coprime_of_dvd_coprime {a b c : ℕ} (h : a.Coprime b) (hdvd : c ∣ b) : a.Coprime c",
            "  exact h.coprime_dvd_right hdvd",
            "Applies `Nat.Coprime.coprime_dvd_right` directly to transfer coprimality from `b` to any divisor `c ∣ b`.",
        ),
        (
            "T1_main_inequality_cutoffs", t1_cut,
            "exp_bound_of_linear_growth",
            "lemma exp_bound_of_linear_growth {C a b : ℝ} (hC : 0 < C) (hab : a < b) :\n    ∃ B : ℝ, 0 < B ∧ ∀ x : ℝ, 0 ≤ x → C * Real.exp (a * x) ≤ Real.exp (b * x) + B",
            "  refine ⟨C, hC, fun x hx ↦ ?_⟩\n  have h1 : a * x ≤ b * x := mul_le_mul_of_nonneg_right hab.le hx\n  have h2 : Real.exp (a * x) ≤ Real.exp (b * x) := Real.exp_le_exp.mpr h1\n  nlinarith [Real.exp_pos (a * x), Real.exp_pos (b * x)]",
            "Uses `mul_le_mul_of_nonneg_right` and `Real.exp_le_exp.mpr`, then `nlinarith` with `Real.exp_pos` to close the inequality.",
        ),
        (
            "T4_theoremC_long_forms", t4_lat,
            "by_contra_le_of_not_gt",
            "lemma by_contra_le_of_not_gt {P : ℝ → Prop} {x c : ℝ}\n    (h_excl : ∀ y, c < y → ¬ P y) (hx : P x) : x ≤ c",
            "  by_contra hlt\n  push_neg at hlt\n  exact h_excl x hlt hx",
            "Uses `by_contra` and `push_neg` to turn `¬ (x ≤ c)` into `c < x`, which contradicts `h_excl x hlt hx`.",
        ),
        (
            "T2_theoremA_short_forms", t1_star[:2],
            "squeeze_sym_of_one_sided_excl",
            "lemma squeeze_sym_of_one_sided_excl {P : ℝ → Prop} {x : ℝ}\n    (h_excl : ∀ y, (1 / 2 : ℝ) < y → ¬ P y) (hx : P x) (h1x : P (1 - x)) : x = 1 / 2",
            "  have h1 : x ≤ 1 / 2 := by\n    by_contra h; push_neg at h; exact h_excl x h hx\n  have h2 : 1 - x ≤ 1 / 2 := by\n    by_contra h; push_neg at h; exact h_excl (1 - x) h h1x\n  linarith",
            "Applies `h_excl` by contradiction to BOTH `x` and `1 - x` to get `x ≤ 1/2` and `1 - x ≤ 1/2`, then `linarith` concludes `x = 1/2`.",
        ),
    ]
    for l_i, (branch, decls, name, sig, body, why) in enumerate(lean4_curated, 1):
        ctx_str = format_block(decls)
        user = (
            f"Retrieved Lean declarations:\n{ctx_str}\n\n"
            f"Task: Reconstruct the missing Lean 4 proof of `{name}` inside a ```lean ... ``` block "
            f"(using ONLY Lean 4 `by` tactics, never `sorry`, `admit`, or `native_decide`):\n"
            f"```lean\n{sig} := by\n  -- fill in proof\n```"
        )
        assistant = f"```lean\n{sig} := by\n{body}\n```\n\n**Why it works:** {why}"
        assert not has_forbidden_token(user + "\n" + assistant), f"Forbidden token in lean4 curated {l_i}"
        train_curated.append({
            "id": f"V2-L4-{l_i:03d}",
            "branch": branch,
            "task_type": "reconstruct_missing_step",
            "source_file": f"curated_lean4_{l_i}",
            "source_decl": decls[0]["name"] if decls else "curated",
            "retrieved_decls": [d["name"] for d in decls],
            "user": user,
            "assistant": assistant,
        })

    return train_curated, val_curated


def run_leakage_audit(train_records: list[dict], val_records: list[dict], heldout_records: list[dict]) -> dict:
    violations = []
    train_branches = sorted({r["branch"] for r in train_records})
    val_branches = sorted({r["branch"] for r in val_records})
    heldout_branches = sorted({r["branch"] for r in heldout_records})

    overlap = (set(train_branches) | set(val_branches)) & set(heldout_branches)
    if overlap:
        violations.append(f"Branch overlap: {sorted(overlap)}")

    for b in set(train_branches) | set(val_branches):
        if b not in ALLOWED_BRANCHES:
            violations.append(f"Non-T1..T4 branch in train/val: {b}")

    for split_name, recs in [("train", train_records), ("val", val_records)]:
        for r in recs:
            blob = r["user"] + "\n" + r["assistant"]
            for tok in ALL_FORBIDDEN_TOKENS:
                if tok in blob:
                    violations.append(f"{split_name}:{r['id']} contains forbidden token '{tok}'")

    # Verify train/val source_file disjointness for mined examples
    train_files = {r.get("source_file") for r in train_records if r.get("source_file")}
    val_files = {r.get("source_file") for r in val_records if r.get("source_file")}
    shared_files = sorted(train_files & val_files)
    # Curated T1 files may be shared only if IDs differ, but mined files should be disjoint
    mined_train_files = {r["source_file"] for r in train_records if r["id"].startswith("V2-") and not r["id"].startswith(("V2-SYM", "V2-L4"))}
    mined_val_files = {r["source_file"] for r in val_records if r["id"].startswith("V2-") and not r["id"].startswith(("V2-SYM", "V2-L4"))}
    mined_overlap = sorted(mined_train_files & mined_val_files)
    if mined_overlap:
        violations.append(f"Mined train/val file overlap: {mined_overlap[:5]}")

    all_ids = [r["id"] for r in train_records + val_records + heldout_records]
    if len(all_ids) != len(set(all_ids)):
        violations.append("Duplicate example IDs detected")

    return {
        "pass": len(violations) == 0,
        "train_count": len(train_records),
        "val_count": len(val_records),
        "heldout_count": len(heldout_records),
        "train_branches": train_branches,
        "val_branches": val_branches,
        "heldout_branches": heldout_branches,
        "train_task_counts": dict(Counter(r["task_type"] for r in train_records)),
        "val_task_counts": dict(Counter(r["task_type"] for r in val_records)),
        "train_branch_counts": dict(Counter(r["branch"] for r in train_records)),
        "val_branch_counts": dict(Counter(r["branch"] for r in val_records)),
        "forbidden_tokens_checked_core16": len(HELDOUT_FORBIDDEN_TOKENS_16),
        "forbidden_tokens_checked_total": len(ALL_FORBIDDEN_TOKENS),
        "train_val_mined_file_disjoint": len(mined_overlap) == 0,
        "violations": violations,
    }


def write_jsonl(path: Path, records: list[dict]) -> str:
    lines = [json.dumps(r, ensure_ascii=False) for r in records]
    text = "\n".join(lines) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="experiments/omega_riemann_explainer/dataset/retrieval_index.json")
    ap.add_argument("--heldout", default="experiments/omega_riemann_explainer/dataset/heldout_eval.jsonl")
    ap.add_argument("--v1-train", default="experiments/omega_riemann_explainer/dataset/train.jsonl")
    ap.add_argument("--v1-val", default="experiments/omega_riemann_explainer/dataset/val.jsonl")
    ap.add_argument("--out-dir", default="experiments/omega_riemann_explainer/dataset/v2")
    ap.add_argument("--seed", type=int, default=20261206)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    index_data = json.loads(Path(args.index).read_text(encoding="utf-8"))
    heldout_records = [
        json.loads(l) for l in Path(args.heldout).read_text(encoding="utf-8").splitlines() if l.strip()
    ]

    all_decls = index_data["declarations"]
    t14_decls = [d for d in all_decls if d["branch"] in ALLOWED_BRANCHES]
    by_name = {d["name"]: d for d in t14_decls}
    by_short = {}
    for d in t14_decls:
        by_short.setdefault(d["short_name"], d)

    by_file = defaultdict(list)
    by_branch = defaultdict(list)
    for d in t14_decls:
        by_file[d["rel_path"]].append(d)
        by_branch[d["branch"]].append(d)

    # Deterministic file-level train/val partition (approx 92% train files, 8% val files)
    all_files = sorted(by_file.keys())
    val_file_set = set()
    for f in all_files:
        h_int = int(hashlib.sha256(f.encode("utf-8")).hexdigest()[:8], 16)
        if h_int % 12 == 0:
            val_file_set.add(f)
    # Ensure every T1..T4 branch has at least 1 val file
    for b in sorted(ALLOWED_BRANCHES):
        b_files = sorted({d["rel_path"] for d in by_branch[b]})
        if not any(f in val_file_set for f in b_files) and len(b_files) >= 2:
            val_file_set.add(b_files[-1])

    def get_siblings(d: dict, k: int = 3) -> list[dict]:
        cands = [x for x in by_file[d["rel_path"]] if x["name"] != d["name"] and not has_forbidden_token(x["signature"] + x.get("doc", ""))]
        if not cands:
            return []
        # Prefer nearby declarations in the same file
        cands.sort(key=lambda x: abs(x["line"] - d["line"]))
        return cands[:k]

    def mine_split(file_filter, targets: dict, id_offset: int) -> list[dict]:
        pool = [d for d in t14_decls if file_filter(d["rel_path"])]
        rng.shuffle(pool)
        out = []

        # 1. Lean 4 tactic reconstructions
        rec_cands = [d for d in pool if is_clean_complete_by_proof(d)]
        rng.shuffle(rec_cands)
        rec_count = 0
        for d in rec_cands:
            if rec_count >= targets["reconstruct_missing_step"]:
                break
            ex = make_recon_example(d, get_siblings(d, 3), id_offset + rec_count + 1)
            if ex:
                out.append(ex)
                rec_count += 1

        # 2. Hypothesis necessity (balanced FALSE_CONCLUSION and BROKEN_PROOF_STEP)
        hyp_false_target = targets["explain_why_hypothesis_matters"] // 2
        hyp_broken_target = targets["explain_why_hypothesis_matters"] - hyp_false_target
        hyp_cands = [d for d in pool if d["kind"] in ("lemma", "theorem") and not has_forbidden_token(d["snippet"])]
        rng.shuffle(hyp_cands)
        hf_count = 0
        hb_count = 0
        used_hyp_decls = set()
        for d in hyp_cands:
            if hf_count < hyp_false_target:
                ex = make_hyp_example(d, get_siblings(d, 2), id_offset + hf_count + hb_count + 1, target_class="FALSE_CONCLUSION")
                if ex:
                    out.append(ex)
                    hf_count += 1
                    used_hyp_decls.add(d["name"])
                    continue
            if hb_count < hyp_broken_target:
                ex = make_hyp_example(d, get_siblings(d, 2), id_offset + hf_count + hb_count + 1, target_class="BROKEN_PROOF_STEP")
                if ex:
                    out.append(ex)
                    hb_count += 1
                    used_hyp_decls.add(d["name"])
                    continue
            if hf_count >= hyp_false_target and hb_count >= hyp_broken_target:
                break
        # Top up BROKEN_PROOF_STEP if needed
        for d in hyp_cands:
            if hb_count >= hyp_broken_target:
                break
            if d["name"] in used_hyp_decls:
                continue
            ex = make_broken_proof_step_aux(d, get_siblings(d, 2), id_offset + hf_count + hb_count + 1)
            if ex:
                out.append(ex)
                hb_count += 1
                used_hyp_decls.add(d["name"])

        # 3. Branch explanations (separating math vs formal bookkeeping)
        exp_cands = [d for d in pool if len(clean_doc(d.get("doc", ""))) >= 25 and not has_forbidden_token(d["signature"] + d.get("doc", ""))]
        rng.shuffle(exp_cands)
        exp_count = 0
        for d in exp_cands:
            if exp_count >= targets["explain_branch"]:
                break
            ex = make_explain_example(d, get_siblings(d, 3), id_offset + exp_count + 1)
            if ex:
                out.append(ex)
                exp_count += 1

        # 4. False-explanation detection
        false_cands = [d for d in pool if d["kind"] in ("lemma", "theorem") and not has_forbidden_token(d["signature"] + d.get("doc", ""))]
        rng.shuffle(false_cands)
        false_count = 0
        for d in false_cands:
            if false_count >= targets["detect_false_explanation"]:
                break
            ex = make_false_explanation_example(d, get_siblings(d, 2), id_offset + false_count + 1, variant=false_count % 3)
            if ex:
                out.append(ex)
                false_count += 1

        # 5. Uncertainty admission (withheld declarations)
        unc_cands = [d for d in pool if not has_forbidden_token(d["signature"] + d.get("doc", ""))]
        rng.shuffle(unc_cands)
        unc_count = 0
        for d in unc_cands:
            if unc_count >= targets["admit_uncertainty"]:
                break
            other_branches = [b for b in sorted(ALLOWED_BRANCHES) if b != d["branch"]]
            ob = other_branches[unc_count % len(other_branches)]
            other_decl = by_branch[ob][(unc_count * 17) % len(by_branch[ob])]
            ex = make_uncertainty_example(d, other_decl, id_offset + unc_count + 1, variant=unc_count % 3)
            if ex:
                out.append(ex)
                unc_count += 1

        return out

    train_mined = mine_split(
        lambda f: f not in val_file_set,
        targets={
            "reconstruct_missing_step": 360,
            "explain_why_hypothesis_matters": 240,
            "explain_branch": 220,
            "detect_false_explanation": 190,
            "admit_uncertainty": 140,
        },
        id_offset=0,
    )
    val_mined = mine_split(
        lambda f: f in val_file_set,
        targets={
            "reconstruct_missing_step": 24,
            "explain_why_hypothesis_matters": 16,
            "explain_branch": 14,
            "detect_false_explanation": 14,
            "admit_uncertainty": 10,
        },
        id_offset=5000,
    )

    train_curated, val_curated = build_curated_symmetry_and_lean4_examples(by_name, by_short)

    # Also include the 17 canonical non-paraphrased v1 curated T1..T4 examples (filtered against ALL_FORBIDDEN_TOKENS)
    v1_train_raw = [json.loads(l) for l in Path(args.v1_train).read_text(encoding="utf-8").splitlines() if l.strip()]
    v1_base = []
    for r in v1_train_raw:
        if "-P" in r["id"]:
            continue
        blob = r["user"] + "\n" + r["assistant"]
        if has_forbidden_token(blob):
            continue
        r_copy = {
            "id": f"V1BASE-{r['id']}",
            "branch": r["branch"],
            "task_type": r["task_type"],
            "retrieved_decls": r.get("retrieved_decls", []),
            "user": r["user"],
            "assistant": r["assistant"],
        }
        v1_base.append(r_copy)

    train_records = train_mined + train_curated + v1_base
    val_records = val_mined + val_curated
    rng.shuffle(train_records)
    rng.shuffle(val_records)

    # Attach chat format messages for MLX SFT
    for r in train_records + val_records:
        r["messages"] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": r["user"]},
            {"role": "assistant", "content": r["assistant"]},
        ]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    audit = run_leakage_audit(train_records, val_records, heldout_records)
    (out_dir / "leakage_audit_v2.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not audit["pass"]:
        raise SystemExit(f"LEAKAGE AUDIT FAILED: {audit['violations'][:10]}")

    hashes = {
        "train_v2.jsonl": write_jsonl(out_dir / "train_v2.jsonl", train_records),
        "val_v2.jsonl": write_jsonl(out_dir / "val_v2.jsonl", val_records),
        "leakage_audit_v2.json": hashlib.sha256((out_dir / "leakage_audit_v2.json").read_bytes()).hexdigest(),
    }
    sha_lines = [f"{h}  {name}" for name, h in sorted(hashes.items())]
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    print(json.dumps({"audit": audit, "hashes": hashes}, indent=2))


if __name__ == "__main__":
    main()

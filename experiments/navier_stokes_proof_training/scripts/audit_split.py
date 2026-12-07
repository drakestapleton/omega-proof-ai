#!/usr/bin/env python3
"""Audit branch-level holdout disjointness, declaration disjointness, near-duplicates,
and direct answer aliases across Riemann and Navier-Stokes training & held-out corpora.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"


def load_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def norm_tokens(s):
    return re.findall(r"[a-z0-9_]+", s.lower())


def ngrams(toks, n=4):
    if len(toks) < n:
        return {tuple(toks)} if toks else set()
    return {tuple(toks[i:i+n]) for i in range(len(toks) - n + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def audit_domain(name, train_rows, held_rows, jaccard_thresh=0.35):
    tr_branches = sorted({r["branch"] for r in train_rows})
    he_branches = sorted({r["branch"] for r in held_rows})
    branch_overlap = sorted(set(tr_branches) & set(he_branches))

    tr_decls = sorted({d for r in train_rows for d in r.get("decls", [])})
    he_decls = sorted({d for r in held_rows for d in r.get("decls", [])})
    decl_overlap = sorted(set(tr_decls) & set(he_decls))

    # Near-duplicate & answer-alias checks (train vs held)
    cross_dups = []
    answer_aliases = []
    max_j = 0.0
    for tr in train_rows:
        tr_g = ngrams(norm_tokens(tr["prompt"] + " " + tr["answer"]))
        tr_ans = " ".join(norm_tokens(tr["answer"]))
        for he in held_rows:
            he_g = ngrams(norm_tokens(he["prompt"] + " " + he["answer"]))
            he_ans = " ".join(norm_tokens(he["answer"]))
            j = jaccard(tr_g, he_g)
            if j > max_j:
                max_j = j
            if j >= jaccard_thresh:
                cross_dups.append({"train_id": tr["id"], "held_id": he["id"], "jaccard": round(j, 4)})
            # Direct answer alias check (only for non-trivial answers > 15 chars, skip single-tactic 'omega'/'simp')
            if len(tr_ans) > 15 and len(he_ans) > 15 and (he_ans == tr_ans or he_ans in tr_ans or tr_ans in he_ans):
                answer_aliases.append({"train_id": tr["id"], "held_id": he["id"]})

    # Within-train near-duplicate check
    intra_dups = []
    for i in range(len(train_rows)):
        gi = ngrams(norm_tokens(train_rows[i]["prompt"] + " " + train_rows[i]["answer"]))
        for k in range(i + 1, len(train_rows)):
            gk = ngrams(norm_tokens(train_rows[k]["prompt"] + " " + train_rows[k]["answer"]))
            j = jaccard(gi, gk)
            if j >= 0.70:
                intra_dups.append({"a": train_rows[i]["id"], "b": train_rows[k]["id"], "jaccard": round(j, 4)})

    passed = (
        len(branch_overlap) == 0
        and len(decl_overlap) == 0
        and len(cross_dups) == 0
        and len(answer_aliases) == 0
        and len(intra_dups) == 0
    )
    return {
        "domain": name,
        "train_count": len(train_rows),
        "held_count": len(held_rows),
        "train_branches": tr_branches,
        "held_branches": he_branches,
        "branch_overlap": branch_overlap,
        "decl_overlap": decl_overlap,
        "max_cross_4gram_jaccard": round(max_j, 4),
        "jaccard_threshold": jaccard_thresh,
        "cross_near_duplicates": cross_dups,
        "direct_answer_aliases": answer_aliases,
        "intra_train_near_duplicates": intra_dups,
        "max_char_len_train": max(len(r["prompt"] + r["answer"]) for r in train_rows),
        "max_char_len_held": max(len(r["prompt"] + r["answer"]) for r in held_rows),
        "PASS": passed,
    }


def main():
    rh_tr = load_jsonl(CORPUS / "riemann_train.jsonl")
    rh_ev = load_jsonl(CORPUS / "eval_riemann_heldout.jsonl")
    ns_tr = load_jsonl(CORPUS / "ns_train.jsonl")
    ns_ev = load_jsonl(CORPUS / "eval_ns_heldout.jsonl")

    res = {
        "riemann": audit_domain("riemann", rh_tr, rh_ev),
        "navier_stokes": audit_domain("navier_stokes", ns_tr, ns_ev),
    }
    res["ALL_PASS"] = res["riemann"]["PASS"] and res["navier_stokes"]["PASS"]

    out_path = ROOT / "corpus_dedup_audit.json"
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    if not res["ALL_PASS"]:
        sys.exit(1)


if __name__ == "__main__":
    main()

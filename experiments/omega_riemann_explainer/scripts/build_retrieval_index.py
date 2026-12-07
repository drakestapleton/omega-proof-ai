#!/usr/bin/env python3
"""
Deterministic source retrieval indexer for pinned lsernau/grh-lean (grh/src).
Produces dataset/retrieval_index.json with zero external dependencies and deterministic ordering.
"""
import argparse
import hashlib
import json
import math
import os
import re
from collections import Counter
from pathlib import Path

DECL_RE = re.compile(r"^(?:private\s+|protected\s+|noncomputable\s+|scoped\s+)*(theorem|lemma|def|structure|abbrev|class)\s+([A-Za-z0-9_'.]+)")
TOKEN_RE = re.compile(r"[A-Za-z0-9_']+")


def tokenize(text: str):
    return [t.lower() for t in TOKEN_RE.findall(text) if len(t) >= 2]


def classify_branch(rel_path: str, decl_name: str = "") -> str:
    """Strict mathematical-branch partition matching the experiment design."""
    if rel_path in ("Main.lean", "Statements.lean", "New/Main.lean"):
        return "H_analytic_exclusion"
    if rel_path.startswith("New/Reduction/Zeros/"):
        return "H_analytic_exclusion"
    if rel_path in ("Lib/Analytic/Landau.lean", "Lib/Analytic/QuadraticTwist.lean"):
        return "H_analytic_exclusion"
    if rel_path == "New/Reduction/OneSidedBound.lean" and decl_name in ("grh", "New.grh"):
        return "H_analytic_exclusion"
    if rel_path.startswith("New/Reduction/Lattices/") or rel_path in (
        "New/Reduction/MainInequality.lean",
        "New/Reduction/OneSidedBound.lean",
        "New/Reduction/PrimeSums.lean",
        "New/Reduction/IntegralTargetForms.lean",
    ):
        return "T1_main_inequality_cutoffs"
    if rel_path == "New/Reduction/ShortAndEnough.lean":
        if "enough_forms" in decl_name:
            return "T3_theoremB_spanning"
        return "T2_theoremA_short_forms"
    if rel_path.startswith("New/Derivatives/") or rel_path.startswith("New/UpperBound/"):
        return "T2_theoremA_short_forms"
    if rel_path.startswith("New/Spanning/"):
        return "T3_theoremB_spanning"
    if (
        rel_path.startswith("New/Determinant/")
        or rel_path.startswith("New/OneLift/")
        or rel_path.startswith("New/Congruences/")
    ):
        return "T4_theoremC_long_forms"
    return "Lib_background"


def extract_declarations(src_root: Path):
    records = []
    lean_files = sorted(src_root.rglob("*.lean"))
    for fpath in lean_files:
        rel = fpath.relative_to(src_root).as_posix()
        text = fpath.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        namespace = ""
        imports = [l.strip() for l in lines if l.startswith("import ")]
        n = len(lines)
        i = 0
        while i < n:
            line = lines[i]
            if line.startswith("namespace "):
                ns = line.split()[1].strip()
                namespace = f"{namespace}.{ns}" if namespace else ns
            elif line.startswith("end ") and namespace:
                parts = namespace.split(".")
                if line.split()[1].strip() == parts[-1]:
                    namespace = ".".join(parts[:-1])

            m = DECL_RE.match(line)
            if m:
                kind, raw_name = m.group(1), m.group(2)
                full_name = raw_name if ("." in raw_name or not namespace) else f"{namespace}.{raw_name}"
                # Capture preceding doc comment /-- ... -/ if immediately above
                doc_lines = []
                k = i - 1
                while k >= 0 and lines[k].strip() == "":
                    k -= 1
                if k >= 0 and lines[k].strip().endswith("-/"):
                    end_doc = k
                    while k >= 0 and "/--" not in lines[k]:
                        k -= 1
                    if k >= 0 and "/--" in lines[k]:
                        doc_lines = lines[k : end_doc + 1]
                # Capture signature up to `:=` or `where` (max 15 lines)
                sig_lines = [line]
                j = i + 1
                while j < min(n, i + 16) and ":=" not in sig_lines[-1] and not sig_lines[-1].rstrip().endswith("where"):
                    if lines[j] and not lines[j].startswith((" ", "\t")):
                        break
                    sig_lines.append(lines[j])
                    j += 1
                # Capture snippet of body (up to 25 lines)
                body_end = j
                while body_end < min(n, i + 40):
                    if lines[body_end] and not lines[body_end].startswith((" ", "\t", "--")):
                        break
                    body_end += 1
                sig_text = "\n".join(sig_lines).strip()
                doc_text = "\n".join(doc_lines).strip()
                branch = classify_branch(rel, raw_name)
                records.append({
                    "id": f"{rel}:{i+1}:{full_name}",
                    "name": full_name,
                    "short_name": raw_name,
                    "kind": kind,
                    "file": f"grh/src/{rel}",
                    "rel_path": rel,
                    "line": i + 1,
                    "branch": branch,
                    "imports": imports,
                    "doc": doc_text[:800],
                    "signature": sig_text[:1200],
                    "snippet": "\n".join(lines[i:body_end])[:2200],
                })
                i = j
            else:
                i += 1
    return records


def build_index(src_root: Path, out_path: Path):
    records = extract_declarations(src_root)
    # Build lightweight inverted DF for deterministic BM25 retrieval
    df = Counter()
    for r in records:
        toks = set(tokenize(f"{r['name']} {r['short_name']} {r['rel_path']} {r['doc']} {r['signature']}"))
        for t in toks:
            df[t] += 1
    payload = {
        "pinned_commit": "72fead102f663d5c7a407964a13dc0cf9d977207",
        "edition": "grh",
        "num_declarations": len(records),
        "branch_counts": dict(Counter(r["branch"] for r in records)),
        "doc_freq": dict(sorted(df.items())),
        "declarations": records,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_text = json.dumps(payload, indent=None, ensure_ascii=False)
    out_path.write_text(out_text, encoding="utf-8")
    h = hashlib.sha256(out_text.encode("utf-8")).hexdigest()
    print(f"Indexed {len(records)} declarations -> {out_path} (sha256={h})")
    print("Branch counts:", payload["branch_counts"])


def retrieve(index_data: dict, query: str, top_k: int = 5, exclude_names=None, exclude_files=None):
    exclude_names = set(exclude_names or [])
    exclude_files = set(exclude_files or [])
    q_toks = tokenize(query)
    N = max(1, index_data["num_declarations"])
    df = index_data["doc_freq"]
    scored = []
    for r in index_data["declarations"]:
        if r["name"] in exclude_names or r["short_name"] in exclude_names or r["rel_path"] in exclude_files:
            continue
        text = f"{r['name']} {r['short_name']} {r['doc']} {r['signature']}"
        tf = Counter(tokenize(text))
        score = 0.0
        for qt in q_toks:
            if qt in tf:
                idf = math.log((N + 1) / (df.get(qt, 1) + 0.5))
                bonus = 3.0 if qt in r["name"].lower() else 1.0
                score += bonus * idf * (tf[qt] / (tf[qt] + 1.5))
        if score > 0:
            scored.append((score, r["id"], r))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [x[2] for x in scored[:top_k]]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--grh-src", required=True, help="Path to grh/src directory")
    ap.add_argument("--out", required=True, help="Output JSON path")
    args = ap.parse_args()
    build_index(Path(args.grh_src), Path(args.out))

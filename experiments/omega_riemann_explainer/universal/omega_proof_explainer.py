#!/usr/bin/env python3
"""
Universal Lean 4 Proof Explainer CLI (`omega_proof_explainer.py`).

Zero-external-dependency Python 3 tool for any Lean 4 repository:
  1. `index`       - Deterministically index declarations, branch splits, and SHA-256s.
  2. `audit`       - Verify strict branch disjointness and zero held-out token leakage.
  3. `verify-lean` - Compile reconstructed Lean 4 proofs via `lake env lean` with
                     static denylist blocking, `#print axioms` enforcement, and
                     broken-model negative control verification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

DECL_RE = re.compile(
    r"^(?:@\[[^\]]*\]\s*)*(?:private\s+|protected\s+|noncomputable\s+|scoped\s+|local\s+)*"
    r"(theorem|lemma|def|structure|abbrev|class|inductive|instance)\s+([A-Za-z0-9_'.]+)"
)

GLOBAL_FORBIDDEN_TOKENS = (
    "sorry",
    "admit",
    "native_decide",
    "implemented_by",
    "unsafe",
    "extern",
)

AXIOM_DECL_RE = re.compile(r"(?:^|\n)\s*(?:private\s+|protected\s+|local\s+)?axiom\b")
CODE_BLOCK_RE = re.compile(r"```(?:lean4?|lean)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
ALLOWED_AXIOMS_DEFAULT = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_AXIOMS = {"sorryAx", "Lean.ofReduceBool", "Lean.trustCompiler"}


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def resolve_repo_root(profile: Dict[str, Any], override: Optional[str] = None) -> Path:
    raw = override if override else profile["repo_root"]
    return Path(os.path.expanduser(raw)).resolve()


def detect_git_commit(repo_root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except Exception:
        pass
    return "unknown"


def detect_lean_toolchain(repo_root: Path) -> str:
    tc = repo_root / "lean-toolchain"
    if tc.is_file():
        return tc.read_text(encoding="utf-8", errors="replace").strip()
    return "unknown"


def classify_branch(
    profile: Dict[str, Any],
    rel_to_repo: str,
    rel_to_src: str,
    raw_name: str,
    full_name: str,
) -> str:
    rules = profile.get("branch_rules", [])
    for rule in rules:
        if "exact_paths" in rule:
            exact = set(rule["exact_paths"])
            if rel_to_repo not in exact and rel_to_src not in exact:
                continue
        if "path_prefixes" in rule:
            prefixes = tuple(rule["path_prefixes"])
            if not (rel_to_repo.startswith(prefixes) or rel_to_src.startswith(prefixes)):
                continue
        if "path_regex" in rule:
            pat = rule["path_regex"]
            if not (re.search(pat, rel_to_repo) or re.search(pat, rel_to_src)):
                continue
        if "decl_names" in rule:
            dnames = set(rule["decl_names"])
            if raw_name not in dnames and full_name not in dnames:
                continue
        if "decl_contains" in rule:
            subs = rule["decl_contains"]
            if not any(s in raw_name or s in full_name for s in subs):
                continue
        return rule["branch"]
    return profile.get("default_branch", "Unassigned")


def iter_lean_files(repo_root: Path, src_dirs: Sequence[str], exclude_dirs: Sequence[str]) -> List[Tuple[Path, Path]]:
    excl = set(exclude_dirs)
    results: List[Tuple[Path, Path]] = []
    seen: set[Path] = set()
    for sd in src_dirs:
        base = (repo_root / sd).resolve()
        if not base.exists():
            continue
        for root, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if d not in excl and not d.startswith("."))
            root_path = Path(root)
            for fname in sorted(files):
                if not fname.endswith(".lean"):
                    continue
                fpath = root_path / fname
                if fpath not in seen:
                    seen.add(fpath)
                    results.append((base, fpath))
    results.sort(key=lambda item: item[1].relative_to(repo_root).as_posix())
    return results


def index_repository(
    profile: Dict[str, Any],
    repo_root: Path,
    include_declarations: bool = False,
) -> Dict[str, Any]:
    src_dirs = profile.get("src_dirs", ["."])
    exclude_dirs = profile.get("exclude_dirs", [".lake", ".git", "build"])
    lean_files = iter_lean_files(repo_root, src_dirs, exclude_dirs)

    records: List[Dict[str, Any]] = []
    file_hashes: List[str] = []
    branch_counts: Counter[str] = Counter()
    kind_counts: Counter[str] = Counter()

    for src_base, fpath in lean_files:
        rel_to_repo = fpath.relative_to(repo_root).as_posix()
        rel_to_src = fpath.relative_to(src_base).as_posix()
        raw_bytes = fpath.read_bytes()
        fsha = hashlib.sha256(raw_bytes).hexdigest()
        file_hashes.append(f"{fsha}  {rel_to_repo}")

        text = raw_bytes.decode("utf-8", errors="replace")
        lines = text.splitlines()
        namespace = ""
        n = len(lines)
        i = 0
        while i < n:
            line = lines[i]
            stripped = line.strip()
            if stripped.startswith("namespace "):
                parts = stripped.split()
                if len(parts) >= 2:
                    ns = parts[1]
                    namespace = f"{namespace}.{ns}" if namespace else ns
            elif stripped.startswith("end ") and namespace:
                parts = stripped.split()
                if len(parts) >= 2:
                    ns_parts = namespace.split(".")
                    if parts[1] == ns_parts[-1]:
                        namespace = ".".join(ns_parts[:-1])

            m = DECL_RE.match(stripped)
            if m:
                kind, raw_name = m.group(1), m.group(2)
                full_name = raw_name if ("." in raw_name or not namespace) else f"{namespace}.{raw_name}"
                branch = classify_branch(profile, rel_to_repo, rel_to_src, raw_name, full_name)
                branch_counts[branch] += 1
                kind_counts[kind] += 1
                records.append({
                    "id": f"{rel_to_repo}:{i + 1}:{full_name}",
                    "name": full_name,
                    "short_name": raw_name,
                    "kind": kind,
                    "file": rel_to_repo,
                    "line": i + 1,
                    "branch": branch,
                })
            i += 1

    files_manifest_sha256 = hashlib.sha256("\n".join(file_hashes).encode("utf-8")).hexdigest()
    decl_manifest_text = "\n".join(
        f"{r['id']}|{r['kind']}|{r['branch']}" for r in records
    )
    declarations_manifest_sha256 = hashlib.sha256(decl_manifest_text.encode("utf-8")).hexdigest()

    git_commit = detect_git_commit(repo_root)
    lean_toolchain = detect_lean_toolchain(repo_root)
    heldout_set = set(profile.get("heldout_branches", []))
    heldout_decl_count = sum(cnt for b, cnt in branch_counts.items() if b in heldout_set)
    train_decl_count = sum(cnt for b, cnt in branch_counts.items() if b not in heldout_set)

    summary: Dict[str, Any] = {
        "profile_name": profile["name"],
        "title": profile.get("title", profile["name"]),
        "repo_root": str(repo_root),
        "src_dirs": list(src_dirs),
        "git_commit": git_commit,
        "expected_commit": profile.get("expected_commit"),
        "commit_matches_expected": (
            git_commit == profile.get("expected_commit")
            if profile.get("expected_commit")
            else None
        ),
        "lean_toolchain": lean_toolchain,
        "expected_toolchain": profile.get("expected_toolchain"),
        "toolchain_matches_expected": (
            lean_toolchain == profile.get("expected_toolchain")
            if profile.get("expected_toolchain")
            else None
        ),
        "num_lean_files": len(lean_files),
        "num_declarations": len(records),
        "heldout_branches": sorted(heldout_set),
        "train_decl_count": train_decl_count,
        "heldout_decl_count": heldout_decl_count,
        "branch_counts": dict(sorted(branch_counts.items())),
        "kind_counts": dict(sorted(kind_counts.items())),
        "files_manifest_sha256": files_manifest_sha256,
        "declarations_manifest_sha256": declarations_manifest_sha256,
    }
    if include_declarations:
        summary["declarations"] = records
    return summary


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {lineno} of {path}: {exc}") from exc
    return rows


def flatten_strings(obj: Any) -> str:
    if isinstance(obj, str):
        return obj
    if isinstance(obj, list):
        return "\n".join(flatten_strings(x) for x in obj)
    if isinstance(obj, dict):
        return "\n".join(flatten_strings(v) for v in obj.values())
    return str(obj)


def audit_splits(
    profile: Dict[str, Any],
    train_path: Path,
    heldout_path: Path,
) -> Dict[str, Any]:
    train_rows = load_jsonl(train_path)
    heldout_rows = load_jsonl(heldout_path)

    train_branches = sorted({r.get("branch", "") for r in train_rows if r.get("branch")})
    heldout_branches = sorted({r.get("branch", "") for r in heldout_rows if r.get("branch")})
    branch_overlap = sorted(set(train_branches) & set(heldout_branches))

    profile_heldout = set(profile.get("heldout_branches", []))
    profile_heldout_in_train = sorted(set(train_branches) & profile_heldout)

    train_ids = {r.get("id") for r in train_rows if r.get("id")}
    heldout_ids = {r.get("id") for r in heldout_rows if r.get("id")}
    id_overlap = sorted(train_ids & heldout_ids)

    forbidden_tokens = set(profile.get("forbidden_heldout_tokens", []))
    for hr in heldout_rows:
        if hr.get("target_decl"):
            forbidden_tokens.add(hr["target_decl"])

    token_leaks: List[Dict[str, Any]] = []
    for idx, tr in enumerate(train_rows):
        blob = flatten_strings(tr)
        for tok in sorted(forbidden_tokens):
            if tok in blob:
                token_leaks.append({
                    "train_index": idx,
                    "train_id": tr.get("id", f"row_{idx}"),
                    "branch": tr.get("branch", ""),
                    "leaked_token": tok,
                })

    passed = (
        len(branch_overlap) == 0
        and len(profile_heldout_in_train) == 0
        and len(id_overlap) == 0
        and len(token_leaks) == 0
    )

    return {
        "profile_name": profile["name"],
        "train_file": str(train_path),
        "heldout_file": str(heldout_path),
        "train_count": len(train_rows),
        "heldout_count": len(heldout_rows),
        "train_branches": train_branches,
        "heldout_branches": heldout_branches,
        "branch_overlap": branch_overlap,
        "profile_heldout_in_train": profile_heldout_in_train,
        "id_overlap": id_overlap,
        "forbidden_token_count": len(forbidden_tokens),
        "token_leaks": token_leaks[:50],
        "token_leak_count": len(token_leaks),
        "pass": passed,
    }


def strip_lean_comments(code: str) -> str:
    """Strip nested Lean block comments `/- ... -/` and line comments `-- ...`."""
    out: List[str] = []
    i = 0
    n = len(code)
    depth = 0
    while i < n:
        if depth == 0 and code[i : i + 2] == "--":
            while i < n and code[i] != "\n":
                i += 1
            continue
        if code[i : i + 2] == "/-":
            depth += 1
            i += 2
            continue
        if depth > 0 and code[i : i + 2] == "-/":
            depth -= 1
            i += 2
            continue
        if depth == 0:
            out.append(code[i])
        i += 1
    return "".join(out)


def extract_lean_code(raw_text: str) -> str:
    m = CODE_BLOCK_RE.search(raw_text)
    if m:
        return m.group(1).strip()
    return raw_text.strip()


def check_static_denylist(code: str, blocked_ids: Sequence[str]) -> List[str]:
    hits: List[str] = []
    stripped = strip_lean_comments(code)

    for tok in GLOBAL_FORBIDDEN_TOKENS:
        if re.search(rf"\b{re.escape(tok)}\b", stripped):
            hits.append(f"forbidden:{tok}")

    if AXIOM_DECL_RE.search(stripped):
        hits.append("forbidden:axiom")

    for bid in blocked_ids:
        short = bid.split(".")[-1]
        pat_full = rf"(?<![A-Za-z0-9_'.]){re.escape(bid)}(?![A-Za-z0-9_'])"
        pat_short = rf"(?<![A-Za-z0-9_']){re.escape(short)}(?![A-Za-z0-9_'])"
        if re.search(pat_full, stripped) or re.search(pat_short, stripped):
            hits.append(f"blocked_target:{bid}")

    return hits


def build_sandbox_source(task: Dict[str, Any], code: str) -> Tuple[str, str]:
    lc = task.get("lean_check", task)
    req_name = lc["required_decl_name"]
    imports = lc.get("imports", [])
    imports_str = "\n".join(f"import {imp}" for imp in imports)
    open_ns = lc.get("open_namespaces", [])
    open_str = f"open {' '.join(open_ns)}\n" if open_ns else ""
    extra_prelude = lc.get("prelude", "")
    if extra_prelude and not extra_prelude.endswith("\n"):
        extra_prelude += "\n"

    # Strip any import lines from candidate code so it cannot smuggle blocked modules
    body_lines = [l for l in code.splitlines() if not l.strip().startswith("import ")]
    clean_body = "\n".join(body_lines)

    if re.search(rf"\b(lemma|theorem|def)\s+{re.escape(req_name)}\b", clean_body):
        sandbox_src = (
            (imports_str + "\n" if imports_str else "")
            + open_str
            + extra_prelude
            + "\n"
            + clean_body
            + f"\n\n#print axioms {req_name}\n"
        )
    else:
        header = lc.get("header", "")
        if not header:
            raise ValueError(
                f"Candidate does not declare `{req_name}` and task has no `header` template."
            )
        indented = "\n".join("  " + l if l.strip() else "" for l in body_lines)
        sandbox_src = header + indented + f"\n\n#print axioms {req_name}\n"

    return sandbox_src, req_name


def verify_single_candidate(
    repo_root: Path,
    task: Dict[str, Any],
    candidate_text: str,
    timeout_sec: int = 120,
) -> Dict[str, Any]:
    lc = task.get("lean_check", task)
    blocked_ids = lc.get("blocked_identifiers", [])
    allowed_axioms = set(lc.get("allowed_axioms", sorted(ALLOWED_AXIOMS_DEFAULT)))

    code = extract_lean_code(candidate_text)
    if not code:
        return {
            "pass": False,
            "reason": "empty_lean_candidate",
            "sorry_count": 0,
            "native_decide_count": 0,
            "axioms": [],
            "denylist_hits": [],
            "elapsed_sec": 0.0,
            "stdout": "",
            "stderr": "",
        }

    deny_hits = check_static_denylist(code, blocked_ids)
    sorry_count = sum(1 for h in deny_hits if h == "forbidden:sorry")
    native_decide_count = sum(1 for h in deny_hits if h == "forbidden:native_decide")
    if deny_hits:
        return {
            "pass": False,
            "reason": f"static_denylist:{','.join(deny_hits)}",
            "sorry_count": sorry_count,
            "native_decide_count": native_decide_count,
            "axioms": [],
            "denylist_hits": deny_hits,
            "elapsed_sec": 0.0,
            "stdout": "",
            "stderr": "",
        }

    sandbox_src, req_name = build_sandbox_source(task, code)
    sandbox_sha256 = hashlib.sha256(sandbox_src.encode("utf-8")).hexdigest()

    env = os.environ.copy()
    env["PATH"] = f"{Path.home() / '.elan/bin'}:{Path.home() / '.local/bin'}:{env.get('PATH', '')}"

    with tempfile.NamedTemporaryFile(
        "w", prefix="_omega_verify_", suffix=".lean", dir=repo_root, delete=False, encoding="utf-8"
    ) as tf:
        tf.write(sandbox_src)
        tmp_path = Path(tf.name)

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            ["lake", "env", "lean", str(tmp_path)],
            cwd=str(repo_root),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
        elapsed = round(time.monotonic() - t0, 3)
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        combined = stdout + "\n" + stderr

        axioms: List[str] = []
        m_ax = re.search(r"depends on axioms:\s*\[([^\]]*)\]", stdout)
        if m_ax:
            axioms = [a.strip() for a in m_ax.group(1).split(",") if a.strip()]
        no_axioms = "does not depend on any axioms" in stdout

        has_sorry_warning = ("declaration uses 'sorry'" in combined) or ("sorryAx" in axioms)
        has_native_ax = any(
            ax in ("Lean.ofReduceBool", "Lean.trustCompiler") or "_native.native_decide" in ax
            for ax in axioms
        )
        bad_axioms = [a for a in axioms if a not in allowed_axioms or a in FORBIDDEN_AXIOMS]
        saw_decl_output = (req_name in stdout) or no_axioms

        passed = (
            proc.returncode == 0
            and len(bad_axioms) == 0
            and not has_sorry_warning
            and not has_native_ax
            and saw_decl_output
        )

        if passed:
            reason = "lean_kernel_pass"
        elif has_sorry_warning:
            reason = "kernel_detected_sorry"
        elif has_native_ax:
            reason = "kernel_detected_native_decide"
        elif bad_axioms:
            reason = f"disallowed_axioms:{','.join(bad_axioms)}"
        elif proc.returncode != 0:
            reason = f"lean_rc_{proc.returncode}"
        else:
            reason = "missing_print_axioms_output"

        return {
            "pass": passed,
            "reason": reason,
            "required_decl_name": req_name,
            "sandbox_sha256": sandbox_sha256,
            "sorry_count": 1 if has_sorry_warning else 0,
            "native_decide_count": 1 if has_native_ax else 0,
            "axioms": axioms,
            "denylist_hits": [],
            "elapsed_sec": elapsed,
            "stdout": stdout[:1200],
            "stderr": stderr[:1200],
        }
    except subprocess.TimeoutExpired:
        elapsed = round(time.monotonic() - t0, 3)
        return {
            "pass": False,
            "reason": f"lean_timeout_{timeout_sec}s",
            "required_decl_name": req_name,
            "sandbox_sha256": sandbox_sha256,
            "sorry_count": 0,
            "native_decide_count": 0,
            "axioms": [],
            "denylist_hits": [],
            "elapsed_sec": elapsed,
            "stdout": "",
            "stderr": "timeout",
        }
    finally:
        tmp_path.unlink(missing_ok=True)


def cmd_index(args: argparse.Namespace) -> int:
    profile = load_json(Path(args.profile))
    repo_root = resolve_repo_root(profile, args.repo_root)
    summary = index_repository(profile, repo_root, include_declarations=args.include_declarations)
    if args.out:
        save_json(Path(args.out), summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    profile = load_json(Path(args.profile))
    report = audit_splits(profile, Path(args.train), Path(args.heldout))
    if args.out:
        save_json(Path(args.out), report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["pass"] else 1


def cmd_verify_lean(args: argparse.Namespace) -> int:
    profile = load_json(Path(args.profile))
    repo_root = resolve_repo_root(profile, args.repo_root)
    task = load_json(Path(args.task))
    cand_text = Path(args.candidate).read_text(encoding="utf-8")

    positive = verify_single_candidate(repo_root, task, cand_text, timeout_sec=args.timeout)
    result: Dict[str, Any] = {
        "profile_name": profile["name"],
        "repo_root": str(repo_root),
        "git_commit": detect_git_commit(repo_root),
        "lean_toolchain": detect_lean_toolchain(repo_root),
        "task_id": task.get("id", Path(args.task).stem),
        "positive_verification": positive,
    }

    overall_ok = bool(positive["pass"])

    if args.negative_control:
        neg_text = Path(args.negative_control).read_text(encoding="utf-8")
        neg = verify_single_candidate(repo_root, task, neg_text, timeout_sec=args.timeout)
        neg_rejected = not neg["pass"]
        result["negative_control"] = {
            "candidate_file": str(args.negative_control),
            "rejected_as_expected": neg_rejected,
            "result": neg,
        }
        overall_ok = overall_ok and neg_rejected

    result["overall_pass"] = overall_ok
    if args.out:
        save_json(Path(args.out), result)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if overall_ok else 1


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="omega_proof_explainer.py",
        description="Universal zero-dependency Lean 4 Proof Explainer CLI (index, audit, verify-lean).",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_idx = sub.add_parser("index", help="Index a Lean 4 repository's declarations, branches, and SHA-256s.")
    p_idx.add_argument("--profile", required=True, help="Path to repo profile JSON.")
    p_idx.add_argument("--out", help="Path to write JSON summary.")
    p_idx.add_argument("--repo-root", help="Optional override for profile repo_root.")
    p_idx.add_argument("--include-declarations", action="store_true", help="Include full declaration list in output JSON.")
    p_idx.set_defaults(func=cmd_index)

    p_aud = sub.add_parser("audit", help="Verify strict branch disjointness and zero held-out token leakage.")
    p_aud.add_argument("--profile", required=True, help="Path to repo profile JSON.")
    p_aud.add_argument("--train", required=True, help="Path to train JSONL.")
    p_aud.add_argument("--heldout", required=True, help="Path to heldout JSONL.")
    p_aud.add_argument("--out", help="Optional path to write audit report JSON.")
    p_aud.set_defaults(func=cmd_audit)

    p_ver = sub.add_parser("verify-lean", help="Verify a reconstructed Lean 4 proof via `lake env lean`.")
    p_ver.add_argument("--profile", required=True, help="Path to repo profile JSON.")
    p_ver.add_argument("--task", required=True, help="Path to task JSON.")
    p_ver.add_argument("--candidate", required=True, help="Path to candidate .lean file.")
    p_ver.add_argument("--negative-control", help="Optional path to broken/blocked .lean file (must be rejected).")
    p_ver.add_argument("--repo-root", help="Optional override for profile repo_root.")
    p_ver.add_argument("--timeout", type=int, default=120, help="Lean compiler timeout in seconds (default 120).")
    p_ver.add_argument("--out", help="Optional path to write verification result JSON.")
    p_ver.set_defaults(func=cmd_verify_lean)

    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

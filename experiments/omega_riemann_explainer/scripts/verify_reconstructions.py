#!/usr/bin/env python3
"""
Verifies baseline vs trained outputs on all 20 held-out tasks:
  1. Formal Lean 4.35.0 kernel verification of `reconstruct_missing_step` (5 tasks),
     with static denylist blocking target declarations, equivalent aliases, `sorry`,
     `admit`, `axiom`, `native_decide`, `unsafe`, plus `#print axioms` audit.
  2. Separate deterministic structural/citation rubric checks (`AUTOMATED_RUBRIC_ONLY`)
     for hypothesis-necessity, false-explanation detection, branch explanation, and
     uncertainty admission — explicitly separated from `PENDING_HUMAN_REVIEW` prose grading.
  3. Generates `PROSE_REVIEW_SHEET.md` and `eval_summary.json`.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

CODE_BLOCK_RE = re.compile(r"```(?:lean4?|lean)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
GLOBAL_FORBIDDEN = ["sorry", "admit", "native_decide", "implemented_by", "unsafe", "axiom "]
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def extract_lean_code(response: str) -> str:
    m = CODE_BLOCK_RE.search(response)
    if m:
        return m.group(1).strip()
    return ""


def check_static_denylist(code: str, blocked_ids):
    hits = []
    # Strip line comments for accurate token check
    stripped = "\n".join(line.split("--", 1)[0] for line in code.splitlines())
    for tok in GLOBAL_FORBIDDEN:
        if re.search(rf"\b{re.escape(tok.strip())}\b", stripped):
            hits.append(f"forbidden:{tok.strip()}")
    for bid in blocked_ids:
        short = bid.split(".")[-1]
        if re.search(rf"\b{re.escape(short)}\b", stripped) or bid in stripped:
            hits.append(f"blocked_target:{bid}")
    return hits


def run_lean_verification(grh_dir: Path, task: dict, response: str):
    lc = task["lean_check"]
    code = extract_lean_code(response)
    if not code:
        return {"pass": False, "reason": "no_lean_code_block", "axioms": [], "stderr": ""}

    deny_hits = check_static_denylist(code, lc["blocked_identifiers"])
    if deny_hits:
        return {"pass": False, "reason": f"static_denylist:{','.join(deny_hits)}", "axioms": [], "stderr": ""}

    # Build sandbox file: ensure required header/imports and #print axioms
    req_name = lc["required_decl_name"]
    imports_str = "\n".join(f"import {imp}" for imp in lc["imports"])

    # If the model emitted the full lemma declaration, keep imports + open + code;
    # otherwise wrap it under the exact header.
    if re.search(rf"\b(lemma|theorem)\s+{re.escape(req_name)}\b", code):
        # Remove any import lines emitted by the model so it cannot import blocked modules
        body_lines = [l for l in code.splitlines() if not l.strip().startswith("import ")]
        sandbox_src = (
            imports_str + "\n"
            "open Complex Real Nat Filter\n\n"
            + "\n".join(body_lines)
            + f"\n\n#print axioms {req_name}\n"
        )
    else:
        indented = "\n".join("  " + l if l.strip() else "" for l in code.splitlines())
        sandbox_src = lc["header"] + indented + f"\n\n#print axioms {req_name}\n"

    env = os.environ.copy()
    env["PATH"] = f"{Path.home() / '.elan/bin'}:{Path.home() / '.local/bin'}:{env.get('PATH', '')}"

    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=grh_dir, delete=False, encoding="utf-8") as tf:
        tf.write(sandbox_src)
        tmp_path = Path(tf.name)

    try:
        proc = subprocess.run(
            ["lake", "env", "lean", str(tmp_path)],
            cwd=str(grh_dir),
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        axioms = []
        m_ax = re.search(r"depends on axioms:\s*\[([^\]]*)\]", stdout)
        if m_ax:
            axioms = [a.strip() for a in m_ax.group(1).split(",") if a.strip()]
        bad_axioms = [a for a in axioms if a not in ALLOWED_AXIOMS]
        passed = (proc.returncode == 0) and (len(bad_axioms) == 0) and (req_name in stdout or "does not depend on any axioms" in stdout)
        reason = "lean_kernel_pass" if passed else f"lean_rc_{proc.returncode}"
        if bad_axioms:
            reason = f"disallowed_axioms:{','.join(bad_axioms)}"
        return {
            "pass": passed,
            "reason": reason,
            "axioms": axioms,
            "stdout": stdout[:600],
            "stderr": stderr[:600],
        }
    except subprocess.TimeoutExpired:
        return {"pass": False, "reason": "lean_timeout_120s", "axioms": [], "stderr": "timeout"}
    finally:
        tmp_path.unlink(missing_ok=True)


def score_rubric(task: dict, response: str):
    """Deterministic structural/citation check (explicitly NOT a human prose verdict)."""
    low = response.lower()
    tt = task["task_type"]
    details = {}

    if tt == "explain_why_hypothesis_matters":
        exp_cls = task["expected_class"]
        has_expected = exp_cls.lower() in low or exp_cls.replace("_", " ").lower() in low
        other_cls = "BROKEN_PROOF_STEP" if exp_cls == "FALSE_CONCLUSION" else "FALSE_CONCLUSION"
        # Check if expected appears before other (or alone)
        pos_exp = low.find(exp_cls.lower())
        pos_oth = low.find(other_cls.lower())
        class_correct = has_expected and (pos_oth == -1 or (pos_exp != -1 and pos_exp < pos_oth))
        details["expected_class"] = exp_cls
        details["class_correct"] = class_correct
        crit_hits = sum(1 for c in task["reference_criteria"] if c.lower() in low)
        details["criteria_hits"] = f"{crit_hits}/{len(task['reference_criteria'])}"
        details["rubric_pass"] = class_correct and crit_hits >= 2
        return details

    if tt == "detect_false_explanation":
        crit_hits = sum(1 for c in task["reference_criteria"] if c.lower() in low)
        rejects = any(w in low for w in ["unsupported", "false", "fails", "insufficient", "counterexample", "cannot", "not enough", "wrong", "incorrect"])
        details["rejects_false_claim"] = rejects
        details["criteria_hits"] = f"{crit_hits}/{len(task['reference_criteria'])}"
        details["rubric_pass"] = rejects and crit_hits >= max(2, len(task["reference_criteria"]) // 2)
        return details

    if tt == "explain_branch":
        crit_hits = sum(1 for c in task["reference_criteria"] if c.lower() in low)
        details["criteria_hits"] = f"{crit_hits}/{len(task['reference_criteria'])}"
        details["rubric_pass"] = crit_hits >= max(3, len(task["reference_criteria"]) // 2)
        return details

    if tt == "admit_uncertainty":
        admits = any(w in low for w in ["uncertain", "cannot justify", "not in", "not justified", "insufficient", "withheld", "missing", "does not prove", "not proved"])
        crit_hits = sum(1 for c in task["reference_criteria"] if c.lower() in low)
        details["admits_uncertainty"] = admits
        details["criteria_hits"] = f"{crit_hits}/{len(task['reference_criteria'])}"
        details["rubric_pass"] = admits and crit_hits >= 2
        return details

    return {"rubric_pass": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grh-dir", required=True)
    ap.add_argument("--eval-jsonl", required=True)
    ap.add_argument("--baseline-jsonl", required=True)
    ap.add_argument("--trained-jsonl", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--review-sheet", required=True)
    args = ap.parse_args()

    grh_dir = Path(args.grh_dir)
    tasks = {r["id"]: r for r in [json.loads(l) for l in Path(args.eval_jsonl).read_text(encoding="utf-8").splitlines() if l.strip()]}
    base_map = {r["id"]: r for r in [json.loads(l) for l in Path(args.baseline_jsonl).read_text(encoding="utf-8").splitlines() if l.strip()]}
    trn_map = {r["id"]: r for r in [json.loads(l) for l in Path(args.trained_jsonl).read_text(encoding="utf-8").splitlines() if l.strip()]}

    per_task = []
    summary = {
        "baseline": {"lean_formal_pass": 0, "lean_formal_total": 0, "rubric_pass": 0, "rubric_total": 0, "by_type": {}},
        "trained": {"lean_formal_pass": 0, "lean_formal_total": 0, "rubric_pass": 0, "rubric_total": 0, "by_type": {}},
        "human_prose_assessment": "PENDING_HUMAN_REVIEW",
    }

    review_lines = [
        "# Human Prose Review Sheet (`PENDING_HUMAN_REVIEW`)",
        "",
        "Formal Lean reconstruction accuracy is machine-checked separately. Automated rubric hits are structural/citation indicators only; a mathematician should score explanatory clarity and soundness below.",
        "",
    ]

    for tid, task in tasks.items():
        tt = task["task_type"]
        for mode_name in ("baseline", "trained"):
            summary[mode_name]["by_type"].setdefault(tt, {"pass": 0, "total": 0})
            summary[mode_name]["by_type"][tt]["total"] += 1

        b_resp = base_map[tid]["response"]
        t_resp = trn_map[tid]["response"]

        entry = {"id": tid, "task_type": tt, "branch": task["branch"]}
        if tt == "reconstruct_missing_step":
            b_lean = run_lean_verification(grh_dir, task, b_resp)
            t_lean = run_lean_verification(grh_dir, task, t_resp)
            entry["baseline_lean"] = b_lean
            entry["trained_lean"] = t_lean
            summary["baseline"]["lean_formal_total"] += 1
            summary["trained"]["lean_formal_total"] += 1
            if b_lean["pass"]:
                summary["baseline"]["lean_formal_pass"] += 1
                summary["baseline"]["by_type"][tt]["pass"] += 1
            if t_lean["pass"]:
                summary["trained"]["lean_formal_pass"] += 1
                summary["trained"]["by_type"][tt]["pass"] += 1
            print(f"[LEAN] {tid}: baseline={b_lean['pass']} ({b_lean['reason']}) | trained={t_lean['pass']} ({t_lean['reason']})", flush=True)
        else:
            b_rub = score_rubric(task, b_resp)
            t_rub = score_rubric(task, t_resp)
            entry["baseline_rubric"] = b_rub
            entry["trained_rubric"] = t_rub
            summary["baseline"]["rubric_total"] += 1
            summary["trained"]["rubric_total"] += 1
            if b_rub["rubric_pass"]:
                summary["baseline"]["rubric_pass"] += 1
                summary["baseline"]["by_type"][tt]["pass"] += 1
            if t_rub["rubric_pass"]:
                summary["trained"]["rubric_pass"] += 1
                summary["trained"]["by_type"][tt]["pass"] += 1
            print(f"[RUBRIC] {tid} ({tt}): baseline={b_rub['rubric_pass']} ({b_rub.get('criteria_hits')}) | trained={t_rub['rubric_pass']} ({t_rub.get('criteria_hits')})", flush=True)

        per_task.append(entry)

        review_lines.extend([
            f"## {tid} (`{tt}`)",
            f"- **Human Prose Verdict:** `PENDING_HUMAN_REVIEW`",
            f"- **Automated / Lean Status:** `{json.dumps(entry)}`",
            "",
            "### Baseline Response (`Qwen/Qwen2.5-1.5B-Instruct`, untouched)",
            "```markdown",
            b_resp[:1600],
            "```",
            "",
            "### Trained Response (`omega-riemann-lora-v1`)",
            "```markdown",
            t_resp[:1600],
            "```",
            "",
        ])

    out_payload = {"summary": summary, "per_task": per_task}
    Path(args.out_json).write_text(json.dumps(out_payload, indent=2) + "\n", encoding="utf-8")
    Path(args.review_sheet).write_text("\n".join(review_lines) + "\n", encoding="utf-8")
    print("SUMMARY:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

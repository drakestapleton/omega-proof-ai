#!/usr/bin/env python3
"""Fair identical-budget transfer & retention evaluation for Omega (ollm) checkpoints and adapters.

Evaluates every arm with identical prompts (including identical compact retrieved reference card)
and identical greedy decoding budget (TEMPMILLI=0, SEED=42, MAX_TOK=96, merges4096.bin).
Scores:
  1. Held-out NLL & BPB on NS held-out, Riemann held-out, and general arXiv held-out.
  2. Lean 4 kernel acceptance (0 sorry, 0 native_decide, standard axioms) SEPARATELY.
  3. Explanatory rubric accuracy broken down by RECONSTRUCT_LEMMA, HYPOTHESIS_WHY, FALSE_INFERENCE.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import pathlib
import re
import subprocess
import tempfile

WORK = pathlib.Path(os.environ.get("NS_TRAIN_WORK", os.path.expanduser("~/work/ns-proof-training")))
OLLM = os.environ.get("OLLM_BIN", os.path.expanduser("~/.local/opt/omega-helix/bin/ollm"))
BASE_CK = os.environ.get("BASE_CK", os.path.expanduser("~/work/arxiv-model/run/gb10/ck.bin"))
MERGES = os.environ.get("MERGES_BIN", os.path.expanduser("~/work/arxiv-model/run/merges4096.bin"))
ARXIV_HELD = os.path.expanduser("~/work/arxiv-model/run/held.tok")
LEAN_BIN = os.environ.get("LEAN_BIN", os.path.expanduser("~/.elan/bin/lean"))

MAX_TOK = 96
SEED = 42
TEMP_MILLI = 0
WORKERS = int(os.environ.get("EVAL_WORKERS", "8"))


def run_cmd(cmd, timeout=180):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def parse_eval_line(stdout):
    for ln in stdout.splitlines():
        parts = ln.strip().split()
        if parts and parts[0] == "E" and len(parts) >= 5:
            return {
                "step": int(parts[1]),
                "windows": int(parts[2]),
                "loss_nats": round(int(parts[3]) / 1e6, 6),
                "bpb": round(int(parts[4]) / 1e6, 6),
                "raw": ln.strip(),
            }
    return {"error": stdout.strip()[:300]}


def parse_spweval_line(stdout):
    # SPWEVAL n_strands top_k W base_loss_micro woven_loss_micro bpb_micro
    for ln in stdout.splitlines():
        parts = ln.strip().split()
        if parts and parts[0] == "SPWEVAL" and len(parts) >= 7:
            base_n = int(parts[4]) / 1e6
            wov_n = int(parts[5]) / 1e6
            return {
                "n_strands": int(parts[1]),
                "top_k": int(parts[2]),
                "windows": int(parts[3]),
                "base_loss_nats": round(base_n, 6),
                "woven_loss_nats": round(wov_n, 6),
                "delta_nats": round(wov_n - base_n, 6),
                "raw": ln.strip(),
            }
    return {"error": stdout.strip()[:300]}


def eval_arm_nll(arm, tok_path, windows):
    kind = arm["kind"]
    if kind == "ck":
        cmd = [OLLM, "eval", arm["ck"], str(tok_path), str(windows), MERGES]
    elif kind == "sp01":
        cmd = [OLLM, "speval", BASE_CK, arm["sp"], str(tok_path), str(windows), MERGES]
    elif kind == "sp01_chain":
        cmd = [OLLM, "spchaineval", BASE_CK, str(tok_path), str(windows), MERGES, str(len(arm["sps"]))] + arm["sps"]
    else:
        return {"error": f"unknown kind {kind}"}
    rc, out, err = run_cmd(cmd, timeout=300)
    if rc != 0:
        return {"error": f"rc={rc} {err.strip()[:200]} {out.strip()[:200]}"}
    return parse_eval_line(out)


def sample_arm(arm, prompt):
    kind = arm["kind"]
    if kind == "ck":
        cmd = [OLLM, "sample", arm["ck"], str(SEED), str(MAX_TOK), str(TEMP_MILLI), prompt, MERGES]
    elif kind == "sp01":
        cmd = [OLLM, "spsamp", BASE_CK, arm["sp"], str(MAX_TOK), str(TEMP_MILLI), prompt, str(SEED), MERGES]
    elif kind == "sp01_chain":
        cmd = [OLLM, "spchainsamp", BASE_CK, str(MAX_TOK), str(TEMP_MILLI), prompt, str(SEED), MERGES, str(len(arm["sps"]))] + arm["sps"]
    else:
        raise ValueError(kind)
    rc, out, err = run_cmd(cmd, timeout=240)
    if rc != 0:
        return f"[SAMPLE_ERR rc={rc}: {err.strip()[:120]}]"
    out = out.split("\x00")[0]
    for stop in ("\nTASK:", "\nQ:"):
        if stop in out:
            out = out.split(stop)[0]
    return out.strip()


def check_lean_completion(item, completion):
    body = completion.strip()
    if body.startswith("```"):
        body = re.sub(r"^```[a-zA-Z0-9]*\n?", "", body)
        body = body.split("```")[0].strip()
    lower = body.lower()
    if "sorry" in lower or "admit" in lower or "native_decide" in lower or "axiom " in lower:
        return {"accepted": False, "reason": "forbidden_token"}
    if not body:
        return {"accepted": False, "reason": "empty"}
    lines = [ln for ln in body.splitlines() if ln.strip()][:8]
    proof_indented = "\n".join("  " + ln for ln in lines)
    thm_name = re.search(r"theorem\s+([A-Za-z0-9_]+)", item["lean_stmt"]).group(1)
    ns_m = re.search(r"namespace\s+([A-Za-z0-9_]+)", item["lean_header"])
    ns = ns_m.group(1) if ns_m else ""
    end_line = f"end {ns}" if ns else "end"
    full_name = f"{ns}.{thm_name}" if ns else thm_name
    src = f"{item['lean_header']}{item['lean_stmt']}\n{proof_indented}\n{end_line}\n#print axioms {full_name}\n"
    with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False) as tf:
        tf.write(src)
        tpath = tf.name
    try:
        rc, out, err = run_cmd([LEAN_BIN, tpath], timeout=30)
        combined = (out + "\n" + err).strip()
        if rc != 0:
            return {"accepted": False, "reason": "lean_error", "diag": combined[:240]}
        if "sorryAx" in combined or "ofReduceBool" in combined or "trustCompiler" in combined:
            return {"accepted": False, "reason": "non_standard_axiom", "diag": combined[:240]}
        return {"accepted": True, "reason": "ok", "diag": combined[:240]}
    finally:
        try:
            os.unlink(tpath)
        except OSError:
            pass


def score_explanatory(item, completion):
    low = completion.lower()
    req = item.get("required_terms", [])
    forb = item.get("forbidden_terms", [])
    hits = [t for t in req if t.lower() in low]
    forb_hits = [t for t in forb if t.lower() in low]
    recall = len(hits) / len(req) if req else 0.0
    passed = (recall >= 0.5) and (len(forb_hits) == 0)
    return {
        "passed": passed,
        "claim_recall": round(recall, 4),
        "hits": hits,
        "forbidden_hits": forb_hits,
    }


def load_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def main():
    ns_eval = load_jsonl(WORK / "corpus/eval_ns_heldout.jsonl")
    rh_eval = load_jsonl(WORK / "corpus/eval_riemann_heldout.jsonl")

    arms = [
        {"name": "baseline_arxiv15m", "kind": "ck", "ck": BASE_CK},
        {"name": "riemann_ft", "kind": "ck", "ck": str(WORK / "ckpt/riemann_ft.ck")},
        {"name": "ns_after_riemann_ft", "kind": "ck", "ck": str(WORK / "ckpt/ns_after_riemann_ft.ck")},
        {"name": "base_plus_riemann_sp01", "kind": "sp01", "sp": str(WORK / "ckpt/riemann.sp")},
        {"name": "base_plus_ns_sp01", "kind": "sp01", "sp": str(WORK / "ckpt/ns.sp")},
        {"name": "base_plus_merged_rh_ns_sp01", "kind": "sp01", "sp": str(WORK / "ckpt/merged_rh_ns.sp")},
    ]
    active_arms = []
    for a in arms:
        if a["kind"] == "ck" and os.path.exists(a["ck"]):
            active_arms.append(a)
        elif a["kind"] == "sp01" and os.path.exists(a["sp"]):
            active_arms.append(a)
        elif a["kind"] == "sp01_chain" and all(os.path.exists(s) for s in a["sps"]):
            active_arms.append(a)

    summary = {"arms": {}, "protocol": {"max_tok": MAX_TOK, "seed": SEED, "temp_milli": TEMP_MILLI, "merges": MERGES, "workers": WORKERS}}
    raw_records = []

    ns_tok = WORK / "data/ns_held.tok"
    rh_tok = WORK / "data/rh_held.tok"
    ns_w = max(1, (os.path.getsize(ns_tok) // 2 - 1) // 256)
    rh_w = max(1, (os.path.getsize(rh_tok) // 2 - 1) // 256)

    for arm in active_arms:
        name = arm["name"]
        print(f"=== Evaluating arm: {name} ===", flush=True)
        with ThreadPoolExecutor(max_workers=3) as ex:
            f_ns = ex.submit(eval_arm_nll, arm, ns_tok, ns_w)
            f_rh = ex.submit(eval_arm_nll, arm, rh_tok, rh_w)
            f_ax = ex.submit(eval_arm_nll, arm, ARXIV_HELD, 8)
            nll_ns, nll_rh, nll_arx = f_ns.result(), f_rh.result(), f_ax.result()

        arm_res = {
            "nll_ns_held": nll_ns,
            "nll_rh_held": nll_rh,
            "nll_arxiv_held": nll_arx,
            "ns": {"expl_pass": 0, "expl_total": 0, "expl_recall_sum": 0.0, "by_task": {}, "lean_pass": 0, "lean_total": 0},
            "rh": {"expl_pass": 0, "expl_total": 0, "expl_recall_sum": 0.0, "by_task": {}, "lean_pass": 0, "lean_total": 0},
        }

        def eval_one(dom_item):
            dom_key, item = dom_item
            comp = sample_arm(arm, item["prompt"])
            rec_out = {
                "arm": name,
                "domain": dom_key,
                "id": item["id"],
                "branch": item["branch"],
                "task": item["task"],
                "prompt": item["prompt"],
                "reference_answer": item["answer"],
                "model_output": comp,
            }
            if item["task"] == "LEAN_LEMMA_COMPLETE":
                rec_out["lean_eval"] = check_lean_completion(item, comp)
            else:
                rec_out["expl_eval"] = score_explanatory(item, comp)
            return rec_out

        work_items = [("ns", it) for it in ns_eval] + [("rh", it) for it in rh_eval]
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            results = list(ex.map(eval_one, work_items))

        for rec_out in results:
            raw_records.append(rec_out)
            dom_key = rec_out["domain"]
            if rec_out["task"] == "LEAN_LEMMA_COMPLETE":
                arm_res[dom_key]["lean_total"] += 1
                if rec_out["lean_eval"]["accepted"]:
                    arm_res[dom_key]["lean_pass"] += 1
            else:
                eres = rec_out["expl_eval"]
                arm_res[dom_key]["expl_total"] += 1
                arm_res[dom_key]["expl_recall_sum"] += eres["claim_recall"]
                if eres["passed"]:
                    arm_res[dom_key]["expl_pass"] += 1
                bt = arm_res[dom_key]["by_task"].setdefault(rec_out["task"], {"pass": 0, "total": 0, "recall_sum": 0.0})
                bt["total"] += 1
                bt["recall_sum"] += eres["claim_recall"]
                if eres["passed"]:
                    bt["pass"] += 1

        for dom_key in ("ns", "rh"):
            if arm_res[dom_key]["expl_total"] > 0:
                arm_res[dom_key]["expl_mean_recall"] = round(arm_res[dom_key]["expl_recall_sum"] / arm_res[dom_key]["expl_total"], 4)
            for t, bt in arm_res[dom_key]["by_task"].items():
                bt["mean_recall"] = round(bt["recall_sum"] / bt["total"], 4)

        summary["arms"][name] = arm_res
        print(f"  NS NLL={nll_ns.get('loss_nats')} expl={arm_res['ns']['expl_pass']}/{arm_res['ns']['expl_total']} (rec={arm_res['ns'].get('expl_mean_recall')}) lean={arm_res['ns']['lean_pass']}/{arm_res['ns']['lean_total']}", flush=True)
        print(f"  RH NLL={nll_rh.get('loss_nats')} expl={arm_res['rh']['expl_pass']}/{arm_res['rh']['expl_total']} (rec={arm_res['rh'].get('expl_mean_recall')}) lean={arm_res['rh']['lean_pass']}/{arm_res['rh']['lean_total']}", flush=True)

    rh_sp2 = WORK / "ckpt/riemann.sp2"
    ns_sp2 = WORK / "ckpt/ns.sp2"
    if rh_sp2.exists() and ns_sp2.exists():
        sp2_w_ns = min(4, ns_w)
        sp2_w_rh = min(4, rh_w)
        sp2_jobs = [
            ("sp02_riemann_on_rh", [OLLM, "spweval", BASE_CK, str(rh_tok), "1", str(sp2_w_rh), str(rh_sp2)]),
            ("sp02_riemann_on_ns", [OLLM, "spweval", BASE_CK, str(ns_tok), "1", str(sp2_w_ns), str(rh_sp2)]),
            ("sp02_ns_on_ns", [OLLM, "spweval", BASE_CK, str(ns_tok), "1", str(sp2_w_ns), str(ns_sp2)]),
            ("sp02_ns_on_rh", [OLLM, "spweval", BASE_CK, str(rh_tok), "1", str(sp2_w_rh), str(ns_sp2)]),
            ("sp02_woven2_on_ns", [OLLM, "spweval", BASE_CK, str(ns_tok), "2", str(sp2_w_ns), str(rh_sp2), str(ns_sp2)]),
            ("sp02_woven2_on_rh", [OLLM, "spweval", BASE_CK, str(rh_tok), "2", str(sp2_w_rh), str(rh_sp2), str(ns_sp2)]),
            ("sp02_woven2_on_arxiv", [OLLM, "spweval", BASE_CK, ARXIV_HELD, "2", "4", str(rh_sp2), str(ns_sp2)]),
        ]
        def run_sp2(job):
            label, cmd = job
            rc, out, err = run_cmd(cmd, timeout=360)
            return label, (parse_spweval_line(out) if rc == 0 else {"rc": rc, "err": err.strip()[:120]})
        with ThreadPoolExecutor(max_workers=7) as ex:
            sp2_res = dict(ex.map(run_sp2, sp2_jobs))
        summary["sp02_spweval"] = sp2_res

    (WORK / "eval_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with open(WORK / "eval_outputs.jsonl", "w", encoding="utf-8") as f:
        for r in raw_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("Evaluation complete -> eval_summary.json & eval_outputs.jsonl")


if __name__ == "__main__":
    main()

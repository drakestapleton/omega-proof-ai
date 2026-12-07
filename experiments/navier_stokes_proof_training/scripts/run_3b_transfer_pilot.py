#!/usr/bin/env python3
"""Track 2: Transfer pilot resuming from the pre-existing sibling Riemann-trained 3B LoRA
(`experiments/omega_riemann_explainer/results/v2/omega-riemann-v2-lora-best`).

Trains strictly on `corpus/ns_train.jsonl` (NS-B1..NS-B5, 45 train / 8 internal valid, zero held-out
leakage) and evaluates all 3 arms under identical retrieval cards and greedy decoding budgets
(temp=0.0, max_tokens=220, seed=42):
  1. qwen25_3b_baseline (mlx-community/Qwen2.5-3B-Instruct-4bit, pre-Nov-2026)
  2. qwen25_3b_riemann_v2_lora (pre-existing Riemann checkpoint)
  3. qwen25_3b_ns_after_riemann_lora (resumed from Riemann checkpoint on NS-B1..NS-B5)

Scores Lean 4 kernel acceptance (0 sorry, 0 native_decide, standard axioms) SEPARATELY from
explanatory rubric accuracy across held-out NS (18 expl + 6 Lean) and held-out Riemann
(12 expl + 6 Lean), plus records verbatim responses to the core synthesis question.
"""
import hashlib
import json
import math
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

os.environ["DO_NOT_TRACK"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DISABLE_TELEMETRY"] = "1"
os.environ["DISABLE_ERROR_REPORTING"] = "1"

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[1]
CORPUS_DIR = ROOT / "corpus"
ART_DIR = ROOT / "artifacts"
LOGS_DIR = ART_DIR / "logs"

MODEL_ID = "mlx-community/Qwen2.5-3B-Instruct-4bit"
RIEMANN_BEST_DIR = (
    REPO_ROOT
    / "experiments"
    / "omega_riemann_explainer"
    / "results"
    / "v2"
    / "omega-riemann-v2-lora-best"
)
RIEMANN_ADAPTER_FILE = RIEMANN_BEST_DIR / "adapters.safetensors"

MLX_DATA_DIR = ART_DIR / "mlx_ns_data"
ADAPTER_WORK_DIR = ART_DIR / "omega-ns-after-riemann-3b-lora"
ADAPTER_BEST_DIR = ART_DIR / "omega-ns-after-riemann-3b-lora-best"
TRAIN_LOG_PATH = LOGS_DIR / "mlx_3b_train.log"
EVAL_SUMMARY_PATH = ART_DIR / "eval_3b_summary.json"
EVAL_OUTPUTS_PATH = ART_DIR / "eval_3b_outputs.jsonl"

LEAN_BIN = os.environ.get("LEAN_BIN", os.path.expanduser("~/.elan/bin/lean"))
PYTHON_BIN = sys.executable

SYS_EXPL = (
    "You are Omega, a mathematical proof assistant. Answer concisely and rigorously using the "
    "provided reference card, identifying exact equations, proof obligations, and any logical fallacies."
)
SYS_LEAN = (
    "You are Omega, a Lean 4 formal proof assistant. Output ONLY valid Lean 4 tactic lines to "
    "complete the theorem proof after `:= by`. Never use `sorry`, `admit`, `native_decide`, or new axioms."
)

CORE_QUESTION = (
    "How can a smooth push produce arbitrarily large local speed in finite time, "
    "and where does the proof establish that the push itself stays smooth?"
)

SEED = 42
MAX_TOKENS = 220
ITERS = 60
SAVE_EVERY = 20
LR = "3e-5"
NUM_LAYERS = 8
MAX_SEQ_LEN = 768

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(s: str) -> str:
    return ANSI_RE.sub("", s)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def system_for_task(task: str) -> str:
    return SYS_LEAN if task == "LEAN_LEMMA_COMPLETE" else SYS_EXPL


def prepare_ns_mlx_data() -> dict:
    recs = load_jsonl(CORPUS_DIR / "ns_train.jsonl")
    assert len(recs) == 53, f"Expected 53 NS train records, got {len(recs)}"
    # Verify zero held-out branches
    for r in recs:
        assert not r["branch"].startswith("NS-HOLD"), f"Leakage: {r['branch']}"
        assert not r["branch"].startswith("RH-HOLD"), f"Leakage: {r['branch']}"

    rng = random.Random(SEED)
    idxs = list(range(len(recs)))
    rng.shuffle(idxs)
    val_idxs = set(idxs[:8])
    train_rows, valid_rows = [], []
    for i, r in enumerate(recs):
        msg_obj = {
            "messages": [
                {"role": "system", "content": system_for_task(r["task"])},
                {"role": "user", "content": r["prompt"]},
                {"role": "assistant", "content": r["answer"]},
            ]
        }
        if i in val_idxs:
            valid_rows.append(msg_obj)
        else:
            train_rows.append(msg_obj)

    MLX_DATA_DIR.mkdir(parents=True, exist_ok=True)
    (MLX_DATA_DIR / "train.jsonl").write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in train_rows) + "\n",
        encoding="utf-8",
    )
    (MLX_DATA_DIR / "valid.jsonl").write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in valid_rows) + "\n",
        encoding="utf-8",
    )
    return {"train_count": len(train_rows), "valid_count": len(valid_rows)}


def parse_val_losses(raw_log: str) -> list[dict]:
    clean = strip_ansi(raw_log)
    pts = {}
    for m in re.finditer(
        r"(?:Iter\s+(\d+):\s+Val\s+loss|^\s*(\d+)\s+val)\s+([0-9]+\.[0-9]+|nan)",
        clean,
        re.IGNORECASE | re.MULTILINE,
    ):
        it = int(m.group(1) or m.group(2))
        v = float("nan") if m.group(3).lower() == "nan" else float(m.group(3))
        pts[it] = v
    if not pts:
        for line in clean.splitlines():
            m = re.search(r"^\s*(\d+)\s+(?:[0-9.]+|-|—)\s+([0-9]+\.[0-9]+|nan)\b", line)
            if m:
                it = int(m.group(1))
                v = float("nan") if m.group(2).lower() == "nan" else float(m.group(2))
                pts[it] = v
    return [{"iter": k, "val_loss": pts[k]} for k in sorted(pts)]


def check_safetensors_finite(path: Path) -> tuple[bool, int]:
    arrs = mx.load(str(path))
    n_tensors = 0
    for _, arr in arrs.items():
        n_tensors += 1
        if bool(mx.any(mx.isnan(arr)).item()) or bool(mx.any(mx.isinf(arr)).item()):
            return False, n_tensors
    return True, n_tensors


def train_ns_lora() -> dict:
    if ADAPTER_WORK_DIR.exists():
        shutil.rmtree(ADAPTER_WORK_DIR)
    if ADAPTER_BEST_DIR.exists():
        shutil.rmtree(ADAPTER_BEST_DIR)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    cmd = [
        PYTHON_BIN,
        "-m",
        "mlx_lm",
        "lora",
        "--model",
        MODEL_ID,
        "--train",
        "--data",
        str(MLX_DATA_DIR),
        "--resume-adapter-file",
        str(RIEMANN_ADAPTER_FILE),
        "--adapter-path",
        str(ADAPTER_WORK_DIR),
        "--iters",
        str(ITERS),
        "--batch-size",
        "1",
        "--num-layers",
        str(NUM_LAYERS),
        "--learning-rate",
        LR,
        "--max-seq-length",
        str(MAX_SEQ_LEN),
        "--mask-prompt",
        "--grad-checkpoint",
        "--seed",
        str(SEED),
        "--val-batches",
        "8",
        "--steps-per-eval",
        str(SAVE_EVERY),
        "--save-every",
        str(SAVE_EVERY),
        "--steps-per-report",
        "10",
    ]
    print("Running mlx_lm lora:", " ".join(cmd), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    elapsed = round(time.time() - t0, 2)
    TRAIN_LOG_PATH.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"mlx_lm lora failed rc={proc.returncode}:\n{proc.stdout[-2000:]}")

    val_curve = parse_val_losses(proc.stdout)
    print("Parsed val_curve:", val_curve, flush=True)

    # Select best finite saved checkpoint among 0000020, 0000040, 0000060
    candidates = []
    val_by_iter = {p["iter"]: p["val_loss"] for p in val_curve}
    for it in range(SAVE_EVERY, ITERS + 1, SAVE_EVERY):
        ckpt_file = ADAPTER_WORK_DIR / f"{it:07d}_adapters.safetensors"
        if not ckpt_file.exists() and it == ITERS:
            ckpt_file = ADAPTER_WORK_DIR / "adapters.safetensors"
        if not ckpt_file.exists():
            continue
        ok_fin, n_tens = check_safetensors_finite(ckpt_file)
        vloss = val_by_iter.get(it, float("inf"))
        if ok_fin and math.isfinite(vloss):
            candidates.append((vloss, it, ckpt_file, n_tens))

    if not candidates:
        # Fallback to final adapters.safetensors if finite
        final_file = ADAPTER_WORK_DIR / "adapters.safetensors"
        ok_fin, n_tens = check_safetensors_finite(final_file)
        if not ok_fin:
            raise RuntimeError("All saved checkpoints contained NaN/Inf!")
        best_vloss, best_iter, best_file, best_ntens = (
            val_by_iter.get(ITERS, float("nan")),
            ITERS,
            final_file,
            n_tens,
        )
    else:
        candidates.sort(key=lambda x: x[0])
        best_vloss, best_iter, best_file, best_ntens = candidates[0]

    ADAPTER_BEST_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_file, ADAPTER_BEST_DIR / "adapters.safetensors")
    shutil.copy2(ADAPTER_WORK_DIR / "adapter_config.json", ADAPTER_BEST_DIR / "adapter_config.json")

    best_sha = sha256_file(ADAPTER_BEST_DIR / "adapters.safetensors")
    best_bytes = (ADAPTER_BEST_DIR / "adapters.safetensors").stat().st_size
    cfg_sha = sha256_file(ADAPTER_BEST_DIR / "adapter_config.json")
    return {
        "command": " ".join(cmd),
        "runtime_seconds": elapsed,
        "val_curve": val_curve,
        "selected_best_iter": best_iter,
        "selected_best_val_loss": best_vloss,
        "tensors_checked_finite": best_ntens,
        "best_adapter_sha256": best_sha,
        "best_adapter_bytes": best_bytes,
        "best_config_sha256": cfg_sha,
    }


def extract_lean_tactics(completion: str) -> str:
    body = completion.strip()
    if "```" in body:
        m = re.search(r"```(?:lean4?|lean)?\s*\n(.*?)```", body, re.DOTALL)
        if m:
            body = m.group(1).strip()
        else:
            body = re.sub(r"^```[a-zA-Z0-9]*\n?", "", body).replace("```", "").strip()
    if ":= by" in body:
        body = body.split(":= by", 1)[1].strip()
    elif ":=by" in body:
        body = body.split(":=by", 1)[1].strip()
    # Drop trailing `end ...` or `#print` if echoed
    clean_lines = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("end ") or s == "end" or s.startswith("#print"):
            break
        clean_lines.append(s)
    return "\n".join(clean_lines[:10])


def check_lean_completion(item: dict, completion: str) -> dict:
    body = extract_lean_tactics(completion)
    lower = body.lower()
    if "sorry" in lower or "admit" in lower or "native_decide" in lower or "axiom " in lower:
        return {"accepted": False, "reason": "forbidden_token", "extracted": body[:180]}
    if not body:
        return {"accepted": False, "reason": "empty", "extracted": ""}
    proof_indented = "\n".join("  " + ln for ln in body.splitlines())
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
        p = subprocess.run([LEAN_BIN, tpath], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
        combined = (p.stdout + "\n" + p.stderr).strip()
        if p.returncode != 0:
            return {"accepted": False, "reason": "lean_error", "extracted": body[:180], "diag": combined[:240]}
        if "sorryAx" in combined or "ofReduceBool" in combined or "trustCompiler" in combined:
            return {"accepted": False, "reason": "non_standard_axiom", "extracted": body[:180], "diag": combined[:240]}
        return {"accepted": True, "reason": "ok", "extracted": body[:180], "diag": combined[:240]}
    finally:
        try:
            os.unlink(tpath)
        except OSError:
            pass


def score_explanatory(item: dict, completion: str) -> dict:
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


def eval_arm(arm_name: str, adapter_path: str | None, ns_items: list[dict], rh_items: list[dict], out_fh) -> dict:
    print(f"\n=== Evaluating {arm_name} (adapter={adapter_path}) ===", flush=True)
    mx.random.seed(SEED)
    model, tokenizer = load(MODEL_ID, adapter_path=adapter_path)
    sampler = make_sampler(temp=0.0)

    def gen_one(sys_prompt: str, user_prompt: str, max_toks: int = MAX_TOKENS) -> str:
        msgs = [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_prompt},
        ]
        prompt = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        return generate(model, tokenizer, prompt=prompt, max_tokens=max_toks, sampler=sampler, verbose=False).strip()

    arm_summary = {"adapter_path": adapter_path}
    for dom_name, items in [("ns", ns_items), ("riemann", rh_items)]:
        expl_total = expl_pass = lean_total = lean_accept = 0
        recalls = []
        by_task = {}
        for idx, it in enumerate(items, 1):
            comp = gen_one(system_for_task(it["task"]), it["prompt"])
            rec = {
                "arm": arm_name,
                "domain": dom_name,
                "id": it["id"],
                "branch": it["branch"],
                "task": it["task"],
                "completion": comp,
            }
            if it["task"] == "LEAN_LEMMA_COMPLETE":
                lean_total += 1
                res = check_lean_completion(it, comp)
                rec["lean_eval"] = res
                if res["accepted"]:
                    lean_accept += 1
            else:
                expl_total += 1
                res = score_explanatory(it, comp)
                rec["expl_eval"] = res
                recalls.append(res["claim_recall"])
                if res["passed"]:
                    expl_pass += 1
                bt = by_task.setdefault(it["task"], {"total": 0, "passed": 0, "recalls": []})
                bt["total"] += 1
                if res["passed"]:
                    bt["passed"] += 1
                bt["recalls"].append(res["claim_recall"])
            out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out_fh.flush()

        by_task_summary = {
            k: {
                "passed": v["passed"],
                "total": v["total"],
                "mean_claim_recall": round(sum(v["recalls"]) / len(v["recalls"]), 4),
            }
            for k, v in sorted(by_task.items())
        }
        arm_summary[dom_name] = {
            "expl_pass": expl_pass,
            "expl_total": expl_total,
            "expl_pass_rate": round(expl_pass / expl_total, 4) if expl_total else 0.0,
            "expl_mean_claim_recall": round(sum(recalls) / len(recalls), 4) if recalls else 0.0,
            "expl_by_task": by_task_summary,
            "lean_accept": lean_accept,
            "lean_total": lean_total,
            "lean_accept_rate": round(lean_accept / lean_total, 4) if lean_total else 0.0,
        }
        print(
            f"  [{arm_name} | {dom_name}] expl={expl_pass}/{expl_total} "
            f"(recall={arm_summary[dom_name]['expl_mean_claim_recall']:.4f}) | "
            f"lean={lean_accept}/{lean_total}",
            flush=True,
        )

    # Core synthesis question
    core_comp = gen_one(SYS_EXPL, CORE_QUESTION, max_toks=260)
    out_fh.write(
        json.dumps(
            {
                "arm": arm_name,
                "domain": "core_question",
                "id": "core_question",
                "branch": "SYNTHESIS",
                "task": "CORE_SYNTHESIS",
                "prompt": CORE_QUESTION,
                "completion": core_comp,
            },
            ensure_ascii=False,
        )
        + "\n"
    )
    out_fh.flush()
    arm_summary["core_question_excerpt"] = core_comp[:320]

    # Free Metal memory cleanly between arms
    del model, tokenizer
    mx.clear_cache()
    return arm_summary


def main():
    assert RIEMANN_ADAPTER_FILE.exists(), f"Missing pre-existing Riemann checkpoint: {RIEMANN_ADAPTER_FILE}"
    t_all = time.time()
    split_info = prepare_ns_mlx_data()
    train_info = train_ns_lora()

    ns_items = load_jsonl(CORPUS_DIR / "eval_ns_heldout.jsonl")
    rh_items = load_jsonl(CORPUS_DIR / "eval_riemann_heldout.jsonl")

    arms = [
        ("qwen25_3b_baseline", None),
        ("qwen25_3b_riemann_v2_lora", str(RIEMANN_BEST_DIR)),
        ("qwen25_3b_ns_after_riemann_lora", str(ADAPTER_BEST_DIR)),
    ]

    results = {}
    with EVAL_OUTPUTS_PATH.open("w", encoding="utf-8") as out_fh:
        for arm_name, adapter_path in arms:
            results[arm_name] = eval_arm(arm_name, adapter_path, ns_items, rh_items, out_fh)

    summary = {
        "model_id": MODEL_ID,
        "upstream_base_model": "Qwen/Qwen2.5-3B-Instruct (Sept 2024, pre-Nov-2026)",
        "riemann_source_adapter": {
            "path": "experiments/omega_riemann_explainer/results/v2/omega-riemann-v2-lora-best",
            "sha256": sha256_file(RIEMANN_ADAPTER_FILE),
            "bytes": RIEMANN_ADAPTER_FILE.stat().st_size,
        },
        "data_split": split_info,
        "training": train_info,
        "eval_budget": {
            "temp": 0.0,
            "seed": SEED,
            "max_tokens": MAX_TOKENS,
            "ns_heldout_count": len(ns_items),
            "riemann_heldout_count": len(rh_items),
            "lean_bin": LEAN_BIN,
        },
        "hardware": {
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "total_runtime_seconds": round(time.time() - t_all, 2),
        "arms": results,
    }
    EVAL_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nWrote {EVAL_SUMMARY_PATH} (total {summary['total_runtime_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()

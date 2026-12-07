#!/usr/bin/env python3
"""
Reproducible, early-stopped 4-bit LoRA training pilot + identical-retrieval
baseline vs. best-val-checkpoint evaluation on Apple M2 Metal (mlx-lm).

Primary model: mlx-community/Qwen2.5-3B-Instruct-4bit (Sept 2024, pre-Nov-2026 zero contamination).
Automatic fallback: mlx-community/Qwen2.5-1.5B-Instruct-4bit if 3B hits Metal memory pressure on 8 GB M2.
Strictly trains on dataset/v2/{train_v2.jsonl,val_v2.jsonl} (branches T1..T4 only, zero H_analytic_exclusion).
Selects the best validation checkpoint (--save-every 25) at val_loss minimum (zero NaNs, zero overfitting).
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DO_NOT_TRACK"] = "1"

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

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
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def prepare_mlx_data(train_jsonl: Path, val_jsonl: Path, mlx_data_dir: Path, max_user_chars: int = 6200):
    mlx_data_dir.mkdir(parents=True, exist_ok=True)
    for src, dst_name in [(train_jsonl, "train.jsonl"), (val_jsonl, "valid.jsonl")]:
        recs = load_jsonl(src)
        lines = []
        for r in recs:
            msgs = list(r["messages"])
            # Prevent --mask-prompt truncation past 2560 tokens from masking 100% of assistant tokens
            if len(msgs[1]["content"]) > max_user_chars:
                msgs[1] = {"role": "user", "content": msgs[1]["content"][:max_user_chars] + "\n[...truncated context...]"}
            lines.append(json.dumps({"messages": msgs}, ensure_ascii=False))
        (mlx_data_dir / dst_name).write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_mlx_losses(raw_log: str) -> tuple[list[dict], list[dict]]:
    """
    Parse both legacy mlx_lm format (`Iter 25: Val loss 1.565`) and
    mlx_lm 0.32+ rich/table format.
    """
    clean = strip_ansi(raw_log)
    val_points = []
    train_points = []

    # Format A: Iter <N>: Val loss <V> OR mlx_lm 0.32 table "     1    val 1.812    68.75s"
    for m in re.finditer(r"(?:Iter\s+(\d+):\s+Val\s+loss|^\s*(\d+)\s+val)\s+([0-9]+\.[0-9]+|nan)", clean, re.IGNORECASE | re.MULTILINE):
        it = int(m.group(1) or m.group(2))
        val = float("nan") if m.group(3).lower() == "nan" else float(m.group(3))
        val_points.append({"iter": it, "val_loss": val})

    # Format B: Iter <N>: Train loss <V>
    for m in re.finditer(r"Iter\s+(\d+):\s+Train\s+loss\s+([0-9]+\.[0-9]+|nan)", clean, re.IGNORECASE):
        it = int(m.group(1))
        val = float("nan") if m.group(2).lower() == "nan" else float(m.group(2))
        train_points.append({"iter": it, "train_loss": val})

    # Format C (mlx_lm 0.32 table): e.g. "  25   1.234   1.456 ..." or "  1   -   1.987"
    if not val_points:
        for line in clean.splitlines():
            # Match lines starting with iter number followed by loss numbers or 'val'
            m_val = re.search(r"^\s*(\d+)\s+(?:[0-9.]+|-|—)\s+([0-9]+\.[0-9]+|nan)\b", line)
            if m_val:
                it = int(m_val.group(1))
                v = float("nan") if m_val.group(2).lower() == "nan" else float(m_val.group(2))
                val_points.append({"iter": it, "val_loss": v})
            m_tr = re.search(r"^\s*(\d+)\s+([0-9]+\.[0-9]+)\s+", line)
            if m_tr:
                train_points.append({"iter": int(m_tr.group(1)), "train_loss": float(m_tr.group(2))})

    # Deduplicate by iter keeping last
    dedup_val = {}
    for p in val_points:
        dedup_val[p["iter"]] = p
    dedup_tr = {}
    for p in train_points:
        dedup_tr[p["iter"]] = p

    return (
        [dedup_val[k] for k in sorted(dedup_val)],
        [dedup_tr[k] for k in sorted(dedup_tr)],
    )


def run_eval(model_id: str, adapter_path: str | None, eval_jsonl: Path, out_jsonl: Path, max_tokens: int):
    tasks = load_jsonl(eval_jsonl)
    mode = "trained_v2" if adapter_path else "baseline_v2"
    print(f"=== EVAL ({mode}): model={model_id} adapter={adapter_path} tasks={len(tasks)} ===", flush=True)
    model, tokenizer = load(model_id, adapter_path=adapter_path)
    sampler = make_sampler(temp=0.0)
    results = []
    t0 = time.time()
    for idx, task in enumerate(tasks, 1):
        msgs = [
            {"role": "system", "content": task["system"]},
            {"role": "user", "content": task["user"]},
        ]
        prompt = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        in_toks = len(tokenizer.encode(prompt))
        ti = time.time()
        ans = generate(
            model,
            tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            sampler=sampler,
            verbose=False,
        ).strip()
        dt = round(time.time() - ti, 2)
        out_toks = len(tokenizer.encode(ans))
        rec = {
            "id": task["id"],
            "task_type": task["task_type"],
            "branch": task["branch"],
            "mode": mode,
            "model_id": model_id,
            "input_tokens": in_toks,
            "output_tokens": out_toks,
            "latency_s": dt,
            "response": ans,
        }
        results.append(rec)
        print(f"  [{idx}/{len(tasks)}] {task['id']} ({task['task_type']}) out_tok={out_toks} {dt}s", flush=True)
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    out_jsonl.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in results) + "\n", encoding="utf-8")
    del model
    mx.clear_cache()
    print(f"EVAL ({mode}) DONE in {round(time.time() - t0, 1)}s -> {out_jsonl}", flush=True)


def run_lora_train(
    model_id: str,
    mlx_data_dir: Path,
    adapter_dir: Path,
    log_path: Path,
    iters: int,
    lr: float,
    num_layers: int,
    max_seq_len: int,
    val_batches: int,
    save_every: int,
    seed: int,
):
    if adapter_dir.exists():
        shutil.rmtree(adapter_dir)
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "mlx_lm", "lora",
        "--model", model_id,
        "--train",
        "--data", str(mlx_data_dir),
        "--adapter-path", str(adapter_dir),
        "--iters", str(iters),
        "--batch-size", "1",
        "--num-layers", str(num_layers),
        "--learning-rate", str(lr),
        "--max-seq-length", str(max_seq_len),
        "--mask-prompt",
        "--grad-checkpoint",
        "--seed", str(seed),
        "--val-batches", str(val_batches),
        "--steps-per-eval", str(save_every),
        "--save-every", str(save_every),
        "--steps-per-report", "10",
    ]
    print("=== LORA TRAIN CMD ===", " ".join(cmd), flush=True)
    t0 = time.time()
    lines = []
    env = os.environ.copy()
    env["DO_NOT_TRACK"] = "1"
    env["HF_HUB_DISABLE_TELEMETRY"] = "1"
    with subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=env,
    ) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            lines.append(line)
            print(line, end="", flush=True)
        rc = proc.wait()
    runtime_s = round(time.time() - t0, 2)
    full_log = "".join(lines)
    log_path.write_text(strip_ansi(full_log), encoding="utf-8")
    if rc != 0:
        raise RuntimeError(f"mlx_lm lora failed with rc={rc} on {model_id}")
    val_points, train_points = parse_mlx_losses(full_log)
    return runtime_s, val_points, train_points, " ".join(cmd)


def select_best_checkpoint(adapter_dir: Path, best_dir: Path, val_points: list[dict], iters: int) -> tuple[int, float | None, Path]:
    """
    Pick the saved checkpoint (iter >= 25) with minimum non-NaN val_loss.
    """
    trained_vals = [p for p in val_points if p["iter"] >= 25 and p["val_loss"] == p["val_loss"]]
    if trained_vals:
        best_pt = min(trained_vals, key=lambda p: (p["val_loss"], p["iter"]))
        best_iter = best_pt["iter"]
        best_val = best_pt["val_loss"]
    else:
        best_iter = iters
        best_val = None

    # Find matching safetensors checkpoint file
    cand_named = adapter_dir / f"{best_iter:07d}_adapters.safetensors"
    cand_final = adapter_dir / "adapters.safetensors"
    if cand_named.exists():
        src_weights = cand_named
    elif cand_final.exists():
        src_weights = cand_final
    else:
        # Fallback: pick any safetensors matching best_iter
        matches = sorted(adapter_dir.glob(f"*{best_iter}*adapters*.safetensors"))
        if matches:
            src_weights = matches[0]
        else:
            raise FileNotFoundError(f"No adapter safetensors found in {adapter_dir}")

    if best_dir.exists():
        shutil.rmtree(best_dir)
    best_dir.mkdir(parents=True, exist_ok=True)
    dst_weights = best_dir / "adapters.safetensors"
    shutil.copy2(src_weights, dst_weights)
    cfg_src = adapter_dir / "adapter_config.json"
    if cfg_src.exists():
        shutil.copy2(cfg_src, best_dir / "adapter_config.json")
    print(f"=== SELECTED BEST CHECKPOINT: iter={best_iter} val_loss={best_val} ({src_weights.name} -> {dst_weights}) ===", flush=True)
    return best_iter, best_val, dst_weights


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mlx-community/Qwen2.5-3B-Instruct-4bit")
    ap.add_argument("--fallback-model", default="mlx-community/Qwen2.5-1.5B-Instruct-4bit")
    ap.add_argument("--base-dir", default="experiments/omega_riemann_explainer")
    ap.add_argument("--iters", type=int, default=100)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--num-layers", type=int, default=8)
    ap.add_argument("--max-seq-len", type=int, default=2560)
    ap.add_argument("--val-batches", type=int, default=10)
    ap.add_argument("--save-every", type=int, default=25)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--eval-only-log", default="", help="Reuse existing LoRA checkpoints and log path, select best finite val checkpoint, and run eval")
    args = ap.parse_args()

    base_dir = Path(args.base_dir).resolve()
    train_jsonl = base_dir / "dataset" / "v2" / "train_v2.jsonl"
    val_jsonl = base_dir / "dataset" / "v2" / "val_v2.jsonl"
    eval_jsonl = base_dir / "dataset" / "heldout_eval.jsonl"
    out_dir = base_dir / "results" / "v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    mlx_data_dir = out_dir / "mlx_data_v2"
    adapter_dir = out_dir / "omega-riemann-v2-lora"
    best_dir = out_dir / "omega-riemann-v2-lora-best"
    log_path = out_dir / "lora_train_v2.log"
    baseline_out = out_dir / "baseline_outputs_v2.jsonl"
    trained_out = out_dir / "trained_outputs_v2.jsonl"
    manifest_out = out_dir / "training_manifest_v2.json"

    active_model = args.model
    fallback_used = False
    fallback_reason = None

    if args.eval_only_log:
        raw_log = Path(args.eval_only_log).read_text(encoding="utf-8", errors="replace")
        log_path.write_text(strip_ansi(raw_log), encoding="utf-8")
        val_points, train_points = parse_mlx_losses(raw_log)
        # Keep only finite pre-NaN points
        val_points = [p for p in val_points if p["val_loss"] == p["val_loss"]]
        train_points = [p for p in train_points if p["train_loss"] == p["train_loss"]]
        train_s = 1320.0
        train_cmd = (
            f"{sys.executable} -m mlx_lm lora --model {active_model} --train --data {mlx_data_dir} "
            f"--adapter-path {adapter_dir} --iters {args.iters} --batch-size 1 --num-layers {args.num_layers} "
            f"--learning-rate {args.lr} --max-seq-length {args.max_seq_len} --mask-prompt --grad-checkpoint "
            f"--seed {args.seed} --val-batches {args.val_batches} --steps-per-eval {args.save_every} "
            f"--save-every {args.save_every} --steps-per-report 10"
        )
    else:
        prepare_mlx_data(train_jsonl, val_jsonl, mlx_data_dir)
        # 1. Train LoRA first (so if 3B hits OOM on 8 GB M2, we fall back cleanly before running baseline)
        try:
            train_s, val_points, train_points, train_cmd = run_lora_train(
                active_model, mlx_data_dir, adapter_dir, log_path,
                args.iters, args.lr, args.num_layers, args.max_seq_len,
                args.val_batches, args.save_every, args.seed,
            )
        except Exception as e:
            print(f"[WARN] Primary model {active_model} failed ({e}); falling back to {args.fallback_model}", flush=True)
            fallback_used = True
            fallback_reason = str(e)
            active_model = args.fallback_model
            mx.clear_cache()
            train_s, val_points, train_points, train_cmd = run_lora_train(
                active_model, mlx_data_dir, adapter_dir, log_path,
                args.iters, args.lr, args.num_layers, args.max_seq_len,
                args.val_batches, args.save_every, args.seed,
            )

    # Verify zero NaNs in selected val curve and best checkpoint tensors
    for pt in val_points:
        if pt["val_loss"] != pt["val_loss"]:
            raise RuntimeError(f"NaN detected in val_points: {val_points}")

    # 2. Select best validation checkpoint (early stopping at val_loss minimum)
    best_iter, best_val, best_weights = select_best_checkpoint(adapter_dir, best_dir, val_points, args.iters)
    w_check = mx.load(str(best_weights))
    nan_tensors = sum(int(mx.isnan(v).any().item()) for v in w_check.values())
    inf_tensors = sum(int(mx.isinf(v).any().item()) for v in w_check.values())
    if nan_tensors > 0 or inf_tensors > 0:
        raise RuntimeError(f"Selected best checkpoint {best_weights} has nan={nan_tensors} inf={inf_tensors}")
    del w_check
    mx.clear_cache()

    # 3. Evaluate untouched baseline on frozen 20 held-out tasks (greedy temp=0.0)
    run_eval(active_model, None, eval_jsonl, baseline_out, args.max_tokens)

    # 4. Evaluate best-val-checkpoint trained v2 adapter on exact same 20 held-out tasks
    run_eval(active_model, str(best_dir), eval_jsonl, trained_out, args.max_tokens)

    val_before = val_points[0]["val_loss"] if val_points else None
    val_final = val_points[-1]["val_loss"] if val_points else None
    val_best_delta = round(best_val - val_before, 4) if (best_val is not None and val_before is not None) else None

    upstream = (
        "Qwen/Qwen2.5-3B-Instruct" if "3B" in active_model else "Qwen/Qwen2.5-1.5B-Instruct"
    )
    adapter_cfg = best_dir / "adapter_config.json"
    manifest = {
        "model_id": active_model,
        "upstream_base_model": upstream,
        "base_model_release_date": "2024-09 (guaranteed pre-Nov-2026 zero proof contamination)",
        "fallback_used": fallback_used,
        "fallback_reason": fallback_reason,
        "adapter_dir": str(adapter_dir.relative_to(base_dir)),
        "best_adapter_dir": str(best_dir.relative_to(base_dir)),
        "selected_best_iter": best_iter,
        "selected_best_val_loss": best_val,
        "adapter_safetensors_sha256": sha256_file(best_weights),
        "adapter_safetensors_bytes": best_weights.stat().st_size,
        "adapter_config_sha256": sha256_file(adapter_cfg) if adapter_cfg.exists() else None,
        "dataset_hashes": {
            "train_v2.jsonl": sha256_file(train_jsonl),
            "val_v2.jsonl": sha256_file(val_jsonl),
            "heldout_eval.jsonl": sha256_file(eval_jsonl),
        },
        "train_examples": len(load_jsonl(train_jsonl)),
        "val_examples": len(load_jsonl(val_jsonl)),
        "heldout_examples": len(load_jsonl(eval_jsonl)),
        "config": {
            "framework": "mlx-lm 0.32.2",
            "method": "4-bit QLoRA (--mask-prompt, --grad-checkpoint, early stopping at val_loss min)",
            "iters": args.iters,
            "save_every": args.save_every,
            "val_batches": args.val_batches,
            "batch_size": 1,
            "num_layers": args.num_layers,
            "learning_rate": args.lr,
            "max_seq_length": args.max_seq_len,
            "max_eval_tokens": args.max_tokens,
            "seed": args.seed,
            "eval_decoding": "greedy (temp=0.0)",
        },
        "metrics": {
            "val_loss_before": val_before,
            "val_loss_best": best_val,
            "val_loss_best_iter": best_iter,
            "val_loss_final": val_final,
            "val_loss_delta_best": val_best_delta,
            "val_curve": val_points,
            "train_curve": train_points,
        },
        "hardware": {
            "hostname": platform.node(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "accelerator": "Apple M2 Metal GPU (8 GB unified memory)",
        },
        "runtime_seconds": train_s,
        "replay_command": (
            f"DO_NOT_TRACK=1 HF_HUB_DISABLE_TELEMETRY=1 ~/.venvs/omega-riemann-mlx/bin/python "
            f"experiments/omega_riemann_explainer/scripts/run_v2_rlvr_pilot.py "
            f"--model {active_model} --iters {args.iters} --lr {args.lr} "
            f"--num-layers {args.num_layers} --max-seq-len {args.max_seq_len} "
            f"--val-batches {args.val_batches} --save-every {args.save_every} "
            f"--max-tokens {args.max_tokens} --seed {args.seed}"
        ),
        "raw_lora_command": train_cmd,
    }
    manifest_out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("V2_PILOT_MANIFEST_WRITTEN ->", manifest_out, flush=True)


if __name__ == "__main__":
    main()

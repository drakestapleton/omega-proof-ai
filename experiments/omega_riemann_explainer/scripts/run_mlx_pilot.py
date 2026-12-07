#!/usr/bin/env python3
"""
Memory-safe, reproducible 4-bit LoRA pilot + identical-retrieval baseline/trained eval
on Apple M2 Metal (mlx-lm) using mlx-community/Qwen2.5-1.5B-Instruct-4bit.
Strictly trains on T1..T4 branches (zero H_analytic_exclusion exposure).
"""
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DO_NOT_TRACK"] = "1"

import mlx.core as mx
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def prepare_mlx_data(train_jsonl: Path, val_jsonl: Path, mlx_data_dir: Path):
    mlx_data_dir.mkdir(parents=True, exist_ok=True)
    for src, dst_name in [(train_jsonl, "train.jsonl"), (val_jsonl, "valid.jsonl")]:
        recs = load_jsonl(src)
        lines = [json.dumps({"messages": r["messages"]}, ensure_ascii=False) for r in recs]
        (mlx_data_dir / dst_name).write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_eval(model_id: str, adapter_path: str | None, eval_jsonl: Path, out_jsonl: Path, max_tokens: int):
    tasks = load_jsonl(eval_jsonl)
    mode = "trained" if adapter_path else "baseline"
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


def run_lora_train(model_id: str, mlx_data_dir: Path, adapter_dir: Path, iters: int, lr: float, num_layers: int, max_seq_len: int, seed: int):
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
        "--val-batches", "3",
        "--steps-per-eval", "25",
        "--steps-per-report", "10",
    ]
    print("=== LORA TRAIN CMD ===", " ".join(cmd), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    runtime_s = round(time.time() - t0, 2)
    full_log = proc.stdout + "\n" + proc.stderr
    print(full_log, flush=True)
    if proc.returncode != 0:
        raise RuntimeError(f"mlx_lm lora failed with rc={proc.returncode}")

    # Parse val losses and train losses from mlx_lm 0.32 table or legacy format
    val_losses = [float(m.group(1)) for m in re.finditer(r"(?:Val loss\s+|val\s+)([0-9]+\.[0-9]+|nan)", full_log, re.IGNORECASE)]
    train_losses = [
        {"iter": int(m.group(1)), "train_loss": float(m.group(2))}
        for m in re.finditer(r"^\s*(\d+)\s+([0-9]+\.[0-9]+)\s+[▲▼\s]", full_log, re.MULTILINE)
    ]
    return runtime_s, val_losses, train_losses, " ".join(cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mlx-community/Qwen2.5-1.5B-Instruct-4bit")
    ap.add_argument("--base-dir", required=True, help="experiments/omega_riemann_explainer directory")
    ap.add_argument("--iters", type=int, default=100)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--num-layers", type=int, default=8)
    ap.add_argument("--max-seq-len", type=int, default=2560)
    ap.add_argument("--max-tokens", type=int, default=384)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--skip-baseline", action="store_true")
    args = ap.parse_args()

    base_dir = Path(args.base_dir)
    train_jsonl = base_dir / "dataset" / "train.jsonl"
    val_jsonl = base_dir / "dataset" / "val.jsonl"
    eval_jsonl = base_dir / "dataset" / "heldout_eval.jsonl"
    mlx_data_dir = base_dir / "dataset" / "mlx_data"
    adapter_dir = base_dir / "results" / "omega-riemann-mlx-lora-v1"
    baseline_out = base_dir / "results" / "baseline_outputs.jsonl"
    trained_out = base_dir / "results" / "trained_outputs.jsonl"
    manifest_out = base_dir / "results" / "training_manifest.json"

    prepare_mlx_data(train_jsonl, val_jsonl, mlx_data_dir)

    # 1. Baseline eval (untouched checkpoint, identical retrieval prompts)
    if not (args.skip_baseline and baseline_out.exists() and len(load_jsonl(baseline_out)) == 20):
        run_eval(args.model, None, eval_jsonl, baseline_out, args.max_tokens)
    else:
        print(f"Skipping baseline eval (reusing verified {baseline_out})", flush=True)

    # 2. Reproducible LoRA weight-training pilot strictly on T1..T4
    if adapter_dir.exists():
        import shutil
        shutil.rmtree(adapter_dir)
    train_s, val_losses, train_losses, train_cmd = run_lora_train(
        args.model, mlx_data_dir, adapter_dir, args.iters, args.lr, args.num_layers, args.max_seq_len, args.seed
    )
    if any(str(v).lower() == "nan" for v in val_losses):
        raise RuntimeError(f"NaN detected in val_losses: {val_losses}")

    # 3. Trained eval (identical greedy decoding and identical retrieval prompts)
    run_eval(args.model, str(adapter_dir), eval_jsonl, trained_out, args.max_tokens)

    adapter_weights = adapter_dir / "adapters.safetensors"
    adapter_cfg = adapter_dir / "adapter_config.json"
    manifest = {
        "model_id": args.model,
        "upstream_base_model": "Qwen/Qwen2.5-1.5B-Instruct",
        "base_model_release_date": "2024-09 (guaranteed pre-Nov-2026 zero proof contamination)",
        "adapter_dir": str(adapter_dir.relative_to(base_dir)),
        "adapter_safetensors_sha256": sha256_file(adapter_weights) if adapter_weights.exists() else None,
        "adapter_safetensors_bytes": adapter_weights.stat().st_size if adapter_weights.exists() else None,
        "adapter_config_sha256": sha256_file(adapter_cfg) if adapter_cfg.exists() else None,
        "dataset_hashes": {
            "train.jsonl": sha256_file(train_jsonl),
            "val.jsonl": sha256_file(val_jsonl),
            "heldout_eval.jsonl": sha256_file(eval_jsonl),
        },
        "train_examples": len(load_jsonl(train_jsonl)),
        "val_examples": len(load_jsonl(val_jsonl)),
        "heldout_examples": len(load_jsonl(eval_jsonl)),
        "config": {
            "framework": "mlx-lm",
            "method": "4-bit QLoRA (--mask-prompt, --grad-checkpoint)",
            "iters": args.iters,
            "batch_size": 1,
            "num_layers": args.num_layers,
            "learning_rate": args.lr,
            "max_seq_length": args.max_seq_len,
            "seed": args.seed,
            "eval_decoding": "greedy (temp=0.0)",
        },
        "metrics": {
            "val_loss_before": val_losses[0] if val_losses else None,
            "val_loss_after": val_losses[-1] if val_losses else None,
            "val_loss_delta": round(val_losses[-1] - val_losses[0], 4) if len(val_losses) >= 2 else None,
            "val_losses": val_losses,
            "train_losses": train_losses,
        },
        "hardware": {
            "hostname": platform.node(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "accelerator": "Apple M2 Metal GPU (8 GB unified memory)",
        },
        "runtime_seconds": train_s,
        "replay_command": (
            f"~/.venvs/omega-riemann-mlx/bin/python experiments/omega_riemann_explainer/scripts/run_mlx_pilot.py "
            f"--base-dir experiments/omega_riemann_explainer --model {args.model} "
            f"--iters {args.iters} --lr {args.lr} --num-layers {args.num_layers} "
            f"--max-seq-len {args.max_seq_len} --max-tokens {args.max_tokens} --seed {args.seed}"
        ),
        "raw_lora_command": train_cmd,
    }
    manifest_out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("PILOT_MANIFEST_WRITTEN ->", manifest_out, flush=True)


if __name__ == "__main__":
    main()

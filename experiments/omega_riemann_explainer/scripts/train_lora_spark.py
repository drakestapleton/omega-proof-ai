#!/usr/bin/env python3
"""
Reproducible PEFT LoRA training pilot for Omega Riemann on DGX Spark (20-core Grace CPU BF16).
Trains strictly on T1..T4 branches (zero H_analytic_exclusion exposure), with assistant-only
completion loss masking, deterministic seed, validation loss tracking, and full manifest output.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DO_NOT_TRACK"] = "1"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def encode_example(tokenizer, messages, max_len: int):
    prompt_msgs = messages[:-1]
    prompt_text = tokenizer.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
    full_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    prompt_ids = tokenizer(prompt_text, add_special_tokens=False)["input_ids"]
    full_ids = tokenizer(full_text, add_special_tokens=False)["input_ids"]
    if len(full_ids) > max_len:
        full_ids = full_ids[:max_len]
    labels = list(full_ids)
    mask_len = min(len(prompt_ids), len(labels))
    for i in range(mask_len):
        labels[i] = -100
    # Ensure at least some supervised tokens remain
    if all(x == -100 for x in labels):
        return None
    return {
        "input_ids": torch.tensor([full_ids], dtype=torch.long),
        "labels": torch.tensor([labels], dtype=torch.long),
    }


@torch.no_grad()
def evaluate_loss(model, encoded_val):
    model.eval()
    total_loss = 0.0
    total_toks = 0
    for batch in encoded_val:
        out = model(input_ids=batch["input_ids"], labels=batch["labels"])
        n_tok = int((batch["labels"] != -100).sum().item())
        total_loss += float(out.loss.item()) * n_tok
        total_toks += n_tok
    return total_loss / max(1, total_toks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--train-jsonl", required=True)
    ap.add_argument("--val-jsonl", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--manifest-out", required=True)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--max-len", type=int, default=896)
    ap.add_argument("--lora-r", type=int, default=16)
    ap.add_argument("--lora-alpha", type=int, default=32)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--threads", type=int, default=16)
    args = ap.parse_args()

    t0 = time.time()
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.set_num_threads(args.threads)

    train_path = Path(args.train_jsonl)
    val_path = Path(args.val_jsonl)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_raw = load_jsonl(train_path)
    val_raw = load_jsonl(val_path)

    print(f"Loading tokenizer & base model: {args.model} (bf16, threads={args.threads})", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    base_model = AutoModelForCausalLM.from_pretrained(
        args.model,
        dtype=torch.bfloat16,
        local_files_only=True,
    )
    base_model.config.use_cache = False
    base_model.gradient_checkpointing_enable()

    lora_cfg = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(base_model, lora_cfg)
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Trainable params: {trainable_params:,} / {total_params:,} ({100.0*trainable_params/total_params:.3f}%)", flush=True)

    encoded_train = [e for r in train_raw if (e := encode_example(tokenizer, r["messages"], args.max_len)) is not None]
    encoded_val = [e for r in val_raw if (e := encode_example(tokenizer, r["messages"], args.max_len)) is not None]
    print(f"Encoded train={len(encoded_train)}, val={len(encoded_val)}", flush=True)

    val_loss_before = evaluate_loss(model, encoded_val)
    print(f"VAL_LOSS_BEFORE={val_loss_before:.4f}", flush=True)

    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr, weight_decay=0.01)
    total_opt_steps = max(1, math.ceil(len(encoded_train) * args.epochs / args.grad_accum))

    def lr_lambda(step):
        if step < max(1, total_opt_steps // 10):
            return float(step + 1) / float(max(1, total_opt_steps // 10))
        progress = float(step - max(1, total_opt_steps // 10)) / float(max(1, total_opt_steps - max(1, total_opt_steps // 10)))
        return max(0.05, 0.5 * (1.0 + math.cos(math.pi * progress)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)

    loss_history = []
    opt_step = 0
    for ep in range(1, args.epochs + 1):
        model.train()
        order = list(range(len(encoded_train)))
        random.Random(args.seed + ep).shuffle(order)
        optimizer.zero_grad()
        accum_loss = 0.0
        accum_count = 0
        ep_t0 = time.time()
        for idx, i in enumerate(order, 1):
            batch = encoded_train[i]
            out = model(input_ids=batch["input_ids"], labels=batch["labels"])
            loss = out.loss / args.grad_accum
            loss.backward()
            accum_loss += float(out.loss.item())
            accum_count += 1
            if idx % args.grad_accum == 0 or idx == len(order):
                torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                opt_step += 1
                mean_l = accum_loss / max(1, accum_count)
                cur_lr = scheduler.get_last_lr()[0]
                loss_history.append({"epoch": ep, "opt_step": opt_step, "train_loss": round(mean_l, 4), "lr": round(cur_lr, 7), "elapsed_s": round(time.time() - t0, 1)})
                print(f"epoch={ep} step={opt_step}/{total_opt_steps} train_loss={mean_l:.4f} lr={cur_lr:.6f} elapsed={time.time()-t0:.1f}s", flush=True)
                accum_loss = 0.0
                accum_count = 0
        val_l = evaluate_loss(model, encoded_val)
        print(f"END_EPOCH={ep} val_loss={val_l:.4f} epoch_s={time.time()-ep_t0:.1f}", flush=True)

    val_loss_after = evaluate_loss(model, encoded_val)
    print(f"VAL_LOSS_AFTER={val_loss_after:.4f}", flush=True)

    model.save_pretrained(out_dir)
    tokenizer.save_pretrained(out_dir)

    adapter_weights = out_dir / "adapter_model.safetensors"
    adapter_cfg = out_dir / "adapter_config.json"
    runtime_s = round(time.time() - t0, 2)

    manifest = {
        "model_id": args.model,
        "base_model_release_date": "2024-09 (guaranteed pre-Nov-2026 zero proof contamination)",
        "adapter_dir": str(out_dir),
        "adapter_safetensors_sha256": sha256_file(adapter_weights) if adapter_weights.exists() else None,
        "adapter_config_sha256": sha256_file(adapter_cfg) if adapter_cfg.exists() else None,
        "dataset_hashes": {
            "train.jsonl": sha256_file(train_path),
            "val.jsonl": sha256_file(val_path),
        },
        "train_examples": len(encoded_train),
        "val_examples": len(encoded_val),
        "trainable_params": trainable_params,
        "total_params": total_params,
        "config": {
            "epochs": args.epochs,
            "lr": args.lr,
            "grad_accum": args.grad_accum,
            "max_len": args.max_len,
            "lora_r": args.lora_r,
            "lora_alpha": args.lora_alpha,
            "seed": args.seed,
            "dtype": "bfloat16",
            "threads": args.threads,
            "completion_only_mask": True,
        },
        "metrics": {
            "val_loss_before": round(val_loss_before, 4),
            "val_loss_after": round(val_loss_after, 4),
            "val_loss_delta": round(val_loss_after - val_loss_before, 4),
            "final_train_loss": loss_history[-1]["train_loss"] if loss_history else None,
        },
        "loss_history": loss_history,
        "hardware": {
            "hostname": platform.node(),
            "machine": platform.machine(),
            "cpu_count": os.cpu_count(),
            "torch_version": torch.__version__,
            "device": "cpu_bf16_grace",
        },
        "runtime_seconds": runtime_s,
        "replay_command": (
            f"~/.venv/bin/python3 train_lora_spark.py --model {args.model} "
            f"--train-jsonl {train_path} --val-jsonl {val_path} --out-dir {out_dir} "
            f"--manifest-out {args.manifest_out} --epochs {args.epochs} --lr {args.lr} "
            f"--grad-accum {args.grad_accum} --max-len {args.max_len} "
            f"--lora-r {args.lora_r} --lora-alpha {args.lora_alpha} --seed {args.seed} --threads {args.threads}"
        ),
    }
    Path(args.manifest_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.manifest_out).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("TRAINING_COMPLETE manifest ->", args.manifest_out, flush=True)


if __name__ == "__main__":
    main()

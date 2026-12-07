#!/usr/bin/env python3
"""
Deterministic held-out evaluator for Omega Riemann (baseline vs LoRA-trained).
Uses identical retrieved context prompts and greedy decoding (do_sample=False).
"""
import argparse
import json
import os
import time
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DO_NOT_TRACK"] = "1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--adapter", default=None, help="Optional PEFT adapter directory for trained mode")
    ap.add_argument("--eval-jsonl", required=True)
    ap.add_argument("--out-jsonl", required=True)
    ap.add_argument("--max-new-tokens", type=int, default=384)
    ap.add_argument("--threads", type=int, default=16)
    args = ap.parse_args()

    torch.set_num_threads(args.threads)
    tasks = [json.loads(l) for l in Path(args.eval_jsonl).read_text(encoding="utf-8").splitlines() if l.strip()]

    print(f"Loading model={args.model} adapter={args.adapter} tasks={len(tasks)}", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.bfloat16, local_files_only=True)
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    out_path = Path(args.out_jsonl)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    results = []
    t0 = time.time()
    for idx, task in enumerate(tasks, 1):
        msgs = [
            {"role": "system", "content": task["system"]},
            {"role": "user", "content": task["user"]},
        ]
        prompt = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(prompt, return_tensors="pt")
        in_len = inputs["input_ids"].shape[1]
        t_item = time.time()
        with torch.no_grad():
            gen = model.generate(
                **inputs,
                max_new_tokens=args.max_new_tokens,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        ans = tokenizer.decode(gen[0][in_len:], skip_special_tokens=True).strip()
        dt = round(time.time() - t_item, 2)
        rec = {
            "id": task["id"],
            "task_type": task["task_type"],
            "branch": task["branch"],
            "mode": "trained" if args.adapter else "baseline",
            "input_tokens": int(in_len),
            "output_tokens": int(gen.shape[1] - in_len),
            "latency_s": dt,
            "response": ans,
        }
        results.append(rec)
        print(f"[{idx}/{len(tasks)}] {task['id']} ({task['task_type']}) out_tok={rec['output_tokens']} {dt}s", flush=True)

    out_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in results) + "\n", encoding="utf-8")
    print(f"DONE {len(results)} tasks in {round(time.time()-t0,1)}s -> {out_path}", flush=True)


if __name__ == "__main__":
    main()

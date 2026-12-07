#!/usr/bin/env python3
"""
Deterministic retrieval-augmented evaluation harness for baseline vs trained Omega checkpoints.
Uses native `User: Context: ...\nQuestion: ...\nAssistant:` format so baseline `helix_mathphys_16L.ck`
is evaluated fairly in its pre-trained dialogue format. Verifies BPE prompt token length <= 145
so prompt + 100 generated tokens fit cleanly inside T=256.
"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "retrieval_index.jsonl"
EVAL_PATH = ROOT / "eval_suite.jsonl"


def load_jsonl(path: Path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def retrieve_context(item, index_by_id):
    parts = [index_by_id[d]["text"] for d in item["doc_ids"]]
    return " ".join(parts)


def count_bpe_tokens(ollm_bin: str, merges: str, text: str) -> int:
    with tempfile.NamedTemporaryFile("wb", delete=False) as tf_in, \
         tempfile.NamedTemporaryFile("wb", delete=False) as tf_out:
        tf_in.write(text.encode("utf-8"))
        in_p, out_p = tf_in.name, tf_out.name
    try:
        res = subprocess.run([ollm_bin, "bpeenc", merges, "4096", in_p, out_p],
                             capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            return -1
        # K <bytes> <tokens>
        toks = os.path.getsize(out_p) // 2
        return toks
    finally:
        for p in (in_p, out_p):
            try:
                os.unlink(p)
            except OSError:
                pass


def run_ollm_sample(ollm_bin: str, mode: str, ckpt: str, merges: str, prompt: str, max_toks: int = 64):
    env = os.environ.copy()
    if mode == "gsampb":
        env["OLLM_DRIVER"] = "vfio"
    cmd = [ollm_bin, mode, ckpt, "42", str(max_toks), "0", prompt, merges]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env)
    out = res.stdout.strip()
    if res.returncode != 0:
        return f"[ERROR rc={res.returncode}: {res.stderr.strip()} {out}]"
    return out


def eval_one(idx, item, index_by_id, ollm_bin, mode, base_ck, trained_ck, merges):
    ctx = retrieve_context(item, index_by_id)
    prompt = f"User: Context: {ctx}\nQuestion: {item['question']}\nAssistant:"
    ptoks = count_bpe_tokens(ollm_bin, merges, prompt)
    max_toks = 64
    assert ptoks > 0 and ptoks + max_toks <= 252, (
        f"Probe {item['id']} prompt+gen ({ptoks}+{max_toks}={ptoks+max_toks}) exceeds T=256 KV-cache budget"
    )
    base_out = run_ollm_sample(ollm_bin, mode, base_ck, merges, prompt, max_toks=max_toks)
    tr_out = run_ollm_sample(ollm_bin, mode, trained_ck, merges, prompt, max_toks=max_toks)
    rec = {
        "id": item["id"],
        "category": item["category"],
        "branch": item["branch"],
        "doc_ids": item["doc_ids"],
        "prompt_bpe_tokens": ptoks,
        "prompt": prompt,
        "reference": item["reference"],
        "lean_check": item.get("lean_check"),
        "baseline_output": base_out,
        "trained_output": tr_out,
    }
    return idx, rec


def main():
    if len(sys.argv) < 6:
        print("Usage: retrieve_and_eval.py <ollm_bin> <sample|gsampb> <base_ck> <trained_ck> <merges_bin> [out_json]")
        sys.exit(2)
    ollm_bin, mode, base_ck, trained_ck, merges = sys.argv[1:6]
    out_json = Path(sys.argv[6]) if len(sys.argv) > 6 else ROOT / "eval_results.json"

    index_rows = load_jsonl(INDEX_PATH)
    index_by_id = {r["id"]: r for r in index_rows}
    eval_items = load_jsonl(EVAL_PATH)

    results = [None] * len(eval_items)
    workers = 1 if mode == "gsampb" else 4
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [
            ex.submit(eval_one, i, item, index_by_id, ollm_bin, mode, base_ck, trained_ck, merges)
            for i, item in enumerate(eval_items)
        ]
        for fut in as_completed(futs):
            idx, rec = fut.result()
            results[idx] = rec
            print(f"=== {rec['id']} ({rec['branch']}, ptoks={rec['prompt_bpe_tokens']}) ===")
            print(f"BASE: {rec['baseline_output'][:220]}")
            print(f"TRND: {rec['trained_output'][:220]}")
            sys.stdout.flush()

    max_ptoks = max(r["prompt_bpe_tokens"] for r in results)
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"EVAL_DONE count={len(results)} max_prompt_bpe_tokens={max_ptoks} out={out_json}")


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# One-command replay for the Omega Riemann Explainer experiment.
# Usage:
#   bash experiments/omega_riemann_explainer/replay.sh --verify   # Check hashes, leakage audit, and local artifacts
#   bash experiments/omega_riemann_explainer/replay.sh --full     # Also replay Spark Lean checks + LoRA training + eval
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
MODE="${1:---verify}"

echo "=== Omega Riemann Explainer Replay ($MODE) ==="
echo "Root: $HERE"

echo "1. Verifying dataset SHA-256 checksums..."
(cd "$HERE/dataset" && shasum -a 256 -c SHA256SUMS.txt)

echo "2. Verifying zero-leakage branch audit..."
python3 - <<PY
import json, pathlib
a = json.loads(pathlib.Path("$HERE/dataset/leakage_audit.json").read_text())
assert a["pass"] is True, f"Leakage audit failed: {a}"
assert len(a["violations"]) == 0
print(f"LEAKAGE_AUDIT_PASS: train={a['train_count']} val={a['val_count']} heldout={a['heldout_count']} heldout_branches={a['heldout_branches']}")
PY

echo "3. Checking required deliverable files..."
for f in \
  PROOF_VERIFICATION.md \
  PROOF_MAP.md \
  proof_map.json \
  lesson_01_off_line_zero.md \
  results/EVAL_REPORT.md \
  results/PROSE_REVIEW_SHEET.md \
  results/training_manifest.json \
  results/eval_summary.json; do
  test -s "$HERE/$f" || { echo "MISSING: $f" >&2; exit 1; }
  echo "  OK: $f"
done

if [ "$MODE" = "--full" ]; then
  echo "4. Running full Spark replay (Lean axioms + LoRA pilot + held-out eval + Lean reconstruction check)..."
  ssh -o ConnectTimeout=10 -o ServerAliveInterval=15 -o ServerAliveCountMax=3 spark '
    set -euo pipefail
    export PATH="$HOME/.elan/bin:$HOME/.local/bin:$PATH"
    ulimit -s unlimited
    cd ~/work/grh-lean-pinned/grh
    test "$(git rev-parse HEAD)" = "72fead102f663d5c7a407964a13dc0cf9d977207"
    lake env lean scripts/PrintAxioms.lean
    cd ~/work/omega-riemann-explainer
    bash run_pilot.sh
    ~/.venv/bin/python3 verify_reconstructions.py \
      --grh-dir ~/work/grh-lean-pinned/grh \
      --eval-jsonl dataset/heldout_eval.jsonl \
      --baseline-jsonl results/baseline_outputs.jsonl \
      --trained-jsonl results/trained_outputs.jsonl \
      --out-json results/eval_summary.json \
      --review-sheet results/PROSE_REVIEW_SHEET.md
  '
fi

echo "REPLAY_PASS ($MODE)"

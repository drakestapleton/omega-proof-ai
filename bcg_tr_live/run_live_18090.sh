#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# run_live_18090.sh -- Reproducible live BCG-TR H2H benchmark against Spark omega-router (:18090 -> q36-35b)
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIVE_DIR="$ROOT/bcg_tr_live"
HOST="${BCG_HOST:-127.0.0.1}"
PORT="${BCG_PORT:-18090}"
MODEL="${BCG_MODEL:-qwen3.6-35b-a3b-w4-mtp}"
MAX_ITERS="${BCG_MAX_ITERS:-4}"
MAX_TOKENS="${BCG_MAX_TOKENS:-768}"
OMC_BIN="${OMC:-$HOME/canon/omega-mv/seed/out/omc}"
LEAN_BIN="${LEAN:-$HOME/.elan/bin/lean}"
WORK_DIR="${BCG_WORK_DIR:-/tmp/bcg_tr_live_18090}"

mkdir -p "$WORK_DIR" "$LIVE_DIR/receipts"

echo "=== [1/5] Checking live omega-router health, /v1/models & warm probe ($HOST:$PORT) ==="
curl -sf "http://$HOST:$PORT/health"
echo ""
curl -sf "http://$HOST:$PORT/v1/models" | grep -q "$MODEL"
echo "MODEL_OK=$MODEL"
PROBE=$(curl -sS --max-time 120 -X POST "http://$HOST:$PORT/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"$MODEL\",\"temperature\":0.0,\"top_k\":1,\"stream\":false,\"max_tokens\":16,\"messages\":[{\"role\":\"user\",\"content\":\"Reply with just 42.\"}]}")
echo "WARM_PROBE=$PROBE"
echo "$PROBE" | grep -q '"completion_tokens":[1-9]'

echo "=== [2/5] Building pure-OM-2 bcg-tr & bcg-tr-live-gate binaries ==="
"$OMC_BIN" < "$ROOT/bcg_tr/src/bcg_tr.om" > "$WORK_DIR/bcg-tr"
chmod +x "$WORK_DIR/bcg-tr"
"$OMC_BIN" < "$ROOT/src/bcg_tr_live_gate.om" > "$WORK_DIR/bcg-tr-live-gate"
chmod +x "$WORK_DIR/bcg-tr-live-gate"
ls -la "$WORK_DIR/bcg-tr" "$WORK_DIR/bcg-tr-live-gate"

echo "=== [3/5] Running live 10-task OM-2 H2H (ungated AR vs BCG-TR gated on :$PORT) ==="
"$WORK_DIR/bcg-tr" \
  --mode om2 \
  --host "$HOST" --port "$PORT" --path /v1/chat/completions \
  --model "$MODEL" \
  --omc "$OMC_BIN" --lean "$LEAN_BIN" \
  --max-iters "$MAX_ITERS" --max-tokens "$MAX_TOKENS" \
  --work-dir "$WORK_DIR/om2" \
  --bench "$LIVE_DIR/om2_tasks_10.tsv" \
  --out "$LIVE_DIR/receipts/om2_h2h_18090.tsv"

echo "=== [4/5] Running live 10-task Lean 4.36.0 H2H (ungated AR vs BCG-TR gated on :$PORT) ==="
"$WORK_DIR/bcg-tr" \
  --mode lean \
  --host "$HOST" --port "$PORT" --path /v1/chat/completions \
  --model "$MODEL" \
  --omc "$OMC_BIN" --lean "$LEAN_BIN" \
  --max-iters "$MAX_ITERS" --max-tokens "$MAX_TOKENS" \
  --work-dir "$WORK_DIR/lean" \
  --bench "$LIVE_DIR/lean_tasks_10.tsv" \
  --out "$LIVE_DIR/receipts/lean_h2h_18090.tsv"

echo "=== [5/5] Verifying receipts with pure-OM-2 bcg_tr_live_gate ==="
"$WORK_DIR/bcg-tr-live-gate" < "$LIVE_DIR/receipts/om2_h2h_18090.tsv"
"$WORK_DIR/bcg-tr-live-gate" < "$LIVE_DIR/receipts/lean_h2h_18090.tsv"

echo "LIVE_18090_BENCH_DONE"

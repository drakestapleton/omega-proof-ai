#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_gen3_sft_gb10.sh -- Zero-Leakage Prompt->Solution SFT + EXP-RSI-003 Evaluator
# For the Gen-3 155.5M physical / 256.2M effective OLLMCK03 looped-core spine on DGX Spark GB10.
#
# Safety & Coexistence Guards:
#   1. Checks ~/.local/bin/gb10-vfio-guard --check-only BEFORE starting and before EVERY round;
#      refuses immediately if GB10 VFIO is wedged (e.g. rc=77 pre_tv_nonzero) -- never hammers ch0.
#   2. Never overwrites $GEN3/ck/best.ck or touches overnight_20261210/; all SFT artifacts stay
#      isolated inside $GEN3/sft_v1/.
#   3. Cooperates with ~/handoffs/BOARD.md, omdrv_lease_broker (P2 tier, 120s TTL, --live-sysfs),
#      78 C -> < 76 C soft thermal cooldown, Wave-3 yield window (07:45-08:20 UTC), and OMCB01.
#   4. Uses safe 25-step BF16 bursts (~12.5k launches, ~30s) + 15s cooldown to stay well clear
#      of the ~15k-18k-launch back-to-back nvwait timeout threshold observed on 50-step bursts.
#   5. Pure POSIX/bash + pure-Omega binaries (zero Python in hot path).
#
# Usage:
#   run_gen3_sft_gb10.sh                         # Run SFT on GB10 (mix50 default) + EXP-RSI-003 eval
#   run_gen3_sft_gb10.sh --pure-sft              # Train on pure sft_train.tok instead of 50/50 mix
#   run_gen3_sft_gb10.sh --eval-only <CK> <TAG>  # Run CPU-only (0% GPU) EXP-RSI-003 + bench165 eval
set -euo pipefail

EVAL_ONLY=0
EVAL_CK=""
EVAL_TAG=""
USE_PURE_SFT=0
while [ $# -gt 0 ]; do
  case "$1" in
    --eval-only)
      EVAL_ONLY=1
      EVAL_CK="${2:?--eval-only requires <CK_PATH> <TAG>}"
      EVAL_TAG="${3:?--eval-only requires <CK_PATH> <TAG>}"
      shift 3
      ;;
    --pure-sft)
      USE_PURE_SFT=1
      shift
      ;;
    *)
      echo "ERROR: unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

GEN3="${GEN3:-$HOME/work/omega_principia_1/rung1/gen3_156m}"
SFT="${SFT:-$GEN3/sft_v1}"
OLLM="${OLLM:-$HOME/workspace/omega-helix/build/ollm-gb10}"
VFIO_GUARD="${VFIO_GUARD:-$HOME/.local/bin/gb10-vfio-guard}"
BRK="${BRK:-$HOME/work/rung5_soak/bin/omdrv_lease_broker-a64linux}"
BSTATE="${BSTATE:-$HOME/work/rung5_soak/broker.state}"
CB="${CB:-$GEN3/bin/rsi_circuit_breaker-a64linux}"
BOARD="${BOARD:-$HOME/handoffs/BOARD.md}"
MERGES="${MERGES:-$GEN3/merges4096.bin}"
EXPECTED_MERGES_SHA="4fd61161e6903eb75b0c0ba427b010ab5de4977e1a920be788366f811446c996"

OMC="${OMC:-$HOME/omega-mv/seed/out/omc}"
[ -x "$OMC" ] || OMC="$HOME/canon/omega-mv/seed/out/omc"
LEAN_BIN="${LEAN_BIN:-$HOME/.elan/bin/lean}"
SEM_DIR="${SEM_DIR:-$HOME/work/omega_principia_1/rung1/exp_rsi_002/semantic_holdout}"
SEM_GRADE="${SEM_GRADE:-$GEN3/bin/semantic-holdout-grade-a64linux}"
LEAN_GRADE="${LEAN_GRADE:-$GEN3/bin/lean-holdout-grade-a64linux}"
BENCH="${BENCH:-$HOME/work/ollm-loop-20261121/bin/bench}"
BENCH_TASKS="${BENCH_TASKS:-$HOME/workspace/omega-helix/tools/bench/tasks.om}"
BENCH_EXPECT="${BENCH_EXPECT:-$HOME/workspace/omega-helix/tools/bench/expect.txt}"

SRC_BEST_CK="${SRC_BEST_CK:-$GEN3/ck/best.ck}"
CK_ACT="$SFT/ck/sft_active.ck"
CK_BEST="$SFT/ck/sft_best.ck"
if [ "$USE_PURE_SFT" -eq 1 ]; then
  TRAIN_TOK="${TRAIN_TOK:-$SFT/tok/sft_train.tok}"
else
  TRAIN_TOK="${TRAIN_TOK:-$SFT/tok/sft_train_mix50.tok}"
fi
SFT_VAL_TOK="$SFT/tok/sft_val.tok"
VAL_TOK="$GEN3/tok/gen3_val.tok"
VAL_OM2_TOK="$GEN3/tok/val_om2.tok"
VAL_LEAN_TOK="$GEN3/tok/val_lean.tok"

TOTAL_STEPS="${TOTAL_STEPS:-600}"
STEP_STRIDE="${STEP_STRIDE:-25}"
MAX_ROUNDS="${MAX_ROUNDS:-8}"
LR_MICRO="${LR_MICRO:-40}"
COOLDOWN_SEC="${COOLDOWN_SEC:-15}"
HOLDER_ID="${HOLDER_ID:-304}"
EVAL_WORKERS="${EVAL_WORKERS:-8}"
RUN_BENCH165="${RUN_BENCH165:-1}"

CB_STATE="$SFT/cb_state/sft_v1.omcb"
TSV="$SFT/logs/sft_v1_rounds.tsv"
STATUS="$SFT/logs/sft_status.txt"

mkdir -p "$SFT/ck" "$SFT/logs" "$SFT/cb_state" "$SFT/eval"
export PATH="$HOME/.elan/bin:$PATH"
export OLLM_DRIVER=vfio

ACTUAL_SHA="$(sha256sum "$MERGES" | awk '{print $1}')"
if [ "$ACTUAL_SHA" != "$EXPECTED_MERGES_SHA" ]; then
  echo "FATAL: merges4096.bin SHA mismatch: got=$ACTUAL_SHA expected=$EXPECTED_MERGES_SHA" >&2
  exit 1
fi

parse_e() { echo "$1" | awk '/^E / {print $4; exit}'; }
parse_bpb() { echo "$1" | awk '/^E / {print $5; exit}'; }

get_ckpt_step() {
  local s
  s="$(od -An -j72 -N8 -tu8 "$1" 2>/dev/null | tr -d ' \n' || true)"
  printf '%s\n' "${s:-0}"
}

board_is_busy() {
  local last_tag
  last_tag="$(awk -F'|' '/\| (CLAIM|RELEASE) \|/ {gsub(/^[ \t]+|[ \t]+$/, "", $2); tag=$2} END {print tag}' "$BOARD" 2>/dev/null || true)"
  [ "$last_tag" = "CLAIM" ]
}

in_wave3_yield_window() {
  local hhmm
  hhmm="$(date -u +%H%M)"
  [ "$hhmm" -ge 0745 ] && [ "$hhmm" -le 0820 ]
}

wait_thermal_cooldown() {
  local tmc
  tmc="$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo 46000)"
  if [ "$tmc" -ge 78000 ]; then
    echo "$(date -u +%FT%TZ) YIELD_THERMAL_COOLDOWN temp_mc=$tmc (>=78000) waiting until <76000"
    while [ "$tmc" -ge 76000 ]; do
      echo "YIELD_THERMAL temp_mc=$tmc" > "$STATUS"
      sleep 20
      tmc="$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo 46000)"
    done
    echo "$(date -u +%FT%TZ) THERMAL_COOLDOWN_CLEAR temp_mc=$tmc"
  fi
}

check_vfio_guard() {
  if [ -x "$VFIO_GUARD" ]; then
    set +e
    local gout grc
    gout="$("$VFIO_GUARD" --check-only 2>&1)"
    grc=$?
    set -e
    if [ "$grc" -ne 0 ]; then
      echo "$(date -u +%FT%TZ) ABORT_VFIO_GUARD rc=$grc :: $gout"
      echo "BLOCKED_VFIO_GUARD rc=$grc msg=$gout" > "$STATUS"
      return "$grc"
    fi
  fi
  local pid_pre nv_pre
  pid_pre="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  pid_pre="${pid_pre:-0}"
  nv_pre="$(lsmod | grep -c '^nvidia' || true)"
  if [ "$pid_pre" -eq 0 ] || [ "$nv_pre" -ne 0 ]; then
    echo "$(date -u +%FT%TZ) ABORT_UNSAFE_GPU pid=$pid_pre nv=$nv_pre"
    echo "BLOCKED_UNSAFE_GPU pid=$pid_pre nv=$nv_pre" > "$STATUS"
    return 78
  fi
  return 0
}

# ============================================================================
# CPU-ONLY EXP-RSI-003 (24 SEALED TASKS) + BENCH165 EVALUATOR (0% GPU)
# Spawns EVAL_WORKERS persistent KV-cached `ollm-gb10 serve` instances
# (ctx=512, kvcache=1, /v1/completions, stop=["### END"]) so the 3.5 GiB
# checkpoint loads ONCE per worker and short Lean proofs stop in ~6 tokens.
# ============================================================================
run_cpu_eval() {
  local ck="$1"
  local tag="$2"
  local out="$SFT/eval/$tag"
  mkdir -p "$out/om2" "$out/lean" "$out/bench165" "$out/srv_logs"

  # Verify sealed holdout manifest integrity before touching it
  (cd "$SEM_DIR" && sha256sum -c MANIFEST_SHA256.txt >/dev/null)
  echo "$(date -u +%FT%TZ) EVAL_START tag=$tag ck=$(basename "$ck") workers=$EVAL_WORKERS mode=serve_kvcache_ctx512 manifest=26/26_OK"

  # Spawn persistent KV-cached serve workers on ephemeral ports 18950..(18950+W-1)
  local base_port="${EVAL_BASE_PORT:-18950}"
  local spids=()
  stop_eval_workers() {
    local p
    for p in "${spids[@]:-}"; do
      [ -n "$p" ] && kill "$p" 2>/dev/null || true
    done
  }
  trap stop_eval_workers RETURN

  local wi port
  for wi in $(seq 0 $((EVAL_WORKERS - 1))); do
    port=$((base_port + wi))
    nice -n 19 "$OLLM" serve "$port" "$ck" "$MERGES" 1000 slots=2 ctx=512 kvcache=1 >"$out/srv_logs/w${wi}.log" 2>&1 &
    spids+=("$!")
  done

  # Wait until all workers pass /health
  for wi in $(seq 0 $((EVAL_WORKERS - 1))); do
    port=$((base_port + wi))
    local ok=0
    for _ in $(seq 1 80); do
      if curl -sf "http://127.0.0.1:${port}/health" >/dev/null 2>&1; then
        ok=1; break
      fi
      sleep 0.25
    done
    if [ "$ok" -ne 1 ]; then
      echo "FATAL: eval serve worker $wi on port $port failed to start" >&2
      return 1
    fi
  done
  echo "$(date -u +%FT%TZ) EVAL_WORKERS_READY count=$EVAL_WORKERS ports=${base_port}..$((base_port + EVAL_WORKERS - 1))"

  # Helper function exported to worker subshells for /v1/completions calls
  eval_complete() {
    local port="$1" prompt="$2" max_tok="$3" temp_json="$4" seed="$5"
    local esc payload resp
    esc="$(printf "%s" "$prompt" | awk 'BEGIN{RS="\0"; ORS=""} {gsub(/\\/, "\\\\"); gsub(/"/, "\\\""); gsub(/\r/, "\\r"); gsub(/\t/, "\\t"); gsub(/\n/, "\\n"); printf "%s", $0}')"
    payload="{\"model\":\"gen3\",\"prompt\":\"${esc}\",\"max_tokens\":${max_tok},\"temperature\":${temp_json},\"seed\":${seed},\"stop\":[\"### END\"]}"
    resp="$(curl -sf --max-time 600 -X POST "http://127.0.0.1:${port}/v1/completions" -H 'Content-Type: application/json' -d "$payload" 2>/dev/null || true)"
    if [ -n "$resp" ] && command -v jq >/dev/null 2>&1; then
      printf "%s" "$resp" | jq -r '.choices[0].text // ""' 2>/dev/null || true
    fi
  }
  export -f eval_complete

  # --- 1. 12 Sealed OM-2 Tasks (Cold greedy + 3-attempt diversified BCG-TR, max_tokens=384) ---
  awk 'NR>1 && NF {printf "%d\t%s\n", NR-2, $0}' "$SEM_DIR/om2_semantic_12.tsv" > "$out/om2_jobs.tsv"
  export OMC SEM_DIR SEM_GRADE
  export EVAL_OUT_CUR="$out" EVAL_BASE_PORT_CUR="$base_port" EVAL_W_CUR="$EVAL_WORKERS"
  xargs -P "$EVAL_WORKERS" -I{} bash -c '
    IFS="$(printf "\t")" read -r idx tid vfile iomode nvec ptxt <<< "$1"
    idx="${idx// /}"
    [ -z "$tid" ] && exit 0
    port=$((EVAL_BASE_PORT_CUR + (idx % EVAL_W_CUR)))
    PROMPT="### TASK: ${ptxt}
### SOLUTION:
om2
"
    best_c=0; best_p=0; best_v="0/${nvec}"
    cold_c=0; cold_p=0; cold_v="0/${nvec}"
    for it in 0 1 2 3; do
      seed=42; temp="0.0"
      if [ "$it" -gt 0 ]; then
        seed=$((100 + it * 37))
        temp="0.35"
      fi
      raw="$EVAL_OUT_CUR/om2/${tid}_it${it}.raw"
      cand="$EVAL_OUT_CUR/om2/${tid}_it${it}.om"
      wdir="$EVAL_OUT_CUR/om2/work_${tid}_it${it}"
      eval_complete "$port" "$PROMPT" 384 "$temp" "$seed" > "$raw"
      {
        printf "om2\n"
        awk "/^### END/{exit} {print}" "$raw"
      } > "$cand"
      gout="$(timeout 30s "$SEM_GRADE" "$tid" "$cand" "$SEM_DIR/$vfile" "$OMC" "$wdir" 2>&1 || echo "SEM_GRADE task=$tid timeout=1 compile=0 vectors_pass=0/${nvec} pass=0")"
      rm -rf "$wdir"
      c="$(echo "$gout" | sed -n "s/.*compile=\([0-9]*\).*/\1/p" | head -n1)"; c="${c:-0}"
      p="$(echo "$gout" | sed -n "s/.* pass=\([0-9]*\).*/\1/p" | head -n1)"; p="${p:-0}"
      v="$(echo "$gout" | sed -n "s/.*vectors_pass=\([0-9]*\/[0-9]*\).*/\1/p" | head -n1)"; v="${v:-0/${nvec}}"
      if [ "$it" -eq 0 ]; then
        cold_c="$c"; cold_p="$p"; cold_v="$v"
      fi
      [ "$c" -gt "$best_c" ] && best_c="$c"
      if [ "$p" -gt "$best_p" ]; then
        best_p="$p"; best_v="$v"
        cp "$cand" "$EVAL_OUT_CUR/om2/${tid}_SOLVED.om"
        break
      fi
      vn="${v%%/*}"; bvn="${best_v%%/*}"
      [ "${vn:-0}" -gt "${bvn:-0}" ] && best_v="$v"
    done
    printf "%s\tcold_c=%s\tcold_p=%s\tcold_v=%s\tbcg_c=%s\tbcg_p=%s\tbcg_v=%s\n" \
      "$tid" "$cold_c" "$cold_p" "$cold_v" "$best_c" "$best_p" "$best_v" > "$EVAL_OUT_CUR/om2/${tid}.row"
  ' _ {} < "$out/om2_jobs.tsv"

  cat "$out/om2"/*.row | sort > "$out/exp_rsi_003_om2.tsv"
  local om2_cold_c om2_cold_p om2_bcg_c om2_bcg_p om2_bcg_v
  om2_cold_c="$(grep -c 'cold_c=1' "$out/exp_rsi_003_om2.tsv" || true)"
  om2_cold_p="$(grep -c 'cold_p=1' "$out/exp_rsi_003_om2.tsv" || true)"
  om2_bcg_c="$(grep -c 'bcg_c=1' "$out/exp_rsi_003_om2.tsv" || true)"
  om2_bcg_p="$(grep -c 'bcg_p=1' "$out/exp_rsi_003_om2.tsv" || true)"
  om2_bcg_v="$(sed -n 's/.*bcg_v=\([0-9]*\)\/.*/\1/p' "$out/exp_rsi_003_om2.tsv" | awk '{s+=$1} END {print s+0}')"

  # --- 2. 12 Sealed Lean 4.36.0 Tasks (Cold greedy + 3-attempt diversified BCG-TR, max_tokens=128) ---
  awk 'NR>1 && NF {printf "%d\t%s\n", NR-2, $0}' "$SEM_DIR/lean_semantic_12.tsv" > "$out/lean_jobs.tsv"
  export LEAN_GRADE LEAN_BIN
  xargs -P "$EVAL_WORKERS" -I{} bash -c '
    IFS="$(printf "\t")" read -r idx tid sfile rsig ptxt <<< "$1"
    idx="${idx// /}"
    [ -z "$tid" ] && exit 0
    port=$((EVAL_BASE_PORT_CUR + (idx % EVAL_W_CUR)))
    stub="$SEM_DIR/$sfile"
    hdr="$(grep -v "^-- Sealed Holdout" "$stub" | grep -v "^[[:space:]]*sorry[[:space:]]*$")"
    PROMPT="### LEAN4 PROOF:
${hdr}
### SOLUTION:
"
    cold_p=0; best_p=0
    for it in 0 1 2 3; do
      seed=42; temp="0.0"
      if [ "$it" -gt 0 ]; then
        seed=$((200 + it * 41))
        temp="0.35"
      fi
      raw="$EVAL_OUT_CUR/lean/${tid}_it${it}.raw"
      cand="$EVAL_OUT_CUR/lean/${tid}_it${it}.lean"
      eval_complete "$port" "$PROMPT" 128 "$temp" "$seed" > "$raw"
      {
        printf "%s\n" "$hdr"
        awk "/^### END/{exit} {print}" "$raw"
      } > "$cand"
      gout="$(timeout 30s "$LEAN_GRADE" "$tid" "$cand" "$rsig" "$LEAN_BIN" 2>&1 || echo "LEAN_GRADE task=$tid timeout=1 pass=0")"
      p="$(echo "$gout" | sed -n "s/.* pass=\([0-9]*\).*/\1/p" | head -n1)"; p="${p:-0}"
      [ "$it" -eq 0 ] && cold_p="$p"
      if [ "$p" -gt "$best_p" ]; then
        best_p="$p"
        cp "$cand" "$EVAL_OUT_CUR/lean/${tid}_SOLVED.lean"
        break
      fi
    done
    printf "%s\tcold_p=%s\tbcg_p=%s\n" "$tid" "$cold_p" "$best_p" > "$EVAL_OUT_CUR/lean/${tid}.row"
  ' _ {} < "$out/lean_jobs.tsv"

  cat "$out/lean"/*.row | sort > "$out/exp_rsi_003_lean.tsv"
  local lean_cold_p lean_bcg_p
  lean_cold_p="$(grep -c 'cold_p=1' "$out/exp_rsi_003_lean.tsv" || true)"
  lean_bcg_p="$(grep -c 'bcg_p=1' "$out/exp_rsi_003_lean.tsv" || true)"

  # --- 3. Optional bench165 regression check (also via KV-cached serve workers!) ---
  local b_pass=0 b_comp=0 b_wrong=0
  if [ "$RUN_BENCH165" -eq 1 ] && [ -x "$BENCH" ] && [ -f "$BENCH_TASKS" ]; then
    "$BENCH" prompts "$BENCH_TASKS" "$out/bench165" >/dev/null
    ls -1 "$out/bench165"/prompt-* | sort | awk '{printf "%d\t%s\n", NR-1, $0}' | xargs -P "$EVAL_WORKERS" -I{} bash -c '
      IFS="$(printf "\t")" read -r idx pf <<< "$1"
      idx="${idx// /}"
      id="${pf##*prompt-}"
      port=$((EVAL_BASE_PORT_CUR + (idx % EVAL_W_CUR)))
      PROMPT="$(cat "$pf")
"
      eval_complete "$port" "$PROMPT" 96 "0.0" 42 > "$EVAL_OUT_CUR/bench165/answer-$id"
    ' _ {}
    "$BENCH" score "$BENCH_TASKS" "$BENCH_EXPECT" "$OMC" "$out/bench165" > "$out/bench165_score.txt" 2>&1 || true
    local sline b_pc
    sline="$(grep '^SCORE ' "$out/bench165_score.txt" | tail -n 1 || echo 'SCORE tasks 165 pass 0 passcut 0 seen 0')"
    b_pass="$(echo "$sline" | awk '{print $5}')"
    b_pc="$(echo "$sline" | awk '{print $7}')"
    b_wrong="$(grep -c ' wrong$' "$out/bench165_score.txt" || true)"
    b_comp=$(( ${b_pass:-0} + ${b_pc:-0} + ${b_wrong:-0} ))
  fi

  stop_eval_workers
  trap - RETURN

  local ck_sha
  ck_sha="$(sha256sum "$ck" | awk '{print $1}')"
  cat > "$out/summary.env" <<SUM
TAG="$tag"
UTC="$(date -u +%FT%TZ)"
CK_PATH="$ck"
CK_SHA="$ck_sha"
OM2_COLD_COMPILE=$om2_cold_c
OM2_COLD_PASS=$om2_cold_p
OM2_BCG_COMPILE=$om2_bcg_c
OM2_BCG_PASS=$om2_bcg_p
OM2_BCG_VECTORS=$om2_bcg_v
LEAN_COLD_PASS=$lean_cold_p
LEAN_BCG_PASS=$lean_bcg_p
BENCH165_PASS=$b_pass
BENCH165_COMPILE=$b_comp
BENCH165_WRONG=$b_wrong
SUM
  echo "$(date -u +%FT%TZ) EVAL_DONE tag=$tag om2_cold=${om2_cold_p}/12(comp=${om2_cold_c}) om2_bcg=${om2_bcg_p}/12(comp=${om2_bcg_c},vec=${om2_bcg_v}/63) lean_cold=${lean_cold_p}/12 lean_bcg=${lean_bcg_p}/12 bench165_pass=${b_pass}/165(comp=${b_comp})"
  cat "$out/summary.env"
}

if [ "$EVAL_ONLY" -eq 1 ]; then
  run_cpu_eval "$EVAL_CK" "$EVAL_TAG"
  exit 0
fi

# ============================================================================
# LIVE GB10 VFIO SFT LOOP (GUARDED BY gb10-vfio-guard + BOARD.md + P2 + OMCB01)
# ============================================================================
check_vfio_guard

[ -f "$SRC_BEST_CK" ] || { echo "FATAL: missing source checkpoint $SRC_BEST_CK" >&2; exit 1; }
[ -f "$TRAIN_TOK" ]   || { echo "FATAL: missing SFT train tokens $TRAIN_TOK" >&2; exit 1; }
[ -f "$SFT_VAL_TOK" ] || { echo "FATAL: missing SFT val tokens $SFT_VAL_TOK" >&2; exit 1; }

if [ ! -f "$TSV" ]; then
  printf "utc\tround\tstep\tlr_micro\tsft_val_u6\tsft_bpb_u6\tgen3_val_u6\tval_om2_u6\tval_lean_u6\tcb_rc\tduration_ms\txid_delta\tnvidia_mods\tpid\n" > "$TSV"
fi

# Initialize isolated SFT checkpoint from read-only ck/best.ck if not resuming
if [ ! -f "$CK_BEST" ]; then
  echo "$(date -u +%FT%TZ) INIT_SFT_CKPT src=$SRC_BEST_CK -> $CK_BEST (lr_micro=$LR_MICRO total=$TOTAL_STEPS)"
  cp "$SRC_BEST_CK" "$CK_BEST"
  "$OLLM" tune "$CK_BEST" "$CK_ACT" "$TOTAL_STEPS" "$LR_MICRO" >/dev/null
  # Baseline geval on sft_val.tok (brief ~5s GPU probe under BOARD CLAIM)
  while board_is_busy; do sleep 15; done
  check_vfio_guard
  PID_PRE="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  XID_PRE="$(sudo -n dmesg 2>/dev/null | grep -ic 'NVRM: Xid' || true)"; XID_PRE="${XID_PRE:-0}"
  echo "$(date -u +%FT%TZ) | CLAIM | gen3-sft-v1-init-eval | ~5s baseline geval on sft_val.tok; PID_PRE=$PID_PRE" >> "$BOARD"
  set +e
  INIT_SFT_OUT="$("$OLLM" geval "$CK_BEST" "$SFT_VAL_TOK" 16 "$MERGES" 2>&1)"
  IRC=$?
  set -e
  PID_POST="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  NV_POST="$(lsmod | grep -c '^nvidia' || true)"
  XID_POST="$(sudo -n dmesg 2>/dev/null | grep -ic 'NVRM: Xid' || true)"; XID_POST="${XID_POST:-0}"
  XID_DELTA=$((XID_POST - XID_PRE))
  echo "$(date -u +%FT%TZ) | RELEASE | gen3-sft-v1-init-eval | done (irc=$IRC). PID_PRE=$PID_PRE PID_POST=${PID_POST:-0} NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA" >> "$BOARD"
  if [ "$IRC" -ne 0 ] || [ "$XID_DELTA" -gt 0 ] || [ "$NV_POST" -ne 0 ]; then
    echo "FATAL: baseline sft_val geval failed (irc=$IRC xid=$XID_DELTA nv=$NV_POST): $INIT_SFT_OUT" >&2
    exit 1
  fi
  INIT_E="$(parse_e "$INIT_SFT_OUT")"
  INIT_BPB="$(parse_bpb "$INIT_SFT_OUT")"
  INIT_SHA="$(sha256sum "$CK_BEST" | awk '{print $1}')"
  "$CB" init "$CB_STATE" "$INIT_E" 3 1000 100000 "$INIT_SHA" >/dev/null
  printf "%s\t0\t0\t%d\t%s\t%s\t0\t0\t0\t0\t0\t0\t0\t%d\n" \
    "$(date -u +%FT%TZ)" "$LR_MICRO" "$INIT_E" "${INIT_BPB:-0}" "$PID_POST" >> "$TSV"
  echo "$(date -u +%FT%TZ) SFT_BASELINE sft_val=$INIT_E bpb=${INIT_BPB:-0} sha=$INIT_SHA"
  sleep "$COOLDOWN_SEC"
fi

CUR_STEP="$(get_ckpt_step "$CK_ACT")"
ROUND=0
echo "$(date -u +%FT%TZ) GEN3_SFT_V1_START cur_step=$CUR_STEP stride=$STEP_STRIDE max_rounds=$MAX_ROUNDS lr=$LR_MICRO tok=$(basename "$TRAIN_TOK")"

while [ "$ROUND" -lt "$MAX_ROUNDS" ] && [ "$CUR_STEP" -lt "$TOTAL_STEPS" ]; do
  if in_wave3_yield_window; then
    echo "$(date -u +%FT%TZ) YIELD_WAVE3_WINDOW sleeping 60s"
    sleep 60
    continue
  fi
  if board_is_busy; then
    echo "$(date -u +%FT%TZ) YIELD_BOARD_BUSY sleeping 20s"
    sleep 20
    continue
  fi

  check_vfio_guard
  wait_thermal_cooldown

  NOW_MS="$(( $(date +%s) * 1000 ))"
  set +e
  P2_GRANT="$("$BRK" acquire "$BSTATE" 2 "$HOLDER_ID" "$NOW_MS" 120000 1048576 4096 --live-sysfs 2>&1)"
  GRC=$?
  set -e
  if [ "$GRC" -ne 0 ]; then
    echo "$(date -u +%FT%TZ) YIELD_BROKER rc=$GRC msg=$P2_GRANT sleeping 20s"
    sleep 20
    continue
  fi
  P2_TOK="$(echo "$P2_GRANT" | sed -n 's/.*token=\([0-9]*\).*/\1/p')"

  ROUND=$((ROUND + 1))
  NEXT_STEP=$((CUR_STEP + STEP_STRIDE))
  [ "$NEXT_STEP" -gt "$TOTAL_STEPS" ] && NEXT_STEP="$TOTAL_STEPS"
  PID_PRE="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  XID_PRE="$(sudo -n dmesg 2>/dev/null | grep -ic 'NVRM: Xid' || true)"; XID_PRE="${XID_PRE:-0}"

  echo "$(date -u +%FT%TZ) | CLAIM | gen3-sft-v1-r${ROUND} | P2 safe ${STEP_STRIDE}-step BF16 SFT (${CUR_STEP}->${NEXT_STEP}, lr=$LR_MICRO); PID_PRE=$PID_PRE" >> "$BOARD"

  T0="$(date +%s%3N)"
  set +e
  "$OLLM" gtrainb "$CK_ACT" "$TRAIN_TOK" "$NEXT_STEP" "$STEP_STRIDE"
  TRC=$?
  SFT_V_OUT=""
  G3_V_OUT=""
  OM2_V_OUT=""
  LEAN_V_OUT=""
  VRC=75
  if [ "$TRC" -eq 0 ]; then
    SFT_V_OUT="$("$OLLM" geval "$CK_ACT" "$SFT_VAL_TOK" 16 "$MERGES" 2>&1)"
    VRC=$?
  fi
  if [ "$VRC" -eq 0 ]; then
    G3_V_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_TOK" 16 "$MERGES" 2>&1 || true)"
    OM2_V_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_OM2_TOK" 8 "$MERGES" 2>&1 || true)"
    LEAN_V_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_LEAN_TOK" 8 "$MERGES" 2>&1 || true)"
  fi
  set -e
  T1="$(date +%s%3N)"
  DUR_MS=$((T1 - T0))

  PID_POST="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  PID_POST="${PID_POST:-0}"
  NV_POST="$(lsmod | grep -c '^nvidia' || true)"
  XID_POST="$(sudo -n dmesg 2>/dev/null | grep -ic 'NVRM: Xid' || true)"; XID_POST="${XID_POST:-0}"
  XID_DELTA=$((XID_POST - XID_PRE))

  SCOPE="FAIL"
  if [ "$TRC" -eq 0 ] && [ "$VRC" -eq 0 ] && [ "$XID_DELTA" -eq 0 ] && [ "$NV_POST" -eq 0 ] && [ "$PID_POST" -eq "$PID_PRE" ]; then
    SCOPE="FULL_WORKLOAD_GPU_PASS"
  fi
  echo "$(date -u +%FT%TZ) | RELEASE | gen3-sft-v1-r${ROUND} | SFT round ${ROUND} (${CUR_STEP}->${NEXT_STEP}) done (trc=$TRC vrc=$VRC dur=${DUR_MS}ms). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=$SCOPE" >> "$BOARD"
  [ -n "$P2_TOK" ] && "$BRK" release "$BSTATE" "$HOLDER_ID" "$P2_TOK" >/dev/null 2>&1 || true

  if [ "$SCOPE" != "FULL_WORKLOAD_GPU_PASS" ]; then
    echo "$(date -u +%FT%TZ) HALT_FIRST_GPU_FAIL round=$ROUND trc=$TRC vrc=$VRC xid=$XID_DELTA nv=$NV_POST (never hammering wedged VFIO)"
    cp "$CK_BEST" "$CK_ACT"
    echo "HALT_GPU_FAIL round=$ROUND trc=$TRC vrc=$VRC xid=$XID_DELTA" > "$STATUS"
    exit 1
  fi

  E_SFT="$(parse_e "$SFT_V_OUT")"
  BPB_SFT="$(parse_bpb "$SFT_V_OUT")"
  E_G3="$(parse_e "$G3_V_OUT")"; E_G3="${E_G3:-0}"
  E_OM2="$(parse_e "$OM2_V_OUT")"; E_OM2="${E_OM2:-0}"
  E_LEAN="$(parse_e "$LEAN_V_OUT")"; E_LEAN="${E_LEAN:-0}"
  CAND_SHA="$(sha256sum "$CK_ACT" | awk '{print $1}')"
  IS_NAN=0
  [ -z "$E_SFT" ] && { E_SFT=0; IS_NAN=1; }

  set +e
  CB_OUT="$("$CB" step "$CB_STATE" "$E_SFT" "$IS_NAN" 0 2500 "$CAND_SHA" 2>&1)"
  CB_RC=$?
  set -e

  printf "%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\n" \
    "$(date -u +%FT%TZ)" "$ROUND" "$NEXT_STEP" "$LR_MICRO" "$E_SFT" "${BPB_SFT:-0}" "$E_G3" "$E_OM2" "$E_LEAN" "$CB_RC" "$DUR_MS" "$XID_DELTA" "$NV_POST" "$PID_POST" >> "$TSV"
  echo "$(date -u +%FT%TZ) SFT_R${ROUND} step=$NEXT_STEP sft_val=$E_SFT(bpb=${BPB_SFT:-0}) gen3_val=$E_G3 om2=$E_OM2 lean=$E_LEAN dur=${DUR_MS}ms cb_rc=$CB_RC :: $CB_OUT"

  if [ "$CB_RC" -eq 0 ]; then
    cp "$CK_ACT" "$CK_BEST"
    CUR_STEP="$NEXT_STEP"
  elif [ "$CB_RC" -eq 10 ]; then
    cp "$CK_BEST" "$CK_ACT"
    LR_MICRO=$((LR_MICRO / 2))
    [ "$LR_MICRO" -lt 8 ] && LR_MICRO=8
    "$OLLM" tune "$CK_ACT" "$CK_ACT.tuned" "$TOTAL_STEPS" "$LR_MICRO" >/dev/null
    mv -f "$CK_ACT.tuned" "$CK_ACT"
    CUR_STEP="$(get_ckpt_step "$CK_ACT")"
    echo "$(date -u +%FT%TZ) SFT_ROLLBACK_HALVE_LR new_lr=$LR_MICRO cur_step=$CUR_STEP"
  else
    cp "$CK_BEST" "$CK_ACT"
    echo "$(date -u +%FT%TZ) SFT_CB_FROZEN cb_rc=$CB_RC stopping at sft_best.ck"
    echo "FROZEN round=$ROUND step=$CUR_STEP cb_rc=$CB_RC sft_val=$E_SFT" > "$STATUS"
    break
  fi

  printf "RUNNING round=%d/%d step=%d sft_val=%s gen3_val=%s om2=%s lean=%s lr=%d\n" \
    "$ROUND" "$MAX_ROUNDS" "$CUR_STEP" "$E_SFT" "$E_G3" "$E_OM2" "$E_LEAN" "$LR_MICRO" > "$STATUS"
  sleep "$COOLDOWN_SEC"
done

echo "$(date -u +%FT%TZ) GEN3_SFT_TRAIN_COMPLETE running post-SFT CPU EXP-RSI-003 + bench165 eval on sft_best.ck"
run_cpu_eval "$CK_BEST" "post_sft_v1"
echo "COMPLETE post_sft_v1" > "$STATUS"

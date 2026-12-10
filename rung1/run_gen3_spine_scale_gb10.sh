#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_gen3_spine_scale_gb10.sh -- Continuous Gen-3 Sovereign Spine Scaling Daemon (P2 + OMCB01)
# Trains the 155.5M physical / 256.2M effective OLLMCK03 looped-core spine on DGX Spark 48-SM GB10 VFIO
# in checkpointed 50-step BF16 rounds, coexisting cooperatively with:
#   1. omdrv_lease_broker (P2 tier acquire/release + check-yield + --live-sysfs thermal guard)
#   2. ~/handoffs/BOARD.md (yields cleanly if any other job holds an active CLAIM)
#   3. Wave-3 B200 maintenance yield window (07:45-08:20 UTC = 23:45-00:20 PST)
#   4. rsi_circuit_breaker (OMCB01: NaN rc=71, rollback LR halving, streak/entropy freeze rc=72)
#   5. Zero-drift OLLMSP02 periodic crystallization refresh (every 10 rounds)
set -euo pipefail

GEN3="${GEN3:-$HOME/work/omega_principia_1/rung1/gen3_156m}"
OLLM="${OLLM:-$HOME/workspace/omega-helix/build/ollm-gb10}"
SPCRYST_BIN="${SPCRYST_BIN:-$OLLM}"
BRK="${BRK:-$HOME/work/rung5_soak/bin/omdrv_lease_broker-a64linux}"
BSTATE="${BSTATE:-$HOME/work/rung5_soak/broker.state}"
CB="${CB:-$GEN3/bin/rsi_circuit_breaker-a64linux}"
BOARD="${BOARD:-$HOME/handoffs/BOARD.md}"
MERGES="${MERGES:-$GEN3/merges4096.bin}"

TOTAL_STEPS="${TOTAL_STEPS:-10000}"
STEP_STRIDE="${STEP_STRIDE:-50}"
LR_MICRO="${LR_MICRO:-300}"
HOLDER_ID="${HOLDER_ID:-302}"
MAX_ROUNDS="${MAX_ROUNDS:-0}" # 0 = unlimited until TOTAL_STEPS

CK_ACT="$GEN3/ck/active.ck"
CK_BEST="$GEN3/ck/best.ck"
if [ -z "${TRAIN_TOK:-}" ]; then
  if [ -f "$GEN3/tok/gen3_train_s2.tok" ]; then
    TRAIN_TOK="$GEN3/tok/gen3_train_s2.tok"
  else
    TRAIN_TOK="$GEN3/tok/gen3_train.tok"
  fi
fi
VAL_TOK="$GEN3/tok/gen3_val.tok"
VAL_OM2_TOK="$GEN3/tok/val_om2.tok"
VAL_LEAN_TOK="$GEN3/tok/val_lean.tok"
DOM_TOK="$GEN3/tok/domain_code_lean.tok"
CB_STATE="$GEN3/cb_state/gen3.omcb"
TSV="$GEN3/logs/gen3_156m.tsv"
STATUS="$GEN3/logs/daemon_status.txt"

mkdir -p "$GEN3/logs" "$GEN3/sp2" "$GEN3/cb_state"
export OLLM_DRIVER=vfio

if [ ! -f "$TSV" ]; then
  printf "utc\tround\tstep\tlr_micro\tval_u6\tbpb_u6\tval_om2_u6\tval_lean_u6\tcb_rc\tduration_ms\txid_delta\tnvidia_mods\tpid\n" > "$TSV"
fi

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

get_ckpt_step() {
  local s
  s="$(od -An -j72 -N8 -tu8 "$1" 2>/dev/null | tr -d ' \n' || true)"
  printf '%s\n' "${s:-200}"
}

wait_thermal_cooldown() {
  local tmc
  tmc="$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo 46000)"
  if [ "$tmc" -ge 78000 ]; then
    echo "$(date -u +%FT%TZ) YIELD_THERMAL_COOLDOWN temp_mc=$tmc (>=78000) waiting until <76000"
    while [ "$tmc" -ge 76000 ]; do
      echo "YIELD_THERMAL temp_mc=$tmc cur_step=$CUR_STEP" > "$STATUS"
      sleep 20
      tmc="$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo 46000)"
    done
    echo "$(date -u +%FT%TZ) THERMAL_COOLDOWN_CLEAR temp_mc=$tmc"
  fi
}

parse_e() { echo "$1" | awk '/^E / {print $4; exit}'; }
parse_bpb() { echo "$1" | awk '/^E / {print $5; exit}'; }

CUR_STEP="$(get_ckpt_step "$CK_ACT")"
ROUND=0
echo "GEN3_P2_DAEMON_START utc=$(date -u +%FT%TZ) cur_step=$CUR_STEP total_steps=$TOTAL_STEPS stride=$STEP_STRIDE lr=$LR_MICRO"

while [ "$CUR_STEP" -lt "$TOTAL_STEPS" ]; do
  if [ "$MAX_ROUNDS" -gt 0 ] && [ "$ROUND" -ge "$MAX_ROUNDS" ]; then
    echo "GEN3_P2_DAEMON_MAX_ROUNDS_REACHED rounds=$ROUND cur_step=$CUR_STEP"
    break
  fi

  # 1. Pre-yield cleanly during 07:45-08:20 UTC (23:45-00:20 PST Wave-3 B200 window)
  if in_wave3_yield_window; then
    echo "$(date -u +%FT%TZ) YIELD_WAVE3_WINDOW (07:45-08:20 UTC) sleeping 60s"
    echo "YIELD_WAVE3 cur_step=$CUR_STEP" > "$STATUS"
    sleep 60
    continue
  fi

  # 2. Cooperate with ~/handoffs/BOARD.md
  if board_is_busy; then
    echo "$(date -u +%FT%TZ) YIELD_BOARD_BUSY sleeping 30s"
    echo "YIELD_BOARD cur_step=$CUR_STEP" > "$STATUS"
    sleep 30
    continue
  fi

  PID_PRE="$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')"
  PID_PRE="${PID_PRE:-0}"
  NV_PRE="$(lsmod | grep -c '^nvidia' || true)"
  if [ "$PID_PRE" -eq 0 ] || [ "$NV_PRE" -ne 0 ]; then
    echo "$(date -u +%FT%TZ) HALT_UNSAFE_GPU pid=$PID_PRE nv=$NV_PRE"
    echo "HALT_UNSAFE pid=$PID_PRE nv=$NV_PRE" > "$STATUS"
    sleep 60
    continue
  fi

  # 2b. Soft thermal cooldown (< 76 C if >= 78 C) BEFORE acquiring VFIO lease
  wait_thermal_cooldown

  # 3. Acquire P2 lease via omdrv_lease_broker (--live-sysfs thermal & VRAM guard; 120s TTL covers 55-67s round)
  NOW_MS="$(( $(date +%s) * 1000 ))"
  set +e
  P2_GRANT="$("$BRK" acquire "$BSTATE" 2 "$HOLDER_ID" "$NOW_MS" 120000 1048576 4096 --live-sysfs 2>&1)"
  GRC=$?
  set -e
  if [ "$GRC" -ne 0 ]; then
    echo "$(date -u +%FT%TZ) YIELD_BROKER rc=$GRC msg=$P2_GRANT sleeping 30s"
    echo "YIELD_BROKER rc=$GRC cur_step=$CUR_STEP" > "$STATUS"
    sleep 30
    continue
  fi
  P2_TOK="$(echo "$P2_GRANT" | sed -n 's/.*token=\([0-9]*\).*/\1/p')"

  ROUND=$((ROUND + 1))
  NEXT_STEP=$((CUR_STEP + STEP_STRIDE))
  [ "$NEXT_STEP" -gt "$TOTAL_STEPS" ] && NEXT_STEP="$TOTAL_STEPS"
  XID_PRE="$(sudo -n dmesg 2>/dev/null | grep -ic 'NVRM: Xid' || true)"; XID_PRE="${XID_PRE:-0}"

  echo "$(date -u +%FT%TZ) | CLAIM | gen3-156m-p2-r${ROUND} | P2 yieldable 50-step BF16 round (${CUR_STEP}->${NEXT_STEP}) on 155.5M/256.2M OLLMCK03; PID_PRE=$PID_PRE" >> "$BOARD"

  T0="$(date +%s%3N)"
  set +e
  "$OLLM" gtrainb "$CK_ACT" "$TRAIN_TOK" "$NEXT_STEP" "$STEP_STRIDE"
  TRC=$?
  VAL_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_TOK" 16 "$MERGES" 2>&1)"
  VRC=$?
  VAL_OM2_OUT=""
  VAL_LEAN_OUT=""
  if [ "$VRC" -eq 0 ] && [ -f "$VAL_OM2_TOK" ]; then
    VAL_OM2_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_OM2_TOK" 8 "$MERGES" 2>&1 || true)"
  fi
  if [ "$VRC" -eq 0 ] && [ -f "$VAL_LEAN_TOK" ]; then
    VAL_LEAN_OUT="$("$OLLM" geval "$CK_ACT" "$VAL_LEAN_TOK" 8 "$MERGES" 2>&1 || true)"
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
  echo "$(date -u +%FT%TZ) | RELEASE | gen3-156m-p2-r${ROUND} | Gen-3 P2 round ${ROUND} (${CUR_STEP}->${NEXT_STEP}) done (trc=$TRC vrc=$VRC dur=${DUR_MS}ms). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=$SCOPE" >> "$BOARD"
  if [ -n "$P2_TOK" ]; then
    set +e
    "$BRK" release "$BSTATE" "$HOLDER_ID" "$P2_TOK" >/dev/null 2>&1
    RRC=$?
    set -e
    [ "$RRC" -ne 0 ] && echo "$(date -u +%FT%TZ) WARN_BROKER_RELEASE round=$ROUND tok=$P2_TOK rc=$RRC"
  fi

  if [ "$SCOPE" != "FULL_WORKLOAD_GPU_PASS" ]; then
    echo "$(date -u +%FT%TZ) ROUND_FAIL round=$ROUND trc=$TRC vrc=$VRC xid=$XID_DELTA nv=$NV_POST restoring best.ck"
    cp "$CK_BEST" "$CK_ACT"
    echo "ERROR round=$ROUND trc=$TRC vrc=$VRC xid=$XID_DELTA" > "$STATUS"
    if [ "$XID_DELTA" -gt 0 ] || [ "$NV_POST" -ne 0 ]; then
      echo "HALT_HW_FAULT xid=$XID_DELTA nv=$NV_POST"
      exit 1
    fi
    sleep 30
    continue
  fi

  E_VAL="$(parse_e "$VAL_OUT")"
  BPB_VAL="$(parse_bpb "$VAL_OUT")"
  E_VAL_OM2="$(parse_e "$VAL_OM2_OUT")"
  E_VAL_LEAN="$(parse_e "$VAL_LEAN_OUT")"
  E_VAL_OM2="${E_VAL_OM2:-0}"
  E_VAL_LEAN="${E_VAL_LEAN:-0}"
  CAND_SHA="$(sha256sum "$CK_ACT" | awk '{print $1}')"
  IS_NAN=0
  [ -z "$E_VAL" ] && { E_VAL=0; IS_NAN=1; }

  set +e
  CB_OUT="$("$CB" step "$CB_STATE" "$E_VAL" "$IS_NAN" 0 2500 "$CAND_SHA" 2>&1)"
  CB_RC=$?
  set -e

  printf "%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\n" \
    "$(date -u +%FT%TZ)" "$ROUND" "$NEXT_STEP" "$LR_MICRO" "$E_VAL" "${BPB_VAL:-0}" "$E_VAL_OM2" "$E_VAL_LEAN" "$CB_RC" "$DUR_MS" "$XID_DELTA" "$NV_POST" "$PID_POST" >> "$TSV"
  echo "$(date -u +%FT%TZ) round=$ROUND step=$NEXT_STEP val=$E_VAL val_om2=$E_VAL_OM2 val_lean=$E_VAL_LEAN bpb=${BPB_VAL:-0} dur=${DUR_MS}ms cb_rc=$CB_RC :: $CB_OUT"

  if [ "$CB_RC" -eq 0 ]; then
    cp "$CK_ACT" "$CK_BEST"
    CUR_STEP="$NEXT_STEP"
  elif [ "$CB_RC" -eq 10 ]; then
    cp "$CK_BEST" "$CK_ACT"
    LR_MICRO=$((LR_MICRO / 2))
    [ "$LR_MICRO" -lt 15 ] && LR_MICRO=15
    if "$OLLM" tune "$CK_ACT" "$CK_ACT.tuned" "$TOTAL_STEPS" "$LR_MICRO" >/dev/null 2>&1; then
      mv -f "$CK_ACT.tuned" "$CK_ACT"
      CUR_STEP="$(get_ckpt_step "$CK_ACT")"
    fi
    echo "$(date -u +%FT%TZ) ROLLBACK_HALVE_LR new_lr_micro=$LR_MICRO cur_step=$CUR_STEP"
  else
    cp "$CK_BEST" "$CK_ACT"
    echo "$(date -u +%FT%TZ) RSI_CIRCUIT_BREAKER_TRIP cb_rc=$CB_RC freezing at best.ck"
    echo "FROZEN round=$ROUND step=$CUR_STEP cb_rc=$CB_RC val=$E_VAL" > "$STATUS"
    exit 0
  fi

  printf "RUNNING round=%d step=%d/%d val=%s val_om2=%s val_lean=%s lr=%d xid=0 nv=0\n" \
    "$ROUND" "$CUR_STEP" "$TOTAL_STEPS" "$E_VAL" "$E_VAL_OM2" "$E_VAL_LEAN" "$LR_MICRO" > "$STATUS"

  # Every 10 rounds (500 steps), refresh zero-drift OLLMSP02 crystal on CPU
  if [ $((ROUND % 10)) -eq 0 ]; then
    "$SPCRYST_BIN" spcryst "$CK_BEST" "$DOM_TOK" "$GEN3/sp2/gen3_156m_om2_v1.sp2.tmp" 64 100 512 1 4 >/dev/null 2>&1 && \
      mv -f "$GEN3/sp2/gen3_156m_om2_v1.sp2.tmp" "$GEN3/sp2/gen3_156m_om2_v1.sp2" || true
  fi

  # Brief cooperative yield between rounds so P0/P1 jobs can grab BOARD.md cleanly
  sleep 2
done

echo "GEN3_P2_DAEMON_COMPLETE utc=$(date -u +%FT%TZ) final_step=$CUR_STEP"
echo "COMPLETE step=$CUR_STEP" > "$STATUS"

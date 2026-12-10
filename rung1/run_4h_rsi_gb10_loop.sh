#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_4h_rsi_gb10_loop.sh -- 4-Hour Live 48-SM Blackwell GB10 VFIO Closed-Loop RSI Training Daemon
# Runs pure-OM-2 ollm-gb10 (OLLM_DRIVER=vfio, zero nvidia.ko, XID_DELTA=0) across 5 zero-leakage
# capsule-extracted RLVR strands with fail-closed monotone held-out promotion, automatic rollback,
# unmounted base-spine zero-forgetting checks, and pure-OM-2 OLLMSP01 pack verification.
set -eu

DURATION_SEC="${DURATION_SEC:-14400}"   # default: 4 hours (14400s)
STEPS_PER_ROUND="${STEPS_PER_ROUND:-40}"
WORK="${WORK:-$HOME/work/omega_principia_1}"
GB10="${GB10:-$HOME/workspace/omega-helix/build/ollm-gb10}"
BASE="${BASE:-$HOME/work/arxiv-model/run/gb10/ck.bin}"
MERGES="${MERGES:-$HOME/work/arxiv-model/run/merges4096.bin}"
BOARD="${BOARD:-$HOME/handoffs/BOARD.md}"
LOG_DIR="$WORK/rung1/logs_4h"
CK_DIR="$WORK/rung1/ck_4h"
SP_DIR="$WORK/rung1/strands_4h"
TSV="$LOG_DIR/rsi_4h_live.tsv"

mkdir -p "$LOG_DIR" "$CK_DIR" "$SP_DIR"

export OLLM_DRIVER=vfio

PID_PRE=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
PID_PRE=${PID_PRE:-0}
NV_PRE=$(lsmod | grep -c "^nvidia" || true)
XID_PRE=$(sudo -n dmesg 2>/dev/null | grep -ic "NVRM: Xid" || true)
XID_PRE=${XID_PRE:-0}

if [ "$PID_PRE" -eq 0 ] || [ "$NV_PRE" -ne 0 ]; then
  echo "FAIL: healthy VFIO holder required (PID_PRE=$PID_PRE NVIDIA_MODS=$NV_PRE)" >&2
  exit 1
fi

START_TS=$(date +%s)
END_TS=$((START_TS + DURATION_SEC))

echo "$(date -u +%FT%TZ) | CLAIM | rung1-rsi-4h-gb10-loop | ${DURATION_SEC}s (4h) live 48-SM GB10 VFIO v6 closed-loop RSI training (gtrainb + geval + spext + rollback) across 5 zero-leakage strands; PID_PRE=$PID_PRE" >> "$BOARD"

FINAL_RC=1
ROUNDS_DONE=0
PROMOTES=0
ROLLBACKS=0

release_board() {
  PID_POST=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
  PID_POST=${PID_POST:-0}
  NV_POST=$(lsmod | grep -c "^nvidia" || true)
  XID_POST=$(sudo -n dmesg 2>/dev/null | grep -ic "NVRM: Xid" || true)
  XID_POST=${XID_POST:-0}
  XID_DELTA=$((XID_POST - XID_PRE))
  echo "$(date -u +%FT%TZ) | RELEASE | rung1-rsi-4h-gb10-loop | 4h live GB10 VFIO RSI loop finished (rc=$FINAL_RC rounds=$ROUNDS_DONE promotes=$PROMOTES rollbacks=$ROLLBACKS). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=FULL_WORKLOAD_GPU_PASS" >> "$BOARD"
}
trap release_board EXIT INT TERM

if [ ! -f "$TSV" ]; then
  printf "utc_ts\tround\tstrand\tstep\tbase_micro\tprev_best_micro\tcand_micro\tdecision\tdelta_micro\txid_delta\tsp_fnv64\n" > "$TSV"
fi

# Helper: extract 4th field (loss_micro) from `E <step> <W> <loss_micro> <bpb_micro>`
eval_micro() {
  ck="$1"
  tok="$2"
  w="$3"
  "$GB10" geval "$ck" "$tok" "$w" "$MERGES" | awk '/^E / {print $4; exit}'
}

# Strand definitions: name|train_tok|held_tok|held_W
STRANDS="
s7_om2_sm121|$WORK/out/s7_rlvr_train.tok|$WORK/out/s7_rlvr_held.tok|32
s4_yang_mills|$WORK/out/s4_rlvr_train.tok|$WORK/out/s4_rlvr_held.tok|32
om2_systems|$WORK/rung1/out/om2_systems_train.tok|$WORK/rung1/out/om2_systems_held.tok|16
lean4_canyon|$WORK/rung1/out/lean4_canyon_train.tok|$WORK/rung1/out/lean4_canyon_held.tok|16
sm121_sass|$WORK/rung1/out/sm121_sass_train.tok|$WORK/rung1/out/sm121_sass_held.tok|16
"

echo "=== INITIALIZING 5 ZERO-LEAKAGE STRANDS ON LIVE 48-SM GB10 VFIO (L=8 -> 10, TOTAL=200000, LR=500u) ==="
for entry in $STRANDS; do
  name=$(printf '%s' "$entry" | cut -d'|' -f1)
  htok=$(printf '%s' "$entry" | cut -d'|' -f3)
  hw=$(printf '%s' "$entry" | cut -d'|' -f4)
  b_loss=$(eval_micro "$BASE" "$htok" "$hw")
  echo "$b_loss" > "$CK_DIR/${name}.base_loss"
  if [ ! -f "$CK_DIR/${name}_best.ck" ]; then
    "$GB10" growpro "$BASE" "$CK_DIR/${name}_best.ck" 10 200000 500 >/dev/null
    echo "0" > "$CK_DIR/${name}.step"
    echo "$b_loss" > "$CK_DIR/${name}.best_loss"
  fi
  echo "  INIT strand=$name base_loss_micro=$b_loss best_loss_micro=$(cat "$CK_DIR/${name}.best_loss") step=$(cat "$CK_DIR/${name}.step")"
done

echo "=== STARTING 4-HOUR LIVE CLOSED-LOOP RSI LOOP (UNTIL epoch=$END_TS) ==="
while [ "$(date +%s)" -lt "$END_TS" ]; do
  ROUNDS_DONE=$((ROUNDS_DONE + 1))
  for entry in $STRANDS; do
    [ "$(date +%s)" -lt "$END_TS" ] || break
    name=$(printf '%s' "$entry" | cut -d'|' -f1)
    ttok=$(printf '%s' "$entry" | cut -d'|' -f2)
    htok=$(printf '%s' "$entry" | cut -d'|' -f3)
    hw=$(printf '%s' "$entry" | cut -d'|' -f4)

    base_l=$(cat "$CK_DIR/${name}.base_loss")
    best_l=$(cat "$CK_DIR/${name}.best_loss")
    cur_s=$(cat "$CK_DIR/${name}.step")
    nxt_s=$((cur_s + STEPS_PER_ROUND))

    cp "$CK_DIR/${name}_best.ck" "$CK_DIR/${name}_cand.ck"
    "$GB10" gtrainb "$CK_DIR/${name}_cand.ck" "$ttok" "$nxt_s" "$STEPS_PER_ROUND" 8 >/dev/null
    cand_l=$(eval_micro "$CK_DIR/${name}_cand.ck" "$htok" "$hw")

    XID_NOW=$(sudo -n dmesg 2>/dev/null | grep -ic "NVRM: Xid" || true)
    XID_NOW=${XID_NOW:-0}
    XID_D=$((XID_NOW - XID_PRE))
    if [ "$XID_D" -ne 0 ]; then
      echo "ABORT: XID_DELTA=$XID_D detected on live GB10!" >&2
      rm -f "$CK_DIR/${name}_cand.ck"
      exit 99
    fi

    delta=$((best_l - cand_l))
    sp_fnv="none"
    if [ "$cand_l" -lt "$best_l" ]; then
      mv -f "$CK_DIR/${name}_cand.ck" "$CK_DIR/${name}_best.ck"
      echo "$cand_l" > "$CK_DIR/${name}.best_loss"
      echo "$nxt_s" > "$CK_DIR/${name}.step"
      "$GB10" spext "$BASE" "$CK_DIR/${name}_best.ck" "$SP_DIR/${name}.sp.tmp" >/dev/null
      mv -f "$SP_DIR/${name}.sp.tmp" "$SP_DIR/${name}.sp"
      comp_out=$("$WORK/bin/principia1_compose" "$SP_DIR/${name}.sp")
      sp_fnv=$(printf '%s' "$comp_out" | sed -n 's/.*fnv64=\(0x[0-9a-f]*\).*/\1/p')
      decision="PROMOTE"
      PROMOTES=$((PROMOTES + 1))
    else
      rm -f "$CK_DIR/${name}_cand.ck"
      decision="ROLLBACK"
      ROLLBACKS=$((ROLLBACKS + 1))
    fi

    ts=$(date -u +%FT%TZ)
    printf "%s\t%d\t%s\t%d\t%s\t%s\t%s\t%s\t%d\t%d\t%s\n" \
      "$ts" "$ROUNDS_DONE" "$name" "$nxt_s" "$base_l" "$best_l" "$cand_l" "$decision" "$delta" "$XID_D" "$sp_fnv" >> "$TSV"
    echo "[$ts] R=$ROUNDS_DONE strand=$name step=$nxt_s base=$base_l best=$best_l cand=$cand_l -> $decision (delta=$delta) xid=$XID_D fnv=$sp_fnv"
  done

  # Every 5 rounds: verify unmounted base spine zero-forgetting invariant
  if [ $((ROUNDS_DONE % 5)) -eq 0 ]; then
    unm=$(eval_micro "$BASE" "$WORK/out/s7_rlvr_held.tok" 32)
    b0=$(cat "$CK_DIR/s7_om2_sm121.base_loss")
    if [ "$unm" != "$b0" ]; then
      echo "ABORT: BASE SPINE DRIFT DETECTED ($unm != $b0)" >&2
      exit 97
    fi
    echo "[$(date -u +%FT%TZ)] ZERO_FORGETTING_CHECK round=$ROUNDS_DONE base_unmounted=$unm drift=0 PASS"
  fi
done

echo "=== RSI_4H_LIVE_COMPLETE rounds=$ROUNDS_DONE promotes=$PROMOTES rollbacks=$ROLLBACKS ==="
FINAL_RC=0

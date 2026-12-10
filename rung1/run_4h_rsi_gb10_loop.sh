#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_4h_rsi_gb10_loop.sh -- 4-Hour Live 48-SM GB10 VFIO Adaptive Closed-Loop RSI Trainer (v2)
# Bug fixes over v1:
#   1. ZERO infinite deterministic rollbacks: on ROLLBACK, halves LR via `ollm-gb10 tune`
#      (500 -> 250 -> 125 -> 62 -> 31 -> 15), halves step stride (40 -> 20 -> 10), and rotates
#      epoch-shuffled NUL-delimited training shards. Retires converged strands cleanly (LR < 15).
#   2. Strict 3-way split (train 80% / val_select 10% / sealed_test 10%): promotion uses ONLY
#      val_select; sealed_test is NEVER peeked during training and evaluated ONCE at start & end.
#   3. Honest release_board(): emits scope=FULL_WORKLOAD_GPU_PASS ONLY when FINAL_RC=0,
#      XID_DELTA=0, and NVIDIA_MODS=0; emits scope=ABORTED_EARLY or scope=FAIL otherwise.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$HERE/.." && pwd)
OS=$(uname -s)
if [ "$OS" = "Darwin" ]; then
  RSI_CB="${RSI_CB:-$REPO_ROOT/build/rsi_circuit_breaker-a64macos}"
else
  RSI_CB="${RSI_CB:-$REPO_ROOT/build/rsi_circuit_breaker-a64linux}"
fi
CB_MIN_ENTROPY_MILLI="${CB_MIN_ENTROPY_MILLI:-1500}"
CB_MAX_CONSEC_RB="${CB_MAX_CONSEC_RB:-4}"

DURATION_SEC="${DURATION_SEC:-14400}"
WORK="${WORK:-$HOME/work/omega_principia_1}"
GB10="${GB10:-$HOME/workspace/omega-helix/build/ollm-gb10}"
BASE="${BASE:-$HOME/work/arxiv-model/run/gb10/ck.bin}"
MERGES="${MERGES:-$HOME/work/arxiv-model/run/merges4096.bin}"
BOARD="${BOARD:-$HOME/handoffs/BOARD.md}"
RUN_DIR="$WORK/rung1/run4h_v2"
LOG_DIR="$RUN_DIR/logs"
CK_DIR="$RUN_DIR/ck"
SP_DIR="$RUN_DIR/strands"
CB_DIR="$RUN_DIR/cb_state"
TSV="$LOG_DIR/rsi_4h_v2.tsv"
FINAL_REPORT="$LOG_DIR/final_sealed_test.txt"

mkdir -p "$LOG_DIR" "$CK_DIR" "$SP_DIR" "$CB_DIR"
export OLLM_DRIVER=vfio

sha256_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  else
    shasum -a 256 "$1" | awk '{print $1}'
  fi
}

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

echo "$(date -u +%FT%TZ) | CLAIM | rung1-rsi-4h-v2-gb10 | ${DURATION_SEC}s live 48-SM GB10 VFIO v6 adaptive-LR 3-way (train/val/sealed_test) RSI loop across 4 multi-MB strands; PID_PRE=$PID_PRE" >> "$BOARD"

FINAL_RC=1
ABORT_REASON="unexpected_exit"
ROUNDS_DONE=0
PROMOTES=0
ROLLBACKS=0
LR_HALVINGS=0
CB_TRIPS=0

on_sig() {
  ABORT_REASON="signal_terminated"
  exit 143
}

release_board() {
  PID_POST=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
  PID_POST=${PID_POST:-0}
  NV_POST=$(lsmod | grep -c "^nvidia" || true)
  XID_POST=$(sudo -n dmesg 2>/dev/null | grep -ic "NVRM: Xid" || true)
  XID_POST=${XID_POST:-0}
  XID_DELTA=$((XID_POST - XID_PRE))
  if [ "$FINAL_RC" -eq 0 ] && [ "$XID_DELTA" -eq 0 ] && [ "$NV_POST" -eq 0 ]; then
    SCOPE="FULL_WORKLOAD_GPU_PASS"
  elif [ "$ABORT_REASON" = "signal_terminated" ]; then
    SCOPE="ABORTED_EARLY"
  else
    SCOPE="FAIL"
  fi
  echo "$(date -u +%FT%TZ) | RELEASE | rung1-rsi-4h-v2-gb10 | 4h v2 GB10 VFIO RSI finished (rc=$FINAL_RC rounds=$ROUNDS_DONE promotes=$PROMOTES rollbacks=$ROLLBACKS lr_halvings=$LR_HALVINGS). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=$SCOPE" >> "$BOARD"
}
trap on_sig INT TERM
trap release_board EXIT

printf "utc_ts\tround\tstrand\tstep\tlr_micro\tstride\tshuf_id\tbase_val\tprev_val\tcand_val\tdecision\tdelta_val\txid_delta\tsp_fnv64\n" > "$TSV"

eval_micro() {
  "$GB10" geval "$1" "$2" "$3" "$MERGES" | awk '/^E / {print $4; exit}'
}

# Build 4 strands from the 3-way zero-leakage multi-MB v3 harvest (out_v3/)
STRANDS="om2_systems lean4_canyon sm121_sass yang_mills"

echo "=== 1. BPE ENCODING 3-WAY ZERO-LEAKAGE MULTI-MB SHARDS + 4 EPOCH SHUFFLES PER STRAND ==="
for s in $STRANDS; do
  TR="$WORK/rung1/out_v3/${s}_train.txt"
  VA="$WORK/rung1/out_v3/${s}_val.txt"
  TE="$WORK/rung1/out_v3/${s}_test.txt"
  "$GB10" bpeenc "$MERGES" 4096 "$VA" "$CK_DIR/${s}_val.tok"  >/dev/null
  "$GB10" bpeenc "$MERGES" 4096 "$TE" "$CK_DIR/${s}_test.tok" >/dev/null
  # Create 4 deterministic NUL-delimited document permutations so rollbacks/epochs explore fresh batch orders
  for ep in 0 1 2 3; do
    if [ "$ep" -eq 0 ]; then
      cp "$TR" "$CK_DIR/${s}_tr_ep0.txt"
    else
      awk -v RS='\0' -v ORS='\0' -v seed="$((ep * 1337 + 17))" '
        { docs[NR] = $0; n = NR }
        END {
          srand(seed);
          for (i = n; i >= 2; i--) { j = int(rand() * i) + 1; tmp = docs[i]; docs[i] = docs[j]; docs[j] = tmp }
          for (i = 1; i <= n; i++) printf "%s\0", docs[i]
        }' "$TR" > "$CK_DIR/${s}_tr_ep${ep}.txt"
    fi
    "$GB10" bpeenc "$MERGES" 4096 "$CK_DIR/${s}_tr_ep${ep}.txt" "$CK_DIR/${s}_tr_ep${ep}.tok" >/dev/null
    rm -f "$CK_DIR/${s}_tr_ep${ep}.txt"
  done
  VA_W=$(( ($(wc -c < "$CK_DIR/${s}_val.tok") / 2 - 1) / 256 ))
  TE_W=$(( ($(wc -c < "$CK_DIR/${s}_test.tok") / 2 - 1) / 256 ))
  [ "$VA_W" -gt 64 ] && VA_W=64
  [ "$TE_W" -gt 64 ] && TE_W=64
  echo "$VA_W" > "$CK_DIR/${s}.val_w"
  echo "$TE_W" > "$CK_DIR/${s}.test_w"

  bv=$(eval_micro "$BASE" "$CK_DIR/${s}_val.tok"  "$VA_W")
  bt=$(eval_micro "$BASE" "$CK_DIR/${s}_test.tok" "$TE_W")
  echo "$bv" > "$CK_DIR/${s}.base_val"
  echo "$bt" > "$CK_DIR/${s}.base_test"
  echo "$bv" > "$CK_DIR/${s}.best_val"
  echo "0"   > "$CK_DIR/${s}.step"
  echo "500" > "$CK_DIR/${s}.lr"
  echo "40"  > "$CK_DIR/${s}.stride"
  echo "0"   > "$CK_DIR/${s}.shuf"
  echo "0"   > "$CK_DIR/${s}.done"
  "$GB10" growpro "$BASE" "$CK_DIR/${s}_best.ck" 10 200000 500 >/dev/null
  init_sha=$(sha256_file "$CK_DIR/${s}_best.ck")
  if [ -x "$RSI_CB" ]; then
    "$RSI_CB" init "$CB_DIR/${s}.omcb" "$bv" "$CB_MIN_ENTROPY_MILLI" "$CB_MAX_CONSEC_RB" "$init_sha" >/dev/null
  fi
  echo "  INIT strand=$s val_W=$VA_W test_W=$TE_W base_val=$bv base_sealed_test=$bt init_sha=${init_sha}"
done

echo "=== 2. STARTING ADAPTIVE 4-HOUR LIVE GB10 VFIO LOOP (UNTIL epoch=$END_TS) ==="
while [ "$(date +%s)" -lt "$END_TS" ]; do
  ACTIVE=0
  ROUNDS_DONE=$((ROUNDS_DONE + 1))
  for s in $STRANDS; do
    [ "$(date +%s)" -lt "$END_TS" ] || break
    if [ "$(cat "$CK_DIR/${s}.done")" = "1" ]; then
      continue
    fi
    ACTIVE=$((ACTIVE + 1))
    base_v=$(cat "$CK_DIR/${s}.base_val")
    best_v=$(cat "$CK_DIR/${s}.best_val")
    cur_s=$(cat "$CK_DIR/${s}.step")
    cur_lr=$(cat "$CK_DIR/${s}.lr")
    stride=$(cat "$CK_DIR/${s}.stride")
    shuf=$(cat "$CK_DIR/${s}.shuf")
    va_w=$(cat "$CK_DIR/${s}.val_w")
    nxt_s=$((cur_s + stride))

    cp "$CK_DIR/${s}_best.ck" "$CK_DIR/${s}_cand.ck"
    "$GB10" gtrainb "$CK_DIR/${s}_cand.ck" "$CK_DIR/${s}_tr_ep${shuf}.tok" "$nxt_s" "$stride" 8 >/dev/null
    cand_v=$(eval_micro "$CK_DIR/${s}_cand.ck" "$CK_DIR/${s}_val.tok" "$va_w")

    XID_NOW=$(sudo -n dmesg 2>/dev/null | grep -ic "NVRM: Xid" || true)
    XID_NOW=${XID_NOW:-0}
    XID_D=$((XID_NOW - XID_PRE))
    if [ "$XID_D" -ne 0 ]; then
      echo "ABORT: XID_DELTA=$XID_D!" >&2
      rm -f "$CK_DIR/${s}_cand.ck"
      ABORT_REASON="xid_fault"
      exit 99
    fi

    cand_is_nan=0
    cand_v_num=0
    case "$cand_v" in
      ''|*[!0-9]*) cand_is_nan=1; cand_v_num=0 ;;
      *)
        cand_v_num="$cand_v"
        if [ "$cand_v_num" -eq 0 ] || [ "$cand_v_num" -ge 999999999 ]; then
          cand_is_nan=1
        fi
        ;;
    esac
    cand_sha=$(sha256_file "$CK_DIR/${s}_cand.ck")
    ent_milli=$((cand_v_num / 1000))
    cb_rc=0
    cb_out=""
    if [ -x "$RSI_CB" ]; then
      set +e
      cb_out=$("$RSI_CB" step "$CB_DIR/${s}.omcb" "$cand_v_num" "$cand_is_nan" 0 "$ent_milli" "$cand_sha")
      cb_rc=$?
      set -e
    else
      if [ "$cand_is_nan" -ne 0 ]; then
        cb_rc=71
      elif [ "$cand_v_num" -lt "$best_v" ]; then
        cb_rc=0
      else
        cb_rc=10
      fi
    fi

    delta=$((best_v - cand_v_num))
    sp_fnv="none"
    if [ "$cb_rc" -eq 0 ]; then
      mv -f "$CK_DIR/${s}_cand.ck" "$CK_DIR/${s}_best.ck"
      echo "$cand_v_num" > "$CK_DIR/${s}.best_val"
      echo "$nxt_s"  > "$CK_DIR/${s}.step"
      "$GB10" spext "$BASE" "$CK_DIR/${s}_best.ck" "$SP_DIR/${s}.sp.tmp" >/dev/null
      mv -f "$SP_DIR/${s}.sp.tmp" "$SP_DIR/${s}.sp"
      comp_out=$("$WORK/bin/principia1_compose" "$SP_DIR/${s}.sp")
      sp_fnv=$(printf '%s' "$comp_out" | sed -n 's/.*fnv64=\(0x[0-9a-f]*\).*/\1/p')
      decision="PROMOTE"
      PROMOTES=$((PROMOTES + 1))
      # Rotate training shuffle for next epoch
      echo "$(( (shuf + 1) % 4 ))" > "$CK_DIR/${s}.shuf"
    elif [ "$cb_rc" -eq 71 ] || [ "$cb_rc" -eq 72 ]; then
      rm -f "$CK_DIR/${s}_cand.ck"
      CB_TRIPS=$((CB_TRIPS + 1))
      decision="CIRCUIT_BREAKER_FREEZE_RC${cb_rc}"
      echo "1" > "$CK_DIR/${s}.done"
      [ -n "$cb_out" ] && echo "$cb_out"
    else
      rm -f "$CK_DIR/${s}_cand.ck"
      ROLLBACKS=$((ROLLBACKS + 1))
      # Adaptive response on rollback: rotate shuffle, halve LR via `ollm-gb10 tune`, shrink stride!
      new_shuf=$(( (shuf + 1) % 4 ))
      echo "$new_shuf" > "$CK_DIR/${s}.shuf"
      new_lr=$((cur_lr / 2))
      new_stride=$((stride / 2))
      [ "$new_stride" -lt 10 ] && new_stride=10
      if [ "$new_lr" -lt 15 ]; then
        decision="CONVERGED_RETIRE"
        echo "1" > "$CK_DIR/${s}.done"
      else
        decision="ROLLBACK_HALVE_LR"
        LR_HALVINGS=$((LR_HALVINGS + 1))
        "$GB10" tune "$CK_DIR/${s}_best.ck" "$CK_DIR/${s}_tuned.ck" 200000 "$new_lr" >/dev/null
        mv -f "$CK_DIR/${s}_tuned.ck" "$CK_DIR/${s}_best.ck"
        echo "$new_lr"     > "$CK_DIR/${s}.lr"
        echo "$new_stride" > "$CK_DIR/${s}.stride"
      fi
    fi

    ts=$(date -u +%FT%TZ)
    printf "%s\t%d\t%s\t%d\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%d\t%d\t%s\n" \
      "$ts" "$ROUNDS_DONE" "$s" "$nxt_s" "$cur_lr" "$stride" "$shuf" "$base_v" "$best_v" "$cand_v" "$decision" "$delta" "$XID_D" "$sp_fnv" >> "$TSV"
    echo "[$ts] R=$ROUNDS_DONE strand=$s step=$nxt_s lr=$cur_lr shuf=$shuf val=$cand_v (best=$best_v, d=$delta) -> $decision xid=$XID_D fnv=$sp_fnv"
  done

  if [ "$ACTIVE" -eq 0 ]; then
    echo "[$(date -u +%FT%TZ)] ALL_STRANDS_CONVERGED_CLEANLY rounds=$ROUNDS_DONE"
    break
  fi

  if [ $((ROUNDS_DONE % 5)) -eq 0 ]; then
    unm=$(eval_micro "$BASE" "$CK_DIR/om2_systems_val.tok" "$(cat "$CK_DIR/om2_systems.val_w")")
    b0=$(cat "$CK_DIR/om2_systems.base_val")
    if [ "$unm" != "$b0" ]; then
      if [ "$unm" -gt "$b0" ]; then
        drift_u6=$((unm - b0))
      else
        drift_u6=$((b0 - unm))
      fi
      if [ -x "$RSI_CB" ] && [ -f "$CB_DIR/om2_systems.omcb" ]; then
        "$RSI_CB" step "$CB_DIR/om2_systems.omcb" "$b0" 0 "$drift_u6" 2000 "spine_drift_abort" || true
      fi
      echo "ABORT: BASE SPINE DRIFT ($unm != $b0)" >&2
      ABORT_REASON="spine_drift"
      exit 97
    fi
    echo "[$(date -u +%FT%TZ)] ZERO_FORGETTING_CHECK round=$ROUNDS_DONE base_unmounted=$unm drift=0 PASS"
  fi
done

echo "=== 3. ONE-SHOT UNCONTAMINATED SEALED-TEST EVALUATION (NEVER TOUCHED DURING TRAINING/SELECTION) ==="
{
  echo "# SEALED TEST EVALUATION (test_query_history=NONE during training & selection)"
  printf "strand\tstep\tbase_sealed_test\tpromoted_sealed_test\tdelta_sealed_test\tunmounted_check\tdrift\tsp_fnv64\n"
  for s in $STRANDS; do
    te_w=$(cat "$CK_DIR/${s}.test_w")
    bt=$(cat "$CK_DIR/${s}.base_test")
    pt=$(eval_micro "$CK_DIR/${s}_best.ck" "$CK_DIR/${s}_test.tok" "$te_w")
    ut=$(eval_micro "$BASE" "$CK_DIR/${s}_test.tok" "$te_w")
    dt=$((bt - pt))
    dr=$((ut - bt))
    fnv="none"
    if [ -f "$SP_DIR/${s}.sp" ]; then
      fnv=$("$WORK/bin/principia1_compose" "$SP_DIR/${s}.sp" | sed -n 's/.*fnv64=\(0x[0-9a-f]*\).*/\1/p')
    fi
    if [ -x "$RSI_CB" ] && [ -f "$CB_DIR/${s}.omcb" ]; then
      "$RSI_CB" check-anchor "$CB_DIR/${s}.omcb" "$pt" || true
    fi
    printf "%s\t%s\t%s\t%s\t%d\t%s\t%d\t%s\n" "$s" "$(cat "$CK_DIR/${s}.step")" "$bt" "$pt" "$dt" "$ut" "$dr" "$fnv"
  done
} | tee "$FINAL_REPORT"

echo "=== RSI_4H_LIVE_COMPLETE rc=0 rounds=$ROUNDS_DONE promotes=$PROMOTES rollbacks=$ROLLBACKS lr_halvings=$LR_HALVINGS ==="
FINAL_RC=0
ABORT_REASON="none"

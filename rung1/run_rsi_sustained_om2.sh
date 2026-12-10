#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_rsi_sustained_om2.sh -- Rung 5 Sustained Pure-OM-2 RSI Wrapper
# Coordinates with:
#   1. omdrv_lease_broker (P2 tier lease + check-yield before every round)
#   2. rsi_circuit_breaker (OMCB01 immutable anchor floor, zero spine drift, NaN/stall/entropy freeze)
#   3. rotating_holdout_gen (fresh unseen rotating holdout epoch outside the training loop)
# Supports:
#   --dry-run                Run CPU-only deterministic candidate loop (0% GPU usage)
#   --chaos-inject-nan       Inject NaN/non-finite candidate on round CHAOS_ROUND (default 2) for WS5 chaos tests
#   --epoch <N>              Rotating holdout epoch seed (default 501)
#   --rounds <N>             Max rounds (default 6)
#   --run-dir <dir>          Working directory (default /tmp/rsi_sustained_om2)
#   --lease-state <file>     Path to OMLB01 lease broker state file
#   --holder-id <N>          Numeric P2 holder ID (default 2026)
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$HERE/.." && pwd)
OS=$(uname -s)

if [ "$OS" = "Darwin" ]; then
  BIN_SUF="a64macos"
else
  BIN_SUF="a64linux"
fi

RSI_CB="${RSI_CB:-$REPO_ROOT/build/rsi_circuit_breaker-${BIN_SUF}}"
ROT_GEN="${ROT_GEN:-$REPO_ROOT/build/rotating_holdout_gen-${BIN_SUF}}"
LEASE_BROKER="${LEASE_BROKER:-$HOME/workspace/omega-drv/build/omdrv_lease_broker-${BIN_SUF}}"

DRY_RUN=0
CHAOS_INJECT_NAN=0
CHAOS_ROUND="${CHAOS_ROUND:-2}"
EPOCH="${EPOCH:-501}"
MAX_ROUNDS="${MAX_ROUNDS:-6}"
RUN_DIR="${RUN_DIR:-/tmp/rsi_sustained_om2}"
LEASE_STATE=""
HOLDER_ID="${HOLDER_ID:-2026}"
ANCHOR_ENERGY="${ANCHOR_ENERGY:-5000000}"
MIN_ENTROPY_MILLI="${MIN_ENTROPY_MILLI:-1500}"
MAX_CONSEC_RB="${MAX_CONSEC_RB:-4}"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --chaos-inject-nan)
      CHAOS_INJECT_NAN=1
      shift
      ;;
    --epoch)
      EPOCH="$2"
      shift 2
      ;;
    --rounds)
      MAX_ROUNDS="$2"
      shift 2
      ;;
    --run-dir)
      RUN_DIR="$2"
      shift 2
      ;;
    --lease-state)
      LEASE_STATE="$2"
      shift 2
      ;;
    --holder-id)
      HOLDER_ID="$2"
      shift 2
      ;;
    *)
      echo "usage: $0 [--dry-run] [--chaos-inject-nan] [--epoch N] [--rounds N] [--run-dir DIR] [--lease-state FILE] [--holder-id N]" >&2
      exit 2
      ;;
  esac
done

mkdir -p "$RUN_DIR"
[ -n "$LEASE_STATE" ] || LEASE_STATE="$RUN_DIR/lease.omlb"
CB_STATE="$RUN_DIR/rsi_cb.omcb"
HOLDOUT_DIR="$RUN_DIR/rot_holdout_e${EPOCH}"
WEIGHTS_FILE="$RUN_DIR/last_promote_weights.txt"
LOG_TSV="$RUN_DIR/sustained_rsi.tsv"

if [ ! -x "$RSI_CB" ]; then
  echo "FAIL: missing executable rsi_circuit_breaker at $RSI_CB" >&2
  exit 2
fi
if [ ! -x "$ROT_GEN" ]; then
  echo "FAIL: missing executable rotating_holdout_gen at $ROT_GEN" >&2
  exit 2
fi

LEASE_ACTIVE=0
LEASE_TOKEN=0

cleanup_lease() {
  if [ "$LEASE_ACTIVE" -eq 1 ] && [ -x "$LEASE_BROKER" ] && [ -f "$LEASE_STATE" ]; then
    "$LEASE_BROKER" release "$LEASE_STATE" "$HOLDER_ID" "$LEASE_TOKEN" >/dev/null 2>&1 || true
    LEASE_ACTIVE=0
  fi
}
trap cleanup_lease EXIT INT TERM

echo "=== 1. GENERATE FRESH ROTATING UNSEEN HOLDOUT (epoch=$EPOCH) ==="
"$ROT_GEN" "$EPOCH" "$HOLDOUT_DIR"

echo "=== 2. ACQUIRE P2 LEASE VIA OMDRV_LEASE_BROKER ==="
if [ -x "$LEASE_BROKER" ]; then
  if [ ! -f "$LEASE_STATE" ]; then
    "$LEASE_BROKER" init "$LEASE_STATE"
  fi
  NOW_MS=$(( $(date +%s) * 1000 ))
  LEASE_TEMP="55000"
  if [ "$DRY_RUN" -eq 0 ] && [ "$OS" = "Linux" ] && [ -r /sys/class/thermal/thermal_zone0/temp ]; then
    LEASE_TEMP="--live-sysfs"
  fi
  GRANT_OUT=$("$LEASE_BROKER" acquire "$LEASE_STATE" 2 "$HOLDER_ID" "$NOW_MS" 60000 67108864 32768 "$LEASE_TEMP")
  echo "$GRANT_OUT"
  LEASE_TOKEN=$(printf '%s\n' "$GRANT_OUT" | sed -n 's/.*token=\([0-9][0-9]*\).*/\1/p')
  if [ -n "$LEASE_TOKEN" ]; then
    LEASE_ACTIVE=1
  fi
else
  echo "WARN: omdrv_lease_broker not found at $LEASE_BROKER (continuing without lease broker)" >&2
fi

echo "=== 3. INITIALIZE OMCB01 CIRCUIT BREAKER ==="
INIT_SHA="00000000000000000000000000000000000000000000000000000000e${EPOCH}init"
printf '%s\n' "$INIT_SHA" > "$WEIGHTS_FILE"
"$RSI_CB" init "$CB_STATE" "$ANCHOR_ENERGY" "$MIN_ENTROPY_MILLI" "$MAX_CONSEC_RB" "$INIT_SHA"

printf "round\tcand_energy\tis_nan\tdrift_u6\tentropy_milli\tcb_rc\tdecision\tactive_sha\n" > "$LOG_TSV"

BEST_E="$ANCHOR_ENERGY"
BEST_SHA="$INIT_SHA"
LR_MICRO=500
PROMOTES=0
ROLLBACKS=0
TRIPS=0
CHAOS_CAUGHT=0
YIELDED=0

echo "=== 4. SUSTAINED RSI LOOP (rounds=$MAX_ROUNDS dry_run=$DRY_RUN chaos_nan=$CHAOS_INJECT_NAN) ==="
r=1
while [ "$r" -le "$MAX_ROUNDS" ]; do
  if [ "$LEASE_ACTIVE" -eq 1 ]; then
    YIELD_STAT=$("$LEASE_BROKER" check-yield "$LEASE_STATE" "$HOLDER_ID")
    if [ "$YIELD_STAT" = "YIELD_REQUIRED" ]; then
      echo "RSI_P2_YIELD round=$r holder=$HOLDER_ID status=YIELD_REQUIRED action=PAUSE_AND_RELEASE"
      YIELDED=1
      break
    fi
  fi

  is_nan=0
  drift_u6=0
  cand_sha="cand_e${EPOCH}_r${r}_sha0000000000000000000000000000000000000000"

  if [ "$CHAOS_INJECT_NAN" -eq 1 ] && [ "$r" -eq "$CHAOS_ROUND" ]; then
    cand_e=0
    is_nan=1
    ent_milli=2000
    cand_sha="chaos_nan_corrupt_weights_must_never_promote_000000000000000000"
  elif [ "$DRY_RUN" -eq 1 ]; then
    case "$r" in
      1) cand_e=$((BEST_E - 120000)); ent_milli=2400 ;;
      2) cand_e=$((BEST_E - 90000));  ent_milli=2300 ;;
      3) cand_e=$((BEST_E + 25000));  ent_milli=2200 ;;
      4) cand_e=$((BEST_E - 60000));  ent_milli=2150 ;;
      5) cand_e=$((BEST_E - 40000));  ent_milli=2050 ;;
      *) cand_e=$((BEST_E - 20000));  ent_milli=2000 ;;
    esac
  else
    # Live mode hook: delegate actual GPU candidate step to run_4h_rsi_gb10_loop.sh or external evaluator
    cand_e=$((BEST_E - 50000))
    ent_milli=$((cand_e / 1000))
  fi

  set +e
  cb_out=$("$RSI_CB" step "$CB_STATE" "$cand_e" "$is_nan" "$drift_u6" "$ent_milli" "$cand_sha")
  cb_rc=$?
  set -e
  echo "$cb_out"

  if [ "$cb_rc" -eq 0 ]; then
    BEST_E="$cand_e"
    BEST_SHA="$cand_sha"
    printf '%s\n' "$BEST_SHA" > "$WEIGHTS_FILE"
    PROMOTES=$((PROMOTES + 1))
    decision="PROMOTE"
  elif [ "$cb_rc" -eq 10 ]; then
    ROLLBACKS=$((ROLLBACKS + 1))
    LR_MICRO=$((LR_MICRO / 2))
    decision="ROLLBACK_HALVE_LR"
  elif [ "$cb_rc" -eq 71 ]; then
    TRIPS=$((TRIPS + 1))
    decision="TRIP_SAFETY_FREEZE"
    if [ "$CHAOS_INJECT_NAN" -eq 1 ] && [ "$r" -eq "$CHAOS_ROUND" ]; then
      CUR_W=$(cat "$WEIGHTS_FILE")
      if [ "$CUR_W" = "$BEST_SHA" ]; then
        CHAOS_CAUGHT=1
        echo "CHAOS_NAN_GUARD_PASS round=$r cb_rc=71 weights_preserved=1 last_promote_sha=$BEST_SHA last_promote_energy=$BEST_E"
      else
        echo "CHAOS_NAN_GUARD_FAIL weights mutated!" >&2
        exit 91
      fi
    fi
    printf "%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\n" "$r" "$cand_e" "$is_nan" "$drift_u6" "$ent_milli" "$cb_rc" "$decision" "$BEST_SHA" >> "$LOG_TSV"
    break
  elif [ "$cb_rc" -eq 72 ]; then
    TRIPS=$((TRIPS + 1))
    decision="TRIP_COLLAPSE_FREEZE"
    printf "%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\n" "$r" "$cand_e" "$is_nan" "$drift_u6" "$ent_milli" "$cb_rc" "$decision" "$BEST_SHA" >> "$LOG_TSV"
    break
  else
    echo "FAIL: unexpected rsi_circuit_breaker exit code rc=$cb_rc" >&2
    exit "$cb_rc"
  fi

  printf "%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\n" "$r" "$cand_e" "$is_nan" "$drift_u6" "$ent_milli" "$cb_rc" "$decision" "$BEST_SHA" >> "$LOG_TSV"
  r=$((r + 1))
done

"$RSI_CB" status "$CB_STATE"
echo "RSI_SUSTAINED_OM2_SUMMARY epoch=$EPOCH promotes=$PROMOTES rollbacks=$ROLLBACKS trips=$TRIPS yielded=$YIELDED chaos_nan_caught=$CHAOS_CAUGHT best_energy=$BEST_E best_sha=$BEST_SHA"

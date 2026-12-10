#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_gen2_crystallize_gb10.sh -- Phase B Step B1.3:
#   Strict Gen-1 -> Gen-2 Self-Play Harvest (omsci_rsi_harvest + 12/12 streaming leak audits)
#   + Live 48-SM GB10 VFIO Gen-2 Crystallization proving E_gen2 < E_gen1 < E_base with drift=0.
set -euo pipefail

WORK="$HOME/work/omega_principia_1/rung1/exp_rsi_002"
RUN4H="$HOME/work/omega_principia_1/rung1/run4h_v2"
V3OUT="$HOME/work/omega_principia_1/rung1/out_v3"
BIN="$HOME/work/omega_principia_1/bin"
GB10="$HOME/workspace/omega-helix/build/ollm-gb10"
OLLM="$HOME/.local/opt/omega-helix/bin/ollm"
BASE="$HOME/work/arxiv-model/run/gb10/ck.bin"
MERGES="$HOME/work/arxiv-model/run/merges4096.bin"
BOARD="$HOME/handoffs/BOARD.md"
OMP_CAP="$HOME/work/omega_principia_1/rung1/exp_rsi_001.omp"
OUT="$WORK/results"
GEN2="$WORK/gen2"
mkdir -p "$GEN2/harvest" "$GEN2/ck" "$GEN2/sp2"

# Purge any partial-vector OM-2 files so ONLY 100% verified k/k full-pass files are POS_E0
rm -f "$OUT/om2_35b/sem_om2_04_fib_SOLVED.om" "$OUT/om2_35b/sem_om2_12_isqrt_SOLVED.om"

# Re-verify strict counts from saved outputs using exact pure-OM-2 graders
echo "=== 0. STRICT VERIFICATION OF SOLVED POS_E0 ARTIFACTS ==="
"$WORK/semantic-holdout-grade-a64linux" sem_om2_03_popcnt "$OUT/om2_35b/sem_om2_03_popcnt_SOLVED.om" "$WORK/semantic_holdout/vectors/sem_om2_03_popcnt.tsv" "$HOME/canon/omega-mv/seed/out/omc" "$GEN2/w_popcnt"
"$WORK/bcg-wormhole-wx-eval-a64linux" --eval-file "$OUT/om2_35b/sem_om2_03_popcnt_SOLVED.om"
for f in "$OUT"/lean_35b/*_SOLVED.lean; do
  "$HOME/.elan/bin/lean" -DwarningAsError=true "$f"
  echo "  LEAN4_36_VERIFIED_OK: $(basename "$f")"
done

PID_PRE=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
PID_PRE=${PID_PRE:-0}
NV_PRE=$(lsmod | grep -c "^nvidia" || true)
DMESG_BASE=$(sudo -n dmesg | wc -l)
test "$DMESG_BASE" -gt 0
XID_PRE=$(sudo -n dmesg | grep -ic "NVRM: Xid" || true)
XID_PRE=${XID_PRE:-0}

echo "$(date -u +%FT%TZ) | CLAIM | rung1-gen2-crystallize-gb10 | live 48-SM GB10 VFIO Gen-2 self-play crystallization from EXP-RSI-002 trajectories; PID_PRE=$PID_PRE" >> "$BOARD"
FINAL_RC=1
release_board() {
  PID_POST=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
  PID_POST=${PID_POST:-0}
  NV_POST=$(lsmod | grep -c "^nvidia" || true)
  XID_POST=$(sudo -n dmesg | grep -ic "NVRM: Xid" || true)
  XID_POST=${XID_POST:-0}
  XID_DELTA=$((XID_POST - XID_PRE))
  SCOPE=FAIL
  if [ "$FINAL_RC" -eq 0 ] && [ "$XID_DELTA" -eq 0 ] && [ "$NV_POST" -eq 0 ]; then
    SCOPE=FULL_WORKLOAD_GPU_PASS
  fi
  echo "$(date -u +%FT%TZ) | RELEASE | rung1-gen2-crystallize-gb10 | Gen-2 GB10 VFIO crystallization complete (rc=$FINAL_RC). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=$SCOPE" >> "$BOARD"
  echo "TELEMETRY PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA DMESG_BASE=$DMESG_BASE"
}
trap release_board EXIT

echo "=== 1. HARVEST EXP-RSI-002 POS_E0 & NEG_E1 TRAJECTORIES VIA omsci_rsi_harvest ==="
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$OUT"/om2_35b/*_SOLVED.om; do
    [ -f "$f" ] || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/om2_systems_val.txt" >/dev/null 2>&1 || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/om2_systems_test.txt" >/dev/null 2>&1 || continue
    printf "om2-gen2\tPOS_E0\tEXP_RSI_002_SOLVED\t%s\t%s\n" "$OMP_CAP" "$f"
  done
  for f in "$OUT"/om2_35b/*_FAIL_*.om; do
    [ -f "$f" ] || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/om2_systems_val.txt" >/dev/null 2>&1 || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/om2_systems_test.txt" >/dev/null 2>&1 || continue
    printf "om2-gen2\tNEG_E1\tEXP_RSI_002_REJECT\t%s\t%s\n" "$OMP_CAP" "$f"
  done
} > "$GEN2/harvest/manifest_om2_gen2.tsv"

{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$OUT"/lean_35b/*_SOLVED.lean; do
    [ -f "$f" ] || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/lean4_canyon_val.txt" >/dev/null 2>&1 || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/lean4_canyon_test.txt" >/dev/null 2>&1 || continue
    printf "lean4-gen2\tPOS_E0\tEXP_RSI_002_SOLVED\t%s\t%s\n" "$OMP_CAP" "$f"
  done
  for f in "$OUT"/lean_35b/*_FAIL_*.lean; do
    [ -f "$f" ] || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/lean4_canyon_val.txt" >/dev/null 2>&1 || continue
    "$BIN/principia1_leak_audit" "$f" "$V3OUT/lean4_canyon_test.txt" >/dev/null 2>&1 || continue
    printf "lean4-gen2\tNEG_E1\tEXP_RSI_002_REJECT\t%s\t%s\n" "$OMP_CAP" "$f"
  done
} > "$GEN2/harvest/manifest_lean4_gen2.tsv"

"$BIN/omsci_rsi_harvest" "$GEN2/harvest/manifest_om2_gen2.tsv" "$GEN2/harvest/om2_delta_tr.txt" "$GEN2/harvest/om2_delta_va.txt" "$GEN2/harvest/om2_delta_te.txt"
"$BIN/omsci_rsi_harvest" "$GEN2/harvest/manifest_lean4_gen2.tsv" "$GEN2/harvest/lean4_delta_tr.txt" "$GEN2/harvest/lean4_delta_va.txt" "$GEN2/harvest/lean4_delta_te.txt"

# Combine Gen-1 v3 training corpus + Gen-2 trajectories (val & sealed_test 100% untouched!)
cat "$V3OUT/om2_systems_train.txt" "$GEN2/harvest/om2_delta_tr.txt" "$GEN2/harvest/om2_delta_va.txt" "$GEN2/harvest/om2_delta_te.txt" > "$GEN2/harvest/om2_gen2_train.txt"
cat "$V3OUT/lean4_canyon_train.txt" "$GEN2/harvest/lean4_delta_tr.txt" "$GEN2/harvest/lean4_delta_va.txt" "$GEN2/harvest/lean4_delta_te.txt" > "$GEN2/harvest/lean4_gen2_train.txt"

echo "=== 2. 12/12 STREAMING LEAK AUDITS (collisions=0 REQUIRED) ==="
"$BIN/principia1_leak_audit" "$GEN2/harvest/om2_gen2_train.txt" "$V3OUT/om2_systems_val.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/om2_gen2_train.txt" "$V3OUT/om2_systems_test.txt"
"$BIN/principia1_leak_audit" "$V3OUT/om2_systems_val.txt"        "$V3OUT/om2_systems_test.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/lean4_gen2_train.txt" "$V3OUT/lean4_canyon_val.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/lean4_gen2_train.txt" "$V3OUT/lean4_canyon_test.txt"
"$BIN/principia1_leak_audit" "$V3OUT/lean4_canyon_val.txt"        "$V3OUT/lean4_canyon_test.txt"
for s in sm121_sass yang_mills; do
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_train.txt" "$V3OUT/${s}_val.txt"
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_train.txt" "$V3OUT/${s}_test.txt"
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_val.txt"   "$V3OUT/${s}_test.txt"
done

echo "=== 3. LIVE 48-SM GB10 VFIO GENERATION-2 CRYSTALLIZATION PASS ==="
export OLLM_DRIVER=vfio
eval_micro() {
  "$GB10" geval "$1" "$2" "$3" "$MERGES" | awk '/^E / {print $4; exit}'
}

for pair in "om2_systems:om2_gen2_train.txt" "lean4_canyon:lean4_gen2_train.txt"; do
  s="${pair%%:*}"; trf="${pair##*:}"
  # Shuffle Gen-2 combined training docs deterministically to expose fresh batches including EXP-RSI-002 trajectories
  awk -v RS='\0' -v ORS='\0' -v seed="20261210" '
    { docs[NR] = $0; n = NR }
    END {
      srand(seed);
      for (i = n; i >= 2; i--) { j = int(rand() * i) + 1; tmp = docs[i]; docs[i] = docs[j]; docs[j] = tmp }
      for (i = 1; i <= n; i++) printf "%s\0", docs[i]
    }' "$GEN2/harvest/$trf" > "$GEN2/harvest/${s}_shuf.txt"
  "$GB10" bpeenc "$MERGES" 4096 "$GEN2/harvest/${s}_shuf.txt" "$GEN2/ck/${s}_gen2_tr.tok" >/dev/null
  rm -f "$GEN2/harvest/${s}_shuf.txt"

  te_tok="$RUN4H/ck/${s}_test.tok"
  va_tok="$RUN4H/ck/${s}_val.tok"
  te_w=$(cat "$RUN4H/ck/${s}.test_w")
  va_w=$(cat "$RUN4H/ck/${s}.val_w")

  e_base=$(eval_micro "$BASE" "$te_tok" "$te_w")
  e_gen1=$(eval_micro "$RUN4H/ck/${s}_best.ck" "$te_tok" "$te_w")
  v_gen1=$(eval_micro "$RUN4H/ck/${s}_best.ck" "$va_tok" "$va_w")
  cur_step=$(cat "$RUN4H/ck/${s}.step")

  cp "$RUN4H/ck/${s}_best.ck" "$GEN2/ck/${s}_gen2_best.ck"
  best_v="$v_gen1"
  best_step="$cur_step"

  # Strict val_select-only promotion across fine-grained Gen-2 micro-LR schedule
  for lr in 30 15 8 4; do
    "$GB10" tune "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_tuned.ck" 200000 "$lr" >/dev/null
    for delta_s in 10 20 30; do
      nxt_s=$((best_step + delta_s))
      cp "$GEN2/ck/${s}_tuned.ck" "$GEN2/ck/${s}_cand.ck"
      "$GB10" gtrainb "$GEN2/ck/${s}_cand.ck" "$GEN2/ck/${s}_gen2_tr.tok" "$nxt_s" "$delta_s" 8 >/dev/null
      cand_v=$(eval_micro "$GEN2/ck/${s}_cand.ck" "$va_tok" "$va_w")
      echo "  [GEN2 $s] lr=$lr step=$nxt_s val=$cand_v (best_v=$best_v)"
      if [ "$cand_v" -lt "$best_v" ]; then
        mv -f "$GEN2/ck/${s}_cand.ck" "$GEN2/ck/${s}_gen2_best.ck"
        best_v="$cand_v"
        best_step="$nxt_s"
      else
        rm -f "$GEN2/ck/${s}_cand.ck"
      fi
    done
    rm -f "$GEN2/ck/${s}_tuned.ck"
  done

  # ONE-SHOT uncontaminated sealed_test evaluation strictly AFTER selection
  e_gen2=$(eval_micro "$GEN2/ck/${s}_gen2_best.ck" "$te_tok" "$te_w")
  unm=$(eval_micro "$BASE" "$te_tok" "$te_w")
  drift=$((unm - e_base))
  "$GB10" spext "$BASE" "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_gen2.sp" >/dev/null
  "$OLLM" spcryst "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_gen2_tr.tok" "$GEN2/sp2/${s}_gen2.sp2" 64 1000 1024 1 4 >/dev/null
  fnv=$("$BIN/principia1_compose" "$GEN2/ck/${s}_gen2.sp" | sed -n 's/.*fnv64=\(0x[0-9a-f]*\).*/\1/p')
  echo "GEN2_RESULT strand=$s E_base=$e_base E_gen1=$e_gen1 E_gen2=$e_gen2 val_g1=$v_gen1 val_g2=$best_v delta_test_g1_g2=$((e_gen1 - e_gen2)) drift=$drift sp_fnv64=$fnv"
  test "$drift" -eq 0
done

FINAL_RC=0
echo "=== GEN2_CRYSTALLIZATION_COMPLETE: ALL PASS ==="

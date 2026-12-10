#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# gate_rung1_rsi.sh -- Pure Seeded OM-2 Rung 1 3-Way Zero-Leakage Harvester & Negative-Control Gate (v3)
# Zero C/gcc, zero Python. Harvests ALL 1,608 .om + 974 .lean + 14 .omdrv + 595 .omp + neg_ctrl mutants
# at 8192 B/artifact into strict 3-way splits (train 80% / val_select 10% / sealed_test 10%)
# audited across ALL THREE PAIRS by streaming zero-truncation principia1_leak_audit.om.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
PRIN="${OMEGA_PRINCIPIA:-$HOME/workspace/omega-principia}"
DRV="${OMEGA_DRV:-$HOME/workspace/omega-drv}"
INSPECTOR="${INSPECTOR:-$HOME/.local/bin/omega-inspector}"
OUT="$HERE/rung1/out"
BIN="$HERE/build"
mkdir -p "$OUT" "$BIN"

OS=$(uname -s)
if [ "$OS" = "Darwin" ]; then
  OMC="${OMC:-$HOME/.local/bin/omc}"
else
  OMC="${OMC:-$HOME/omega-mv/seed/out/omc}"
fi

compile_om() {
  src="$1"
  dst="$2"
  "$INSPECTOR" scan "$src" --strict
  if [ "$OS" = "Darwin" ]; then
    { printf 'target a64macos\n'; cat "$src"; } | "$OMC" > "$dst"
    chmod +x "$dst"
    codesign -s - -f "$dst" >/dev/null 2>&1
  else
    "$OMC" < "$src" > "$dst"
    chmod +x "$dst"
  fi
}

echo "=== 1. SCAN & COMPILE PURE-OM-2 v3 HARVESTER + STREAMING LEAK AUDITOR ==="
compile_om "$HERE/src/omsci_rsi_harvest.om" "$BIN/omsci_rsi_harvest"
compile_om "$HERE/principia_1/src/principia1_leak_audit.om" "$BIN/principia1_leak_audit"

echo "=== 2. BUILD FULL MULTI-MB CONTRASTIVE MANIFESTS (ALL .OM + ALL .LEAN + ALL .OMDRV + NEG_CTRL) ==="
OMP_DRV=$(ls "$PRIN"/paper/*omdrv*.omp "$PRIN"/paper/*sm121*.omp "$PRIN"/paper/*driverless*.omp 2>/dev/null | head -n 1)
OMP_YM=$(ls "$PRIN"/paper/*su3*bipartite*.omp "$PRIN"/paper/*su3*beta6*.omp "$PRIN"/paper/*yang_mills*.omp 2>/dev/null | head -n 1)

# Strand 1: om2-systems (all 14 .omdrv + all omega-drv .om + all non-SU3 omega-principia src/*.om + adv_fault/bcg_tr)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$DRV"/contracts/*.omdrv; do
    [ -f "$f" ] && printf "om2-systems\tPOS_E0\tOMDRV_CONTRACT\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$DRV"/src/*.om "$DRV"/qemu/*.om "$DRV"/build/*.om; do
    [ -f "$f" ] || continue
    case "$(basename "$f")" in
      *adv_fault*) printf "om2-systems\tNEG_E1\tADV_FAULT_MUTANT\t%s\t%s\n" "$OMP_DRV" "$f" ;;
      *)           printf "om2-systems\tPOS_E0\tOM_SOURCE\t%s\t%s\n" "$OMP_DRV" "$f" ;;
    esac
  done
  for f in $(find "$PRIN/src" -name "*.om" | sort); do
    printf "om2-systems\tPOS_E0\tPRINCIPIA_OM\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$DRV"/build/pipe_over_*.omdrv "$DRV"/receipts/qemu_aarch64_drv_gate.txt \
           "$HERE"/bcg_tr/receipts/live_om2_h2h.tsv "$HERE"/bcg_tr/receipts/phase2_live_run.log; do
    [ -f "$f" ] && printf "om2-systems\tNEG_E1\tHARD_NEG\t%s\t%s\n" "$OMP_DRV" "$f"
  done
} > "$OUT/manifest_om2_systems.tsv"

# Strand 2: lean4-canyon (ALL 974 omega-principia .lean + omega-drv + omega-proof-ai .lean + ALL neg_ctrl/mutants)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$DRV"/proofs/*.lean "$HERE"/principia_1/proofs/*.lean; do
    [ -f "$f" ] && printf "lean4-canyon\tPOS_E0\tLEAN4_PROOF\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in $(find "$PRIN/proofs" -name "*.lean" | sort); do
    printf "lean4-canyon\tPOS_E0\tLEAN4_PROOF\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in "$PRIN"/experiments/audit_glueball_errata/raw_logs/neg_ctrl_*.txt \
           "$PRIN"/experiments/ham_tour_discovery/*audit*/*adversary_test.om \
           "$PRIN"/experiments/clock_free_layers/harness_unsealed/layer_01/l01_mutant.om \
           "$PRIN"/experiments/navier_stokes_proof_training/artifacts/logs/sp2_tamper.log \
           "$PRIN"/build/*.tamper.out \
           "$HERE"/bcg_tr/receipts/live_lean_h2h.tsv; do
    [ -f "$f" ] && printf "lean4-canyon\tNEG_E1\tNEG_CTRL_MUTANT\t%s\t%s\n" "$OMP_YM" "$f"
  done
} > "$OUT/manifest_lean4_canyon.tsv"

# Strand 3: sm121-sass (SM121/GB10/VFIO/GPU sources + Campaigns A-H + Monk/SMEM negatives)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$DRV"/src/*.om "$DRV"/receipts/gb10_*.txt "$DRV"/docs/evidence/gb10_silicon_summary.txt; do
    [ -f "$f" ] && printf "sm121-sass\tPOS_E0\tSM121_SILICON\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in $(ls "$PRIN"/src/*sm121*.om "$PRIN"/src/*gb10*.om "$PRIN"/src/*vfio*.om "$PRIN"/src/*gpu*.om 2>/dev/null | sort -u); do
    [ -f "$f" ] && printf "sm121-sass\tPOS_E0\tSM121_OM\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$DRV"/receipts/gb10_monk_static_gate.txt "$DRV"/build/pipe_over_smem.omdrv "$DRV"/build/pipe_over_regs.omdrv; do
    [ -f "$f" ] && printf "sm121-sass\tNEG_E1\tMONK_HAZARD_NEG\t%s\t%s\n" "$OMP_DRV" "$f"
  done
} > "$OUT/manifest_sm121_sass.tsv"

# Strand 4: yang-mills-su3 (ALL SU(3) / Yang-Mills / peeling .lean + .om + killed neg_ctrl)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in $(ls "$PRIN"/proofs/*[Ss][Uu]3*.lean "$PRIN"/proofs/*[Yy]ang*.lean "$PRIN"/proofs/*[Pp]eeling*.lean "$PRIN"/proofs/*[Bb]ipartite*.lean "$PRIN"/proofs/*[Cc]anyon*.lean "$PRIN"/proofs/*[Bb]alaban*.lean 2>/dev/null | sort -u); do
    [ -f "$f" ] && printf "yang-mills-su3\tPOS_E0\tYM_LEAN4\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in $(ls "$PRIN"/src/*su3*.om "$PRIN"/src/*ym_*.om "$PRIN"/src/*yang*.om "$PRIN"/src/*peeling*.om "$PRIN"/src/*balaban*.om 2>/dev/null | sort -u); do
    [ -f "$f" ] && printf "yang-mills-su3\tPOS_E0\tYM_OM\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in "$PRIN"/experiments/audit_glueball_errata/raw_logs/neg_ctrl_*.txt "$PRIN"/build/yang_mills_*.tamper.out; do
    [ -f "$f" ] && printf "yang-mills-su3\tNEG_E1\tYM_NEG_CTRL\t%s\t%s\n" "$OMP_YM" "$f"
  done
} > "$OUT/manifest_yang_mills.tsv"

echo "=== 3. RUN 3-WAY ZERO-LEAKAGE HARVEST (TRAIN 80% / VAL_SELECT 10% / SEALED_TEST 10%) ==="
for s in om2_systems lean4_canyon sm121_sass yang_mills; do
  printf "  [%s] " "$s"
  "$BIN/omsci_rsi_harvest" "$OUT/manifest_${s}.tsv" "$OUT/${s}_train.txt" "$OUT/${s}_val.txt" "$OUT/${s}_test.txt"
done

echo "=== 4. STREAMING ZERO-TRUNCATION LEAK AUDIT ACROSS ALL 3 PAIRS (TRAIN/VAL, TRAIN/TEST, VAL/TEST) ==="
for s in om2_systems lean4_canyon sm121_sass yang_mills; do
  printf "  [%s tr-va] " "$s"; "$BIN/principia1_leak_audit" "$OUT/${s}_train.txt" "$OUT/${s}_val.txt"
  printf "  [%s tr-te] " "$s"; "$BIN/principia1_leak_audit" "$OUT/${s}_train.txt" "$OUT/${s}_test.txt"
  printf "  [%s va-te] " "$s"; "$BIN/principia1_leak_audit" "$OUT/${s}_val.txt"   "$OUT/${s}_test.txt"
done

echo "=== 5. MANDATORY BROKEN-MODEL NEGATIVE CONTROLS ==="
printf "BADOMP000000" > "$OUT/neg_bad.omp"
printf "om2-systems\tPOS_E0\tOM\t%s\t%s\n" "$OUT/neg_bad.omp" "$DRV/qemu/omdrv_qemu_efi.om" > "$OUT/neg_bad.tsv"
set +e
"$BIN/omsci_rsi_harvest" "$OUT/neg_bad.tsv" "$OUT/n_tr.txt" "$OUT/n_va.txt" "$OUT/n_te.txt"; RC_OMP=$?
printf "om2-systems\tBADLBL\tOM\t%s\t%s\n" "$OMP_DRV" "$DRV/qemu/omdrv_qemu_efi.om" > "$OUT/neg_lbl.tsv"
"$BIN/omsci_rsi_harvest" "$OUT/neg_lbl.tsv" "$OUT/n_tr.txt" "$OUT/n_va.txt" "$OUT/n_te.txt"; RC_LBL=$?
cp "$OUT/om2_systems_test.txt" "$OUT/neg_leak_test.txt"
printf "\n" >> "$OUT/neg_leak_test.txt"
awk 'length($0) >= 32 { print; exit }' "$OUT/om2_systems_train.txt" >> "$OUT/neg_leak_test.txt"
"$BIN/principia1_leak_audit" "$OUT/om2_systems_train.txt" "$OUT/neg_leak_test.txt"; RC_LEAK=$?
set -e
rm -f "$OUT/neg_bad.omp" "$OUT/neg_bad.tsv" "$OUT/neg_lbl.tsv" "$OUT/n_tr.txt" "$OUT/n_va.txt" "$OUT/n_te.txt" "$OUT/neg_leak_test.txt"
echo "NEG_CONTROLS: bad_omp_rc=$RC_OMP bad_label_rc=$RC_LBL injected_leak_rc=$RC_LEAK"
test "$RC_OMP" -eq 15 && test "$RC_LBL" -eq 16 && test "$RC_LEAK" -eq 12
echo "=== GATE_RUNG1_RSI_V3_3WAY: ALL PASS ==="

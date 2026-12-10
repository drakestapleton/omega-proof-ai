#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# gate_rung1_rsi.sh -- Pure Seeded OM-2 Rung 1 Capsule-to-RLVR Harvest, Zero-Leakage & Negative-Control Gate
# Zero C/gcc, zero Python. Runs natively on both Apple Silicon macOS (target a64macos) and DGX Spark (a64linux).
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

echo "=== 1. SCAN & COMPILE PURE-OM-2 HARVESTER + LEAK AUDITOR ==="
compile_om "$HERE/src/omsci_rsi_harvest.om" "$BIN/omsci_rsi_harvest"
compile_om "$HERE/principia_1/src/principia1_leak_audit.om" "$BIN/principia1_leak_audit"

echo "=== 2. PREREGISTRATION SHA-256 (EXP-RSI-001) ==="
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 "$HERE/rung1/PREREGISTRATION.md"
else
  sha256sum "$HERE/rung1/PREREGISTRATION.md"
fi

echo "=== 3. BUILD FULL CONTRASTIVE MANIFESTS (ALL 595 PAPER .OMP + ALL 14 .OMDRV + NEG_CTRL/MUTANTS) ==="
OMP_DRV=$(ls "$PRIN"/paper/*omdrv*.omp "$PRIN"/paper/*sm121*.omp "$PRIN"/paper/*driverless*.omp 2>/dev/null | head -n 1)
OMP_YM=$(ls "$PRIN"/paper/*su3*bipartite*.omp "$PRIN"/paper/*su3*beta6*.omp "$PRIN"/paper/*yang_mills*.omp 2>/dev/null | head -n 1)

# 3a. Strand 1: om2-systems (all 14 .omdrv contracts + omega-drv .om + QEMU EFI + adv_fault / overflow hard negatives)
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
  for f in "$DRV"/build/pipe_over_*.omdrv "$DRV"/receipts/qemu_aarch64_drv_gate.txt; do
    [ -f "$f" ] && printf "om2-systems\tNEG_E1\tAEGIS_FAULT_NEG\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$HERE"/bcg_tr/receipts/live_om2_h2h.tsv "$HERE"/bcg_tr/receipts/phase2_live_run.log; do
    [ -f "$f" ] && printf "om2-systems\tNEG_E1\tBCG_TR_TRAJ\t%s\t%s\n" "$OMP_DRV" "$f"
  done
} > "$OUT/manifest_om2_systems.tsv"

# 3b. Strand 2: lean4-canyon (omega-principia + omega-drv Lean 4 proofs + refuted neg_ctrl + adversary/tamper negatives)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$DRV"/proofs/*.lean "$HERE"/principia_1/proofs/*.lean; do
    [ -f "$f" ] && printf "lean4-canyon\tPOS_E0\tLEAN4_PROOF\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in $(find "$PRIN/proofs" -name "*.lean" | sort | head -n 120); do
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

# 3c. Strand 3: sm121-sass (SM121 emitter/runner/autotune + GB10 Campaigns A-H + Monk static/hazard kills)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$DRV"/src/omdrv_emit_sm121.om "$DRV"/src/omdrv_gb10_runner.om "$DRV"/src/omdrv_turing_autotune.om \
           "$DRV"/receipts/gb10_campaigns_abcd.txt "$DRV"/receipts/gb10_campaigns_cefgh.txt \
           "$DRV"/receipts/gb10_turing_exp003.txt "$DRV"/receipts/gb10_turing_exp004.txt \
           "$DRV"/docs/evidence/gb10_silicon_summary.txt; do
    [ -f "$f" ] && printf "sm121-sass\tPOS_E0\tSM121_SILICON\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in $(ls "$PRIN"/src/*sm121*.om "$PRIN"/src/*gb10*.om "$PRIN"/src/*vfio*.om 2>/dev/null | head -n 60); do
    [ -f "$f" ] && printf "sm121-sass\tPOS_E0\tSM121_OM\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$DRV"/receipts/gb10_monk_static_gate.txt "$DRV"/build/pipe_over_smem.omdrv "$DRV"/build/pipe_over_regs.omdrv; do
    [ -f "$f" ] && printf "sm121-sass\tNEG_E1\tMONK_HAZARD_NEG\t%s\t%s\n" "$OMP_DRV" "$f"
  done
} > "$OUT/manifest_sm121_sass.tsv"

# 3d. Unified Full Capsule Census Manifest (ALL 595 verified non-tamper paper/*.omp + all 3 strand manifests)
{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for omp in $(find "$PRIN/paper" -maxdepth 2 -name "*.omp" ! -name "*tamper*" | sort); do
    stem=$(basename "$omp" .omp)
    # Pair each verified .omp capsule with its matching .om, .lean, .tex, or .txt artifact if present, else papers.tsv
    src="$PRIN/papers.tsv"
    if [ -f "$PRIN/src/${stem}.om" ]; then
      src="$PRIN/src/${stem}.om"
    elif [ -f "$PRIN/paper/${stem}.tex" ]; then
      src="$PRIN/paper/${stem}.tex"
    elif [ -f "$PRIN/paper/${stem}.md" ]; then
      src="$PRIN/paper/${stem}.md"
    fi
    printf "principia-all\tPOS_E0\tOMP_CAPSULE\t%s\t%s\n" "$omp" "$src"
  done
  grep -v '^#' "$OUT/manifest_om2_systems.tsv"
  grep -v '^#' "$OUT/manifest_lean4_canyon.tsv"
  grep -v '^#' "$OUT/manifest_sm121_sass.tsv"
} > "$OUT/manifest_full_rung1.tsv"

echo "=== 4. RUN PURE-OM-2 HARVESTER + ZERO-LEAKAGE AUDIT ==="
for s in om2_systems lean4_canyon sm121_sass full_rung1; do
  printf "  [%s] " "$s"
  "$BIN/omsci_rsi_harvest" "$OUT/manifest_${s}.tsv" "$OUT/${s}_train.txt" "$OUT/${s}_held.txt"
done

echo "=== 5. PURE-OM-2 ZERO-LEAKAGE AUDIT (principia1_leak_audit, ZERO PYTHON) ==="
for s in om2_systems lean4_canyon sm121_sass; do
  printf "  [%s] " "$s"
  "$BIN/principia1_leak_audit" "$OUT/${s}_train.txt" "$OUT/${s}_held.txt"
done

echo "=== 6. MANDATORY BROKEN-MODEL NEGATIVE CONTROLS ==="
# 6a. Corrupted .omp capsule -> must exit 15
printf "BADOMP000000" > "$OUT/neg_bad.omp"
printf "om2-systems\tPOS_E0\tOM\t%s\t%s\n" "$OUT/neg_bad.omp" "$DRV/qemu/omdrv_qemu_efi.om" > "$OUT/neg_bad.tsv"
set +e
"$BIN/omsci_rsi_harvest" "$OUT/neg_bad.tsv" "$OUT/neg_tr.txt" "$OUT/neg_he.txt"
RC_OMP=$?
set -e
rm -f "$OUT/neg_bad.omp" "$OUT/neg_bad.tsv" "$OUT/neg_tr.txt" "$OUT/neg_he.txt"

# 6b. Invalid contrastive label -> must exit 16
printf "om2-systems\tBADLBL\tOM\t%s\t%s\n" "$OMP_DRV" "$DRV/qemu/omdrv_qemu_efi.om" > "$OUT/neg_lbl.tsv"
set +e
"$BIN/omsci_rsi_harvest" "$OUT/neg_lbl.tsv" "$OUT/neg_tr.txt" "$OUT/neg_he.txt"
RC_LBL=$?
set -e
rm -f "$OUT/neg_lbl.tsv" "$OUT/neg_tr.txt" "$OUT/neg_he.txt"

# 6c. Injected 1-line leak into held-out -> principia1_leak_audit must exit 12
cp "$OUT/om2_systems_held.txt" "$OUT/neg_leak_held.txt"
printf "\n" >> "$OUT/neg_leak_held.txt"
awk 'length($0) >= 32 { print; exit }' "$OUT/om2_systems_train.txt" >> "$OUT/neg_leak_held.txt"
set +e
"$BIN/principia1_leak_audit" "$OUT/om2_systems_train.txt" "$OUT/neg_leak_held.txt"
RC_LEAK=$?
set -e
rm -f "$OUT/neg_leak_held.txt"

echo "NEG_CONTROLS: bad_omp_rc=$RC_OMP bad_label_rc=$RC_LBL injected_leak_rc=$RC_LEAK"
if [ "$RC_OMP" -ne 15 ] || [ "$RC_LBL" -ne 16 ] || [ "$RC_LEAK" -ne 12 ]; then
  echo "FAIL: negative controls expected 15/16/12"
  exit 1
fi

echo "=== GATE_RUNG1_RSI_HARVEST: ALL PASS ==="

#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# verify_principia1.sh -- Pure Seeded OM-2 End-to-End Verification Gate for Omega-Principia-1
# Runs on DGX Spark (aarch64-linux). Zero C/gcc, zero Python required for core verifiers.
set -eu

ROOT="${PRINCIPIA1_ROOT:-$HOME/work/omega_principia_1}"
OMC="${OMC:-$HOME/omega-mv/seed/out/omc}"
INSPECTOR="${INSPECTOR:-$HOME/.local/bin/omega-inspector}"
OLLM="${OLLM:-$HOME/.local/opt/omega-helix/bin/ollm}"
BASE="${BASE:-$HOME/work/arxiv-model/run/gb10/ck.bin}"
MERGES="${MERGES:-$HOME/work/arxiv-model/run/merges4096.bin}"

cd "$ROOT"
mkdir -p bin out logs

echo "=== 1. OMEGA-INSPECTOR SCAN --STRICT (4 PURE OM-2 SOURCES) ==="
for src in src/principia1_manifest.om src/principia1_leak_audit.om src/principia1_mrmoe_router.om src/principia1_compose.om; do
  "$INSPECTOR" scan "$src" --strict
done

echo "=== 2. COMPILE ALL 4 PURE OM-2 BINARIES WITH SPARK OMC ==="
for name in principia1_manifest principia1_leak_audit principia1_mrmoe_router principia1_compose; do
  "$OMC" < "src/${name}.om" > "bin/${name}"
  chmod +x "bin/${name}"
  echo "  COMPILED bin/${name} ($(wc -c < "bin/${name}") B)"
done

echo "=== 3. UNIFIED 7-STRAND MANIFEST VERIFICATION ==="
./bin/principia1_manifest manifest.tsv

echo "=== 4. ZERO-LEAKAGE SPLIT AUDIT (ALL 7 STRANDS + INJECTED-LEAK NEG CTRL) ==="
for s in s1_rh_grh s2_ns_euler s3_vpvnp s4_yang_mills s5_fmm_qecc_comb s6_cern_lhc s7_om2_sm121; do
  printf "  %s: " "$s"
  ./bin/principia1_leak_audit "corpus/${s}_train.txt" "corpus/${s}_held.txt"
done

# Broken-model negative control: inject 1 real line from train into held -> must exit 12
cp corpus/s4_yang_mills_held.txt out/neg_leak_held.txt
printf "\n" >> out/neg_leak_held.txt
awk 'length($0) >= 32 { print; exit }' corpus/s4_yang_mills_train.txt >> out/neg_leak_held.txt
set +e
./bin/principia1_leak_audit corpus/s4_yang_mills_train.txt out/neg_leak_held.txt
LEAK_RC=$?
set -e
rm -f out/neg_leak_held.txt
echo "  NEG_LEAK_REAL_FILE_RC=$LEAK_RC"
if [ "$LEAK_RC" -ne 12 ]; then
  echo "FAIL: expected leak audit rc=12, got $LEAK_RC"
  exit 1
fi

echo "=== 5. OLLMSP01 / OLLMSP02 BINARY PACK INTEGRITY VERIFICATION ==="
for sp in strands/s1_rh_grh.sp strands/s2_ns_euler.sp strands/merged_rh_ns_orth.sp \
          strands/s1_rh_grh.sp2 strands/s2_ns_euler.sp2 strands/s3_vpvnp.sp2 \
          strands/s4_yang_mills.sp2 strands/s5_fmm_qecc_comb.sp2 \
          strands/s6_cern_lhc.sp2 strands/s7_om2_sm121.sp2; do
  printf "  %s: " "$(basename "$sp")"
  ./bin/principia1_compose "$sp"
done

# Negative control: bad magic binary -> must exit 14
printf "BADMAGIC00000000" > out/bad_pack.sp2
set +e
./bin/principia1_compose out/bad_pack.sp2
BAD_RC=$?
set -e
rm -f out/bad_pack.sp2
echo "  NEG_BAD_MAGIC_RC=$BAD_RC"
if [ "$BAD_RC" -ne 14 ]; then
  echo "FAIL: expected bad magic rc=14, got $BAD_RC"
  exit 1
fi

echo "=== 6. MR-MOE 7-STRAND ROUTER + ZERO-FORGETTING + BCG-TR LYAPUNOV GATE + 3 NEG CONTROLS ==="
./bin/principia1_mrmoe_router verify

set +e
./bin/principia1_mrmoe_router neg-swap
RC_SWAP=$?
./bin/principia1_mrmoe_router neg-leak
RC_LEAK=$?
./bin/principia1_mrmoe_router neg-unmonotone
RC_UNM=$?
set -e
echo "  NEG_CONTROLS: swap_rc=$RC_SWAP leak_rc=$RC_LEAK unmonotone_rc=$RC_UNM"
if [ "$RC_SWAP" -ne 11 ] || [ "$RC_LEAK" -ne 12 ] || [ "$RC_UNM" -ne 13 ]; then
  echo "FAIL: negative controls did not return expected codes 11/12/13"
  exit 1
fi

echo "=== OMEGA_PRINCIPIA_1_GATE: ALL PASS ==="

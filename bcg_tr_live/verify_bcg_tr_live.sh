#!/bin/sh
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# verify_bcg_tr_live.sh -- Standalone verification & tamper-control gate for bcg_tr_live + src/bcg_tr_live_gate.om
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OS="$(uname -s)"
OUT_DIR="${BCG_LIVE_BUILD_DIR:-/tmp/bcg_tr_live_verify}"
mkdir -p "$OUT_DIR"

INSPECTOR="${OMEGA_INSPECTOR:-$(command -v omega-inspector || echo "$HOME/.local/bin/omega-inspector")}"

echo "=== [1/4] Static .om hazard scan (omega-inspector scan --strict) ==="
"$INSPECTOR" scan "$ROOT/src/bcg_tr_live_gate.om" --strict --json

echo "=== [2/4] Compiling pure-OM-2 src/bcg_tr_live_gate.om ($OS) ==="
if [ "$OS" = "Darwin" ]; then
  OMC="${OMC:-$HOME/.local/bin/omc}"
  { printf 'target a64macos\n'; cat "$ROOT/src/bcg_tr_live_gate.om"; } | "$OMC" > "$OUT_DIR/bcg_tr_live_gate"
  chmod +x "$OUT_DIR/bcg_tr_live_gate"
  codesign -s - -f "$OUT_DIR/bcg_tr_live_gate" >/dev/null 2>&1
else
  OMC="${OMC:-$HOME/canon/omega-mv/seed/out/omc}"
  "$OMC" < "$ROOT/src/bcg_tr_live_gate.om" > "$OUT_DIR/bcg_tr_live_gate"
  chmod +x "$OUT_DIR/bcg_tr_live_gate"
fi

echo "=== [3/4] Running positive & 4/4 tamper negative controls ==="
"$OUT_DIR/bcg_tr_live_gate" < "$ROOT/bcg_tr/receipts/live_om2_h2h.tsv"
"$OUT_DIR/bcg_tr_live_gate" < "$ROOT/bcg_tr/receipts/live_lean_h2h.tsv"

set +e
printf 'task_id\tar_compile\tar_pass\tar_energy\tar_ms\tbcg_compile\tbcg_pass\tbcg_energy\tbcg_iters\tbcg_cycles\tbcg_regress\tbcg_ms\nt_reg\t1\t0\t16\t100\t1\t0\t20\t2\t0\t0\t200\n' | "$OUT_DIR/bcg_tr_live_gate"
RC1=$?
printf 'task_id\tar_compile\tar_pass\tar_energy\tar_ms\tbcg_compile\tbcg_pass\tbcg_energy\tbcg_iters\tbcg_cycles\tbcg_regress\tbcg_ms\nt_arw\t1\t1\t0\t100\t1\t0\t16\t2\t0\t0\t200\n' | "$OUT_DIR/bcg_tr_live_gate"
RC2=$?
printf 'task_id\tar_compile\tar_pass\tar_energy\tar_ms\tbcg_compile\tbcg_pass\tbcg_energy\tbcg_iters\tbcg_cycles\tbcg_regress\tbcg_ms\nt_cht\t1\t0\t16\t100\t1\t1\t16\t2\t0\t0\t200\n' | "$OUT_DIR/bcg_tr_live_gate"
RC3=$?
printf 'task_id\tar_compile\tar_pass\tar_energy\tar_ms\tbcg_compile\tbcg_pass\tbcg_energy\tbcg_iters\tbcg_cycles\tbcg_regress\tbcg_ms\n' | "$OUT_DIR/bcg_tr_live_gate"
RC4=$?
set -e

if [ "$RC1" -ne 1 ] || [ "$RC2" -ne 1 ] || [ "$RC3" -ne 1 ] || [ "$RC4" -ne 2 ]; then
  echo "FAIL: tamper negative controls unexpected exit codes (rc1=$RC1 rc2=$RC2 rc3=$RC3 rc4=$RC4)" >&2
  exit 1
fi
echo "TAMPER_NEG_CTRLS: PASS (4/4 caught: lyap_reg=1 ar_win=1 cheat_pass=1 empty=2)"

echo "=== [4/4] Verifying SHA-256 manifests ==="
(cd "$ROOT" && shasum -a 256 -c docs/evidence/SHA256SUMS_bcg_tr_live.txt)
(cd "$ROOT/bcg_tr" && shasum -a 256 -c SHA256SUMS.txt)

echo "BCG_TR_LIVE_VERIFY: PASS"

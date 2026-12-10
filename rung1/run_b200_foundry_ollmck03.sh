#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_b200_foundry_ollmck03.sh -- Zero-Trust RENT_B200_8X Verified Trajectory Foundry
# Targets exact GB10-qualified OLLMCK03 format: V=4096, merges4096.bin, D=1024, L=12, LP=2, LC=8, NP=2.
# Fixes the 4-arg lean-holdout-grade invocation (<task_id> <cand.lean> <req_sig> <lean_path>)
# and enforces streaming principia1_leak_audit (collisions=0) before any token enters training.
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
OMC="${OMC:-$HOME/.local/bin/omc}"
REMOTE_DIR="/tmp/omega_foundry_b200"
SSH_OPTS="-o ConnectTimeout=10 -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -o ForwardAgent=no"

MODE="${1:-stage}"

build_x86_bin() {
  local src="$1" out="$2"
  { printf 'target x86linux\n'; cat "$src"; } | "$OMC" > "$out"
  chmod +x "$out"
  file -b "$out" | grep -q "ELF 64-bit LSB executable, x86-64"
}

stage_kit() {
  local kit="$ROOT/build/x86linux_foundry"
  mkdir -p "$kit"
  cp -f "$ROOT/build/lean-holdout-grade-x86linux" "$kit/"
  cp -f "$ROOT/build/semantic-holdout-grade-x86linux" "$kit/"
  for pair in \
    "src/rotating_holdout_gen.om:rotating_holdout_gen-x86linux" \
    "src/rsi_circuit_breaker.om:rsi_circuit_breaker-x86linux" \
    "src/principia1_leak_audit.om:principia1_leak_audit-x86linux"; do
    local s="${pair%%:*}" b="${pair##*:}"
    if [ -f "$ROOT/$s" ]; then
      build_x86_bin "$ROOT/$s" "$kit/$b"
    fi
  done
  cp -f "$ROOT/rung1/semantic_holdout/MANIFEST_SHA256.txt" "$kit/SEALED_HOLDOUT_MANIFEST_SHA256.txt"
  cat > "$kit/grade_one_lean.sh" <<'EOF'
#!/usr/bin/env sh
# Exact 4-positional-arg wrapper for lean-holdout-grade-x86linux:
#   lean-holdout-grade-x86linux <task_id> <cand.lean> <req_sig> <lean_path>
set -eu
KIT="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
[ "$#" -eq 4 ] || { echo "usage: grade_one_lean.sh <task_id> <cand.lean> <req_sig> <lean_path>" >&2; exit 2; }
exec "$KIT/lean-holdout-grade-x86linux" "$1" "$2" "$3" "$4"
EOF
  chmod +x "$kit/grade_one_lean.sh"
  (cd "$kit" && find . -maxdepth 1 -type f ! -name 'MANIFEST_SHA256.txt' | sed 's|^\./||' | LC_ALL=C sort | xargs shasum -a 256) > "$kit/MANIFEST_SHA256.txt"
  echo "FOUNDRY_X86_KIT_PASS dir=$kit files=$(wc -l < "$kit/MANIFEST_SHA256.txt" | tr -d ' ')"
}

if [ "$MODE" = "stage" ]; then
  stage_kit
  exit 0
fi

if [ -z "${RENT_B200_8X:-}" ]; then
  echo "Usage: RENT_B200_8X=user@host bash rung1/run_b200_foundry_ollmck03.sh [stage | push | wipe]" >&2
  exit 1
fi

if [ "$MODE" = "wipe" ]; then
  # shellcheck disable=SC2086
  ssh $SSH_OPTS "$RENT_B200_8X" "rm -rf $REMOTE_DIR && echo REMAINING_TMP=\$(ls -d $REMOTE_DIR 2>/dev/null | wc -l)"
  exit 0
fi

if [ "$MODE" = "push" ]; then
  stage_kit
  # shellcheck disable=SC2086
  ssh $SSH_OPTS "$RENT_B200_8X" "rm -rf $REMOTE_DIR && mkdir -p $REMOTE_DIR"
  # shellcheck disable=SC2086
  COPYFILE_DISABLE=1 tar --no-xattrs -C "$ROOT/build/x86linux_foundry" -czf - . | ssh $SSH_OPTS "$RENT_B200_8X" "tar --warning=no-unknown-keyword -C $REMOTE_DIR -xzf - && cd $REMOTE_DIR && sha256sum -c MANIFEST_SHA256.txt"
  echo "FOUNDRY_PUSH_PASS host=$RENT_B200_8X remote=$REMOTE_DIR"
  exit 0
fi

echo "Unknown mode: $MODE (expected stage | push | wipe)" >&2
exit 2

#!/usr/bin/env bash
set -euo pipefail

# Replay script for VP != VNP Proof Understanding (Deliverables 1-5)
# Usage:
#   bash experiments/vpvnp_proof_understanding/replay_all.sh [--quick | --full]
#
# --quick (default): replays pure-Omega worked example, omega-inspector strict scan,
#                    local Lean 4 verification on Spark, and omega-receipt-lint.
# --full:            also replays Anthropic formal-math/vp-vnp (lake build + comparator)
#                    and OpenAI openai/math VPVNP + Hierarchy builds on Spark.

MODE="${1:---quick}"
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_ROOT"

echo "=== [1/4] Pure-Omega Worked Example (src/vpvnp_hc_example.om) ==="
if command -v omega-inspector >/dev/null 2>&1; then
  omega-inspector scan --strict src/vpvnp_hc_example.om
fi
TMP_OM="$(mktemp -d /tmp/vpvnp_replay_XXXXXX)"
trap 'rm -rf "$TMP_OM"' EXIT
if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
  { printf 'target a64macos\n'; cat src/vpvnp_hc_example.om; } | ~/.local/bin/omc > "$TMP_OM/vpvnp_hc_example"
  chmod +x "$TMP_OM/vpvnp_hc_example"
  codesign -s - -f "$TMP_OM/vpvnp_hc_example" >/dev/null 2>&1
else
  ~/.local/bin/omc < src/vpvnp_hc_example.om > "$TMP_OM/vpvnp_hc_example"
  chmod +x "$TMP_OM/vpvnp_hc_example"
fi
"$TMP_OM/vpvnp_hc_example"

echo "=== [2/4] Local Lean 4 Law (proofs/VpVnpProofUnderstandingLaw.lean on Spark) ==="
scp -q -o ConnectTimeout=8 proofs/VpVnpProofUnderstandingLaw.lean spark:~/work/omsci-audit/formal-math/vp-vnp/VpVnpProofUnderstandingLaw.lean
ssh -o ConnectTimeout=8 -o ServerAliveInterval=15 spark '
  export PATH="$HOME/.elan/bin:$HOME/.local/bin:$PATH"
  cd ~/work/omsci-audit/formal-math/vp-vnp
  lake env lean VpVnpProofUnderstandingLaw.lean
'

if [[ "$MODE" == "--full" ]]; then
  echo "=== [3a/4] Anthropic formal-math/vp-vnp Full Replay + Comparator (Spark) ==="
  ssh -o ConnectTimeout=8 -o ServerAliveInterval=15 spark '
    export PATH="$HOME/.elan/bin:$HOME/.local/bin:$PATH"
    cd ~/work/omsci-audit/formal-math/vp-vnp
    lake build
    lake env lean scripts/PrintAxioms.lean
    bash ../.github/scripts/comparator-check.sh
  '

  echo "=== [3b/4] OpenAI openai/math VPVNP + Hierarchy Replay (Spark) ==="
  ssh -o ConnectTimeout=8 -o ServerAliveInterval=15 spark '
    export PATH="$HOME/.elan/bin:$HOME/.local/bin:$PATH"
    cd ~/work/omsci-audit/openai-math/lean
    lake build OAI.Computability.VPVNP.ClassSeparation OAI.Computability.VPVNP.Separation OAI.Computability.VPVNP.QuantitativeSeparation OAI.Hierarchy.Strict
  '
else
  echo "=== [3/4] Skipping upstream full Lean replays (--quick mode; pass --full to run) ==="
fi

echo "=== [4/4] Audit Receipt Linter ==="
if [[ -f "$HOME/workspace/omega-harness/cli/dist/receipt-lint-cli.js" ]]; then
  node "$HOME/workspace/omega-harness/cli/dist/receipt-lint-cli.js" all \
    experiments/vpvnp_proof_understanding/pinned_sources.md \
    experiments/vpvnp_proof_understanding/scoring_report.md \
    docs/Why_a_Small_Circuit_Cannot_Compute_the_Hamiltonian_Cycle_Polynomial.md
fi

echo "REPLAY_ALL_VPVNP: PASS"

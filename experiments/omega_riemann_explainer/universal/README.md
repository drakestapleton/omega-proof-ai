# Universal Lean 4 Proof Explainer CLI (`omega_proof_explainer.py`)

**What this unlocks for you:** Instead of building a one-off indexing, leakage-audit, and Lean 4 verification harness for every new formal mathematics repository, you drop a single JSON profile into `universal/profiles/` and run one zero-dependency Python 3 CLI (`omega_proof_explainer.py`) across *any* Lean 4 codebase. Think of it like a universal dyno and flight recorder for Lean 4 proof repositories: it maps every theorem into disjoint mathematical branches with cryptographic SHA-256 manifests, guarantees zero train/held-out token leakage before training, and compiles reconstructed proof steps inside the real `lake env lean` kernel while blocking target shortcuts, placeholders, and non-standard axioms.

---

## Live 3-Repository Verification Summary (Spark)

All three repositories below were indexed and live-verified on Spark against their pinned commits and Lean 4 toolchains (`6,606` `.lean` files and `103,949` indexed declarations total):

| Repository Profile | Pinned Git Commit | Lean Toolchain | `.lean` Files | Declarations (`Train / Held-out`) | Positive Kernel Reconstruction (`lake env lean`) | Axioms | Broken-Model Negative Control |
|---|---|---|---:|---:|---|---|---|
| `grh_lean` (`lsernau/grh-lean`, `src`) | `72fead102f663d5c7a407964a13dc0cf9d977207` | `leanprover/lean4:v4.35.0` | `803` | `23,280` (`23,191 / 89`) | **PASS** (`reconstructed_LFunction_ne_zero_of_primeRemainder_le`, `13.543s`) | `[propext, Classical.choice, Quot.sound]` | **REJECTED** (static denylist blocked shortcut `New.LFunction_ne_zero_of_primeRemainder_le`) |
| `navier_stokes` (`NavierStokesAndEuler`) | `f9e8bc5b38b6e212696e8a30e3e91517af887bbd` | `leanprover/lean4:v4.34.0-rc2` | `2,657` | `51,107` (`51,057 / 50`) | **PASS** (`reconstructed_exists_lattice_near`, `4.335s`) | `[propext, Classical.choice, Quot.sound]` | **REJECTED** (live Lean 4 kernel rejected fixed `n = 0` tactic failure) |
| `vpvnp_oai` (`openai-math/lean`, `OAI/Computability/VPVNP`) | `231fff3d84657fd4e36282e32c099d048bbe6b68` | `leanprover/lean4:v4.34.1` | `3,146` | `29,562` (`29,534 / 28`) | **PASS** (`reconstructed_bitWordFinEquiv_add_val`, `39.540s`) | `[propext, Classical.choice, Quot.sound]` | **REJECTED** (live Lean 4 kernel rejected invalid `rfl` tactic) |

### Deterministic Index Manifests & Split Audit Receipts

| Repository | `files_manifest_sha256` | `declarations_manifest_sha256` | Held-out Branch | Demo Receipt |
|---|---|---|---|---|
| `grh_lean` | `2a27e86d0d32b4f329af4d5fdf2f5eed3a74e0cffd64ca41a7c922764d60790d` | `5fe0f95013a318f0e714d73259331800e0f74f2fea9758cc06ca707789124c9c` | `H_analytic_exclusion` (`89` decls) | `demo_runs/grh_lean_demo.json` |
| `navier_stokes` | `1ab0cbf1bd628c22be627c3a1783e35272a1eddcd6ca23a85d298774ceebd951` | `4ec211841016f000ad170f3e9495009d8c8467026e5431758337276297532b24` | `H_comparator_and_final_blowup` (`50` decls) | `demo_runs/navier_stokes_demo.json` |
| `vpvnp_oai` | `9d8d671c207bbf59e6fbd868d9e46975c2a333cea29215e67f2b770ab69c4ad5` | `c83643df7bef6c640f2c2e6ce138480a43ad6b81d93b6edfe23810d36f2832ef` | `H_class_separation` (`28` decls) | `demo_runs/vpvnp_oai_demo.json` |

- **GRH Train/Held-out Leakage Audit (`demo_runs/grh_lean_audit.json`):** `PASS` (`68` train vs `20` held-out tasks, `0` branch overlap, `0` ID overlap, `0` forbidden held-out token leaks).

---

## CLI Usage

`omega_proof_explainer.py` uses only the Python 3 standard library (`argparse`, `hashlib`, `json`, `re`, `subprocess`, `tempfile`, `pathlib`).

### 1. Index any Lean 4 repository

```bash
python3 universal/omega_proof_explainer.py index \
  --profile universal/profiles/grh_lean.json \
  --out universal/demo_runs/grh_lean_index.json
```

### 2. Audit train vs held-out splits for zero leakage

```bash
python3 universal/omega_proof_explainer.py audit \
  --profile universal/profiles/grh_lean.json \
  --train dataset/train.jsonl \
  --heldout dataset/heldout_eval.jsonl \
  --out universal/demo_runs/grh_lean_audit.json
```

### 3. Live Lean 4 kernel verification (with broken-model negative control)

```bash
python3 universal/omega_proof_explainer.py verify-lean \
  --profile universal/profiles/grh_lean.json \
  --task universal/demo_runs/fixtures/grh_task.json \
  --candidate universal/demo_runs/fixtures/grh_candidate_pass.lean \
  --negative-control universal/demo_runs/fixtures/grh_candidate_broken.lean
```

---

## One-Command Replay (All 3 Live Repos on Spark)

From the `experiments/omega_riemann_explainer` directory:

```bash
# Local split leakage audit on GRH train/held-out JSONLs
python3 universal/omega_proof_explainer.py audit \
  --profile universal/profiles/grh_lean.json \
  --train dataset/train.jsonl \
  --heldout dataset/heldout_eval.jsonl

# Live 3-repo index + Lean 4 kernel verification + negative controls on Spark
for pair in \
  "grh_lean:grh" \
  "navier_stokes:ns" \
  "vpvnp_oai:vpvnp"; do
  repo="${pair%%:*}"; pfx="${pair##*:}"
  python3 universal/omega_proof_explainer.py index \
    --profile "universal/profiles/${repo}.json"
  python3 universal/omega_proof_explainer.py verify-lean \
    --profile "universal/profiles/${repo}.json" \
    --task "universal/demo_runs/fixtures/${pfx}_task.json" \
    --candidate "universal/demo_runs/fixtures/${pfx}_candidate_pass.lean" \
    --negative-control "universal/demo_runs/fixtures/${pfx}_candidate_broken.lean"
done
```

---

## Directory Layout

- `universal/omega_proof_explainer.py` — Zero-dependency Python 3 CLI (`index`, `audit`, `verify-lean`).
- `universal/profiles/grh_lean.json` — Profile for `lsernau/grh-lean` (`v4.35.0`).
- `universal/profiles/navier_stokes.json` — Profile for `NavierStokesAndEuler` (`v4.34.0-rc2`).
- `universal/profiles/vpvnp_oai.json` — Profile for `openai-math/lean` `OAI/Computability/VPVNP` (`v4.34.1`).
- `universal/demo_runs/grh_lean_demo.json`, `navier_stokes_demo.json`, `vpvnp_oai_demo.json` — Live Spark measured receipts.
- `universal/demo_runs/grh_lean_audit.json` — Zero-leakage split audit receipt.
- `universal/demo_runs/fixtures/` — Reproducible positive and broken-model `.lean` fixtures + task JSONs for all 3 repos.

---

## Lean 4 Audit Metadata (2026-11-28 Standards)

```yaml
sorry_count: 0
native_decide_count: 0
axioms: [propext, Classical.choice, Quot.sound]
broken_model_controls: ["grh_candidate_broken.lean (static_denylist blocked New.LFunction_ne_zero_of_primeRemainder_le)", "ns_candidate_broken.lean (Lean 4.34.0-rc2 kernel rejected invalid fixed-origin lattice tactic)", "vpvnp_candidate_broken.lean (Lean 4.34.1 kernel rejected invalid rfl tactic)"]
```

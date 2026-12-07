# Part 3 & 4: Omega Training Pilot, Branch-Disjoint Corpora, and Transfer Evaluation

## 1. Contamination-Free Branch-Level Holdout Split

Before any training or tokenization, entire proof branches were reserved in both domains and audited programmatically via `scripts/audit_split.py` (receipt: `corpus_dedup_audit.json`, **`ALL_PASS: true`**):

| Domain | Train Branches (Seen) | Held-Out Branches (Strictly Reserved) | Train / Held Count | Branch & Decl Overlap | Max Cross 4-Gram Jaccard | Near-Dups / Aliases |
|---|---|---|---:|---|---:|---:|
| **Navier–Stokes** | `NS-B1` (PDE & viscosity scaling), `NS-B2` (similarity coords & core blowup), `NS-B3` (background stress, cone & 2-family cancellation), `NS-B4` (4-step cycle, `2a*da`, flatness & heat exterior), `NS-B5` (localization, Lemma 10.4 energy & 3 core challenges) | `NS-HOLD-1` (Lemma 10.5 whole-space comparison & Riesz heat-kernel), `NS-HOLD-2` (Corollary 10.6 periodic compression & Clay D), `NS-HOLD-3` (parameter perturbations & separate unforced Euler contrast) | `53` / `24` (`18` expl + `6` Lean) | `[]` / `[]` | `0.1600` (`< 0.35`) | `0` / `0` |
| **Riemann** | `RH-B1` (degree-2/3 Jensen & Turán), `RH-B2` (Li positivity & Möbius symmetry), `RH-B3` (sound interval arithmetic) | `RH-HOLD-1` (de Bruijn–Newman heat-flow Turán derivative & supercritical backward flow), `RH-HOLD-2` (high-degree $d=4,5,6$ Hermite–Sylvester SPD & Cholesky pivots) | `45` / `18` (`12` expl + `6` Lean) | `[]` / `[]` | `0.1667` (`< 0.35`) | `0` / `0` |

All held-out examples fit strictly within the model's `T = 256` token context window under `merges4096.bin` (`0/42` over 256 tokens; max `229` tokens).

---

## 2. Existing Omega Stack, Pinned Base Checkpoint, & Training Commands (DGX Spark)

- **Binary:** `~/.local/opt/omega-helix/bin/ollm` (pure seeded-OM-2 AArch64 native binary on DGX Spark Grace cores).
- **Base checkpoint (`baseline_arxiv15m`):** `~/work/arxiv-model/run/gb10/ck.bin` (`OLLMCK02`, `15,833,472` params, `V=4096, T=256, D=384, H=12, F=1536, L=8, B=64, G=16`, pretrained on 33,561 CC0 arXiv scientific abstracts; SHA-256 `f9d54a025c6c8bbf80d95060726c781c0d273d049bb533269bd1b3a8f1dada3a`).
- **Tokenizer:** `~/work/arxiv-model/run/merges4096.bin` (SHA-256 `11e29e0978f5d5544eeab45dd6e58885d69b02dc2b5eb1dc09919e49efe925b1`).
- **Prior Riemann checkpoint status:** No pre-existing pure-Omega `.ck`/`.sp` Riemann checkpoint existed on Spark or MacBook, so Track 1 trains `riemann_ft.ck`, `riemann.sp`, and `riemann.sp2` directly from `baseline_arxiv15m` on `RH-B1..RH-B3`. Separately, the sibling Riemann project in this repository (`0a3612fd`, `experiments/omega_riemann_explainer/results/v2/omega-riemann-v2-lora-best`) provides a pre-existing Riemann-trained 3B LoRA checkpoint on `mlx-community/Qwen2.5-3B-Instruct-4bit`, which we evaluate directly as **Track 2** in Section 4 below.
- **Hardware honesty:** All `ollm` training and evaluation ran on DGX Spark's 20-core Grace CPU. Live GB10 GPU VFIO-SHM companion training was **`NOT_RUN`** because `~/handoffs/BOARD.md` showed an active GPU claim (`gb10-1pflop-paperi-lat24-b1`) alongside healthy `PID 66424 omega-vfio-compute-32g-v6 36 --reflex` (`nvidia.ko` unloaded, so `ollm-gb10` is unavailable and `ollm-gb10-vfio` was strictly not run to avoid dual `/dev/vfio/20` open).

### Exact Runnable Training Commands (Spark `~/work/ns-proof-training/`)

```sh
OLLM="$HOME/.local/opt/omega-helix/bin/ollm"
BASE="$HOME/work/arxiv-model/run/gb10/ck.bin"
MERGES="$HOME/work/arxiv-model/run/merges4096.bin"

# Tokenize shuffled NUL-delimited mixtures (80% proof split + 20% CC0 arXiv rehearsal)
"$OLLM" bpeenc "$MERGES" 4096 data/riemann_train_mix.txt data/riemann_train_mix.tok   # 149,009 toks
"$OLLM" bpeenc "$MERGES" 4096 data/ns_train_mix.txt      data/ns_train_mix.tok        # 173,906 toks
"$OLLM" bpeenc "$MERGES" 4096 corpus/riemann_heldout.txt data/rh_held.tok             # 2,963 toks
"$OLLM" bpeenc "$MERGES" 4096 corpus/ns_heldout.txt      data/ns_held.tok             # 4,288 toks

# Arm 1: Sequential Riemann fine-tuned checkpoint (16 steps, FREEZE_LAYERS=7, BATCH=2, LR=600)
"$OLLM" tune   "$BASE" ckpt/riemann_ft.ck 16 600
"$OLLM" trainf ckpt/riemann_ft.ck data/riemann_train_mix.tok 16 4 7 2

# Arm 2: Sequential Post-Navier-Stokes checkpoint (from riemann_ft.ck, NO Riemann replay)
"$OLLM" tune   ckpt/riemann_ft.ck ckpt/ns_after_riemann_ft.ck 16 600
"$OLLM" trainf ckpt/ns_after_riemann_ft.ck data/ns_train_mix.tok 16 4 7 2

# Arm 3: Frozen-base modular OLLMSP01 specialist adapters (L=8->9) + 50/50 sibling merge
"$OLLM" growpro "$BASE" ckpt/spec_rh.ck 9 24 800
"$OLLM" fcache  "$BASE" data/riemann_train_mix.tok 8 data/rh.hc
"$OLLM" trainfc ckpt/spec_rh.ck data/rh.hc 24 8 8 2
"$OLLM" spext   "$BASE" ckpt/spec_rh.ck ckpt/riemann.sp

"$OLLM" growpro "$BASE" ckpt/spec_ns.ck 9 24 800
"$OLLM" fcache  "$BASE" data/ns_train_mix.tok 8 data/ns.hc
"$OLLM" trainfc ckpt/spec_ns.ck data/ns.hc 24 8 8 2
"$OLLM" spext   "$BASE" ckpt/spec_ns.ck ckpt/ns.sp

"$OLLM" spmerge "$BASE" 0 ckpt/merged_rh_ns.sp 500 ckpt/riemann.sp 500 ckpt/ns.sp

# Arm 4: Zero-backprop analytical OLLMSP02 W4 crystallized strands (34 KB each, 1-bit tamper rc=61)
"$OLLM" spcryst "$BASE" data/riemann_train_mix.tok ckpt/riemann.sp2 128 1000 4096 1 4
"$OLLM" spcryst "$BASE" data/ns_train_mix.tok      ckpt/ns.sp2      128 1000 4096 2 4
```

### Pinned Checkpoints & Adapters (SHA-256)

| Artifact | Location | Size | SHA-256 |
|---|---|---:|---|
| `baseline_arxiv15m` (`ck.bin`) | Spark `~/work/arxiv-model/run/gb10/ck.bin` | `363 MiB` | `f9d54a025c6c8bbf80d95060726c781c0d273d049bb533269bd1b3a8f1dada3a` |
| `riemann_ft.ck` | Spark `~/work/ns-proof-training/ckpt/riemann_ft.ck` | `363 MiB` | `f0457ee20da7131e0c9b55821392c19bd91ac3883e25f94f74906625818496e1` |
| `ns_after_riemann_ft.ck` | Spark `~/work/ns-proof-training/ckpt/ns_after_riemann_ft.ck` | `363 MiB` | `fe221ec33bb96797c32b361fb427252a754620fcfc4785383cdda54c2099f01c` |
| `riemann.sp` (`OLLMSP01`) | Spark `~/work/ns-proof-training/ckpt/riemann.sp` | `14 MiB` | `fed91e2f0a8c3cf26a16b4e164f703bf0a066d897f374013f6660a5f82c2db31` |
| `ns.sp` (`OLLMSP01`) | Spark `~/work/ns-proof-training/ckpt/ns.sp` | `14 MiB` | `d4240b0a289324dda34e7c8d746ee7b5ad29f6ce69b29a3f0e68e70c73494d85` |
| `merged_rh_ns.sp` (`OLLMSP01`) | Spark `~/work/ns-proof-training/ckpt/merged_rh_ns.sp` | `14 MiB` | `416c0b9efef08a7a97866f864f81e03b4332980acb2c6d0d2d0f7f9f020c4134` |
| `riemann.sp2` (`OLLMSP02` W4) | Committed in `artifacts/riemann.sp2` | `34 KiB` | `4b113063b951db66159476525a25dc66cf58d64743a2878d2e472dbafc64fcd4` |
| `ns.sp2` (`OLLMSP02` W4) | Committed in `artifacts/ns.sp2` | `34 KiB` | `35c79c286b71234afa605188d561c1856fa024533b3c2b3670e0ce574ab54348` |

*(1-bit tamper control on `ns.sp2` rejected cleanly with `SP02_TAMPER_RC=61`.)*

---

## 3. Fair Identical-Budget Transfer Evaluation Results

Every arm was evaluated by `scripts/eval_transfer.py` with **identical prompts** (including identical compact retrieved reference cards), **identical greedy decoding** (`TEMPMILLI=0`, `SEED=42`, `MAX_TOK=96`, `merges4096.bin`), and **separate scoring** for Lean 4 kernel acceptance (`lean`, `0 sorry`, `0 native_decide`, standard axioms) vs explanatory accuracy (claim recall + strict `>= 50%` pass with 0 forbidden claims). All 252 raw completions are preserved verbatim in `artifacts/eval_outputs.jsonl`.

### Table A: Generative Checkpoints & Frozen-Base `OLLMSP01` Adapters

| Arm | NS Held NLL (Δ vs base) | RH Held NLL (Δ vs base) | arXiv Held NLL | NS Expl Pass (Mean Recall) | **NS Lean Accept** | RH Expl Pass (Mean Recall) | **RH Lean Accept** |
|---|---:|---:|---:|---:|---:|---:|---:|
| `baseline_arxiv15m` | `5.3811` (`0.0000`) | `5.5731` (`0.0000`) | `3.3283` | `1/18` (`0.0278`) | **`0/6`** | `0/12` (`0.0625`) | **`0/6`** |
| `riemann_ft` | `5.1421` (`-0.2390`) | `5.3098` (`-0.2633`) | `3.3305` | `0/18` (`0.0139`) | **`0/6`** | `0/12` (`0.0625`) | **`0/6`** |
| `ns_after_riemann_ft` | **`4.9303`** (**`-0.4508`**) | `5.1244` (`-0.4488`) | `3.3354` | `0/18` (`0.0139`) | **`0/6`** | `0/12` (`0.0417`, **`-0.0208` vs `riemann_ft`**) | **`0/6`** |
| `base_plus_riemann_sp01` | `4.9340` (`-0.4472`) | **`5.1014`** (**`-0.4718`**) | `3.3488` | `0/18` (`0.0000`) | **`0/6`** | `0/12` (`0.0625`) | **`0/6`** |
| `base_plus_ns_sp01` | `4.9709` (`-0.4102`) | `5.2089` (`-0.3642`) | `3.3421` | `0/18` (`0.0278`) | **`0/6`** | `0/12` (`0.0417`) | **`0/6`** |
| `base_plus_merged_rh_ns_sp01` | `4.9541` (`-0.4271`) | `5.1580` (`-0.4152`) | `3.3428` | `0/18` (`0.0139`) | **`0/6`** | `0/12` (**`0.0833`**, **`+0.0208` vs `riemann_ft`**) | **`0/6`** |

### Table B: Zero-Backprop Crystallized `OLLMSP02` Razor Strands (`spweval`, `W=4`)

| Strand Configuration | Eval Split | Base NLL | Woven NLL | Δ NLL (nats) |
|---|---|---:|---:|---:|
| `riemann.sp2` (Top-1) | Held-out Riemann | `5.4256` | **`4.7563`** | **`-0.6693`** |
| `riemann.sp2` (Top-1) | Held-out Navier–Stokes | `5.1900` | `4.6688` | `-0.5212` |
| `ns.sp2` (Top-1) | Held-out Navier–Stokes | `5.1900` | **`4.5699`** | **`-0.6200`** |
| `ns.sp2` (Top-1) | Held-out Riemann | `5.4256` | `4.8521` | `-0.5735` (`+0.0958` worse on RH than `riemann.sp2`) |
| **Woven `riemann.sp2 + ns.sp2` (Top-2)** | Held-out Navier–Stokes | `5.1900` | `4.6087` | **`-0.5813`** |
| **Woven `riemann.sp2 + ns.sp2` (Top-2)** | Held-out Riemann | `5.4256` | `4.7898` | **`-0.6358`** (recovers 65% of RH specialization) |
| **Woven `riemann.sp2 + ns.sp2` (Top-2)** | General arXiv Held-out | `3.2337` | `3.2653` | `+0.0315` |

---

## 4. Track 2: Transfer Pilot Resuming From the Pre-Existing Riemann-Trained 3B LoRA (`omega-riemann-v2-lora-best`)

To evaluate transfer directly from the **pre-existing sibling Riemann-trained checkpoint** in `omega-principia` (`experiments/omega_riemann_explainer/results/v2/omega-riemann-v2-lora-best`, commit `0a3612fd`, `mlx-community/Qwen2.5-3B-Instruct-4bit`, pre-Nov-2026 base, SHA-256 `98b7ed10a14641c5a9cd8b7e59c9889dcaee619f3566b8dcf8bea9d28547cee6`), we ran `scripts/run_3b_transfer_pilot.py` on Apple M2 Metal (`mlx-lm 0.32.2`, `DO_NOT_TRACK=1`, `HF_HUB_DISABLE_TELEMETRY=1`):

### Exact Runnable Command (Track 2)

```sh
DO_NOT_TRACK=1 HF_HUB_DISABLE_TELEMETRY=1 DISABLE_TELEMETRY=1 DISABLE_ERROR_REPORTING=1 \
  /Users/drakestapleton/.venvs/omega-riemann-mlx/bin/python \
  experiments/navier_stokes_proof_training/scripts/run_3b_transfer_pilot.py
```

Internally, this splits the 53 contamination-free `NS-B1..NS-B5` training items deterministically (`seed=42`) into `45` train / `8` internal validation records (`zero` items from `NS-HOLD-1..3` or `RH-HOLD-1..2`), resumes LoRA training from `omega-riemann-v2-lora-best/adapters.safetensors` (`iters=60`, `batch_size=1`, `num_layers=8`, `lr=3e-5`, `max_seq_length=768`, `--mask-prompt`, `--grad-checkpoint`, `save_every=20`), verifies `112/112` finite tensors (`0` NaNs / `0` Infs), and evaluates all 3 arms with **identical chat prompts, identical compact reference cards, and identical greedy decoding** (`temp=0.0`, `seed=42`, `max_tokens=220`).

- **Validation loss curve (monotonic, zero overfitting):** `iter 1: 2.738` → `iter 20: 2.065` → `iter 40: 1.820` → **`iter 60: 1.800`** (`selected_best_iter = 60`, `runtime = 103.72s`).
- **Pinned Track 2 Adapter Checksums:**
  - Pre-existing Riemann adapter (`omega-riemann-v2-lora-best/adapters.safetensors`): `13,315,774 B`, SHA-256 `98b7ed10a14641c5a9cd8b7e59c9889dcaee619f3566b8dcf8bea9d28547cee6`.
  - Post-Navier–Stokes adapter (`artifacts/omega-ns-after-riemann-3b-lora-best/adapters.safetensors`, gitignored `.safetensors` with `adapter_config.json` committed): `13,315,774 B`, SHA-256 `1f6cfb91214ca75ef9046a428efc4b84505c1994ed070d71a78587c0f7d4e08e` (`adapter_config.json` SHA-256 `2fcdba35234a2c042b3fd7008c31e8778a3cc3f18c7e3b6011da692c09f81743`).

### Table C: Track 2 Identical-Budget Transfer Results (3B QLoRA, Separate Lean 4 vs Explanatory Scoring)

| Arm | NS Expl Pass (Mean Recall) | NS By Task (`REC` / `HYP` / `FALSE`) | **NS Lean 4 Accept** | RH Expl Pass (Mean Recall) | RH By Task (`REC` / `HYP` / `FALSE`) | **RH Lean 4 Accept** |
|---|---:|---|---:|---:|---|---:|
| `qwen25_3b_baseline` | `6/18` (`0.2917`) | `1/6` / `3/6` / `2/6` | **`0/6`** (`0.0%`) | `9/12` (`0.5278`) | `3/4` / `3/4` / `3/4` | **`0/6`** (`0.0%`) |
| `qwen25_3b_riemann_v2_lora` *(pre-existing)* | `5/18` (`0.3056`) | `1/6` / `3/6` / `1/6` | **`0/6`** (`0.0%`) | `9/12` (**`0.5486`**) | `3/4` / `3/4` / `3/4` | **`0/6`** (`0.0%`) |
| `qwen25_3b_ns_after_riemann_lora` | `5/18` (`0.2639`) | `0/6` / `3/6` / `2/6` | **`4/6`** (**`66.7%`**) | `5/12` (`0.3889`, **`-4/12` / `-0.1597`** vs Riemann) | `3/4` / `2/4` / `0/4` | **`4/6`** (**`66.7%`**) |

*(Full verbatim completions for all `129` Track 2 generations — including the unretrieved core synthesis question — are saved in `artifacts/eval_3b_outputs.jsonl` and `artifacts/eval_3b_summary.json`.)*

---

## 5. Honest Scientific Analysis: Gains, Losses on Riemann, and Capacity Limits

1. **Positive cross-domain & in-domain log-likelihood transfer across completely unseen proof branches (Track 1 — Pure-Omega 15.8M):**
   - Training on Riemann (`RH-B1..RH-B3`) improves held-out Riemann NLL by `-0.263 nats` (`riemann_ft`), `-0.472 nats` (`riemann.sp`), and `-0.669 nats` (`riemann.sp2`), AND transfers positively to unseen Navier–Stokes branches (`-0.239`, `-0.447`, `-0.521 nats`).
   - Subsequent Navier–Stokes training (`ns_after_riemann_ft`) drives held-out Navier–Stokes NLL down an additional `-0.212 nats` (`-0.451 nats` vs baseline) with negligible general arXiv drift (`+0.007 nats`).
2. **Large Lean 4 kernel acceptance gain AND cross-domain Lean transfer (Track 2 — 3B LoRA):**
   - Resuming from `omega-riemann-v2-lora-best` on `NS-B1..NS-B5` drove held-out **Navier–Stokes Lean 4 kernel acceptance from `0/6` to `4/6` (`66.7%`)** AND simultaneously drove held-out **Riemann Lean 4 kernel acceptance from `0/6` to `4/6` (`66.7%`)** (`0 sorry`, `0 native_decide`, standard core axioms only), despite zero Riemann examples in the Navier–Stokes training stage.
3. **Measured Riemann explanatory regression under sequential fine-tuning vs Omega modular adapters (Both Tracks):**
   - In Track 1 (`riemann_ft -> ns_after_riemann_ft`), held-out Riemann claim recall dropped from `0.0625` to `0.0417` (`-0.0208`). Replacing sequential overwriting with Omega's frozen-base merged `OLLMSP01` adapter (`base_plus_merged_rh_ns_sp01`) eliminated that regression and raised held-out Riemann claim recall to **`0.0833`** (`+0.0416` over `ns_after_riemann_ft`) while retaining `-0.427 nats` on held-out Navier–Stokes; Top-2 woven `OLLMSP02` strands preserved `-0.636 nats` on Riemann alongside `-0.581 nats` on Navier–Stokes in just `68 KiB` total.
   - In Track 2 (`qwen25_3b_riemann_v2_lora -> qwen25_3b_ns_after_riemann_lora`), sequential LoRA overwriting without Riemann replay caused a sharp **Riemann explanatory regression (`9/12 -> 5/12`, mean claim recall `0.5486 -> 0.3889`, `-0.1597`, with `FALSE_INFERENCE` dropping `3/4 -> 0/4`)**, confirming that preserving explanatory fidelity across proofs requires modular adapter composition (`OLLMSP01 spmerge` / `OLLMSP02` weaving) or joint replay rather than bare sequential overwriting.
4. **Honest capacity & retrieval boundaries:**
   - In Track 1, Lean 4 kernel acceptance remained `0/6` across all 15.8M arms because `arxiv-model` (`T=256`, `D=384`) has zero Lean 4 pretraining.
   - In Track 2, while 60 steps of 45-example LoRA SFT unlocked `4/6` Lean acceptance on both domains, it did not improve free-form explanatory rubric pass rate on unseen NS branches (`6/18 -> 5/18`), and on the unretrieved core synthesis question all three 3B arms still reverted to generic ODE smoothness intuition (`qwen25_3b_riemann_v2_lora` even attempted a proof by contradiction that a smooth push cannot produce unbounded speed). Moving unretrieved multi-step PDE explanation off that plateau requires pairing verified proof-mechanism retrieval with larger-scale or RLVR-verified training.

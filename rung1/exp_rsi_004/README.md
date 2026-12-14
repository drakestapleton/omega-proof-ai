# EXP-RSI-004 | A local edit that failed the answer test

**2026-12-14, Spark AArch64 CPU. REJECTED. Zero promotions.** The edit won
one additional comparison between operator tokens. It produced zero additional
complete answers on the sixteen previously queried compiler prompts. The
original strand and its byte-for-byte reconstruction have the same SHA-256.
All model runs used local files in network-isolated namespaces. No external
model selected, wrote, evaluated or graded a candidate during the run.
The Spark GPU was quarantined. GPU execution is `NOT_RUN`.

## What ran

1. Native Mind4D verified a copy of the live OM4D02 file. `pick.om` read that
   exact copy, checked its CRC32C and spans, and selected the newest active,
   measured, supported dormant circuit named `conductor:rank1-rowN`. Superseded
   nodes, malformed suffixes and out-of-range rows are ineligible. No match
   or a tie at the newest tick stops the run. Node 977 selected row 1178.
   This is an Omega query over Mind4D data. It has one supported intervention.
2. `trial.om` reuses the pinned Conductor loader and scorer. It requires the
   selected row to match the measured locality mask. It forks the real
   `substrate-lab edit` on an OLLMSP01 W2 row with token IDs 2588 and 287.
   Scale is 9,154,964 millionths, half the earlier 18,309,929 rounded down.
   The edit changed 3,070 bytes. Restoring only the row and checksum in a fresh
   output reproduced all 14,165,040 bytes. Inputs stayed read-only.
3. Full prefixes, a 4,096-way readout and five greedy steps per arm measure
   ADD and MUL. A rival win compares two tokens. The first-token and whole-word
   columns score distinct, stricter outcomes. The eight preservation controls
   retained identical residual bits and top choices. See [the complete
   transcript](results/half.tsv), including each decoded sequence.

| Diagnostic | Before | Edited |
| --- | ---: | ---: |
| ADD rival | 0/8 | 1/8 |
| MUL rival | 8/8 | 8/8 |
| First token | 0/16 | 0/16 |
| Complete operator | 0/16 | 0/16 |

The panel has prior queries. Conductor requires a gain on ADD and overall,
no paired regressions and intact controls. A complete gain on this panel
would return 77 for independent transfer testing. This run returned 76.
There is no path from the diagnostic panel to a production weight write.

## Separate GB156M controls

Loom searched 120 raw recipes and sent six raw and two projected recipes to
the A8 breaker on its existing four-domain probes. A8 rejected all six raw
recipes. Two FORGE projections were admitted. The winning projection had
verification loss delta -0.298095 and worst protected delta -0.036859.
This reproduces the earlier [A9 measurements](results/a9.tsv) on the same
probes. It provides no new independent transfer measurement.

For the raw parallel physics, math and verification recipe at 0.375 each,
the protected biology delta was +0.123249. A8 returned 75 on three of four
passing domains. The replay checks both the [128-byte recipe](results/chord.omar)
and [evaluation](results/chord.tsv) against fresh Loom output and resubmits
them directly to the breaker. Helix ran the same combination via
`sp2_chord_apply` on the first 256 validation positions. [Cross-entropy](results/spchord.txt)
increased from 1,793,683 to 1,828,452 micro-nats per position.
This OLLMSP02 operation adds residuals at inference time. Its measurements
are separate from the persistent OLLMSP01 edit and the projected FORGE recipe.

## Proof and replay

[Policy.evp](Policy.evp) extends native induction and arithmetic with seven
theorems. Under paired no-loss and at least one complete gain, multiplying
the score difference by 100 leaves at least 16 units, the one-percentage-point
floor for sixteen pairs. Pointwise restoration inverts a masked replacement.
The policy also requires retention, restoration and transfer. The OMEV02
kernel checked 47 declarations without axioms. Bazinga `verify-proofs` ran
the same kernel against the pinned root. Changing the slack or the restore
operand is rejected with code 76. These proofs cover the integer policy and
byte mask. Actual logits, file equality and measured deltas require the
executable checks. They confer no production write authority.

Independent [Lean model](Policy.lean) and [axiom report](results/Lean.txt)
cover the paired-score inequality, finite byte arrays and the decision.
The broken assertion that rival progress suffices with no complete gain
is refuted.

```yaml
lean_version: 4.36.0
sorry_count: 0
native_decide_count: 0
axioms: [propext, Quot.sound]
broken_model_controls: 1/1 refuted (REFUTED_AS_EXPECTED)
```

Use a **fresh, private, absolute** OUT on Linux AArch64. The Makefile pins
inputs by SHA-256. Override its tool and checkout paths for your installation.
The public fixture checks need the seeded compiler, inspector, Mind4D,
Conductor sources, Evidentia, Bazinga and bubblewrap. Replaying the measured
runs also needs the owner's private inputs. The public checkout omits those
inputs. Keep the output private.

```sh
sha256sum --quiet -c SHA256SUMS.txt
make check OUT="$(mktemp -d)"
lean -DwarningAsError=true Policy.lean
make replay a8 chord OUT="$(mktemp -d)" MAP=/absolute/path/to/snapshot.om4d2
```

`make check` exercises the selector on a native fixture, changed bytes,
a tie and a short file, and refuses a row outside the intervention.
`make replay` succeeds only when it reproduces the rejection and rollback.
Each model process has a 120-second bound. The trial uses Linux fork and
exec. The standalone selector also ran natively on Apple Silicon, returning
1178 on the snapshot and rejecting a short file with 65.

### Reproduction identifiers

```text
mind4d             6c9d12eb65e4604ed53735acb43b4669ca6f6c5b
conductor          55cd66cc6033da5be82fad4225d461c76a76bad5
loom               5ab461b13932b1a4b104f84e0caf0a0973d691f6
helix              6a214cffd24ca2bfc99b8755773b828e237f11d2
mv                 2480074f284aee7eca41643579ee37df6f1c0664
evidentia          61ed15d6327b2b7d549f6ea6c8b55175175ea467
bazinga            b826fc7bf69a12c3e53ff504594ee650a3872a51
map.sha256         a355d342cfd9468cd302759a0d39925f3a08432aaa2f1de5aebf812f83d82fb9
parent_and_undo    7c2834bb5e83d47bc20ca416b6120fc70e329094cceaad8bd54dbfd4bd6d5341
edit.sha256        37d733b7430a54cb5f6cd170309dc19f00c554707fabd512a54963abd3fbdfaf
OMEV02.root        41eeae1ad759dd4b151b6b978db6006871af23055ad56a21ebffd590586c4f45
trial.om.sha256    a25a0a50d1d66bd7e21d63a03b3159b1a66b71db57bd8ea5b892004051c8975f
omc.linux          6ac2b1e7bd9b37f8800a0199960f9cb8170707d9fc58f51f3f00125a2d070173
pick.elf           7674419e7626637f097c9eb2416018f1c2b1fcd60cf9dd95001450c70ba8cd3a
trial.elf          8af07f626930de5936009d991ad122daf07917ba5940c89c066ae2d83f13ad13
omc.mcp            34d611ca0415eab1728d3234911d90e74af17ba9ab0c581d559f48274d7ca6d3
pick.elf.mcp_pin   043070e724c1c38e58d9c5c6eef412725c82813c3807ec5603cd560419bfd236
trial.elf.mcp_pin  8e334f6ec3f8d19bd0f3582994a96518864fd7982fff04b938018cde7994a295
omc.macos          31e72871859828e19493d7395b9c70ff52e6f318bf1a8739863536d1897e2a72
pick.macho.signed  6e4a13a58f162010ae8950f588dbb11aa78f5a459d34ea541643f534ac4556b5
```

Both Linux compiler pins produced the same trial transcript and candidate.
[SHA256SUMS.txt](SHA256SUMS.txt) covers the public inputs and outputs.

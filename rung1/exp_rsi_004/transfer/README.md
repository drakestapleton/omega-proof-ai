# EXP-RSI-004 transfer on the frozen GB156M checkpoint

**14 December 2026. FAIL. Zero promotions.** Both projections that passed
the original A8 probes increased loss on the screened segment of the proof file.
The primary reduced the overall mean loss by 0.1328% at the reported
precision. The [decision rule](PLAN.md) required at least 1%, strict proof
improvement and no regression on any file. The secondary was diagnostic.

| File | Predictions per arm | No strand | Rank 6 | Rank 7 |
| --- | ---: | ---: | ---: | ---: |
| Compiler | 512 | 2451311 | 2444399 | 2447404 |
| Runtime | 512 | 2263161 | 2255584 | 2260474 |
| Proof | 512 | 4338827 | 4342912 | 4345981 |
| Mathematics | 512 | 3249991 | 3244047 | 3246711 |
| Sum of four means | 2048 | 12303290 | 12286942 | 12300570 |
| Change in parts per million, truncated | | 0 | -1328 | -221 |

Units are integer micro-nats per next-token prediction. Lower is better.
Each mean is rounded before summing. The four files have equal weight.
The [complete results](results/score.tsv) include two restoration arms.
The zero-weight arm reproduced the bit patterns of the baseline loss,
logit digests and sampled probes. After unmounting both strands, each
complete log matched the original byte for byte. The checkpoint kept
the same SHA-256. No model weights or production maps are in this tree.

## From the original probes to this measurement

The [plan](PLAN.md) fixed the candidates, files, overlap test and decision
before these transfer measurements. Loom generated 120 proposals and sent
eight to the pinned Artisan A8 breaker. All six raw recipes were rejected.
The two FORGE projections reproduced the original [A9 ranking](../results/a9.tsv)
and all [eight decisions](results/admissions.tsv). Wall time is omitted
from the latter. Rank 6 combines physics, mathematics and verification.
Rank 7 combines physics and verification. Both start at coefficient 0.375.

[pack.om](pack.om) links the pinned Loom discovery functions in a scratch
build. It regenerates each projected vector. Exactly one of eight powers
of one half reproduced the four binary64 evaluation deltas for each
candidate. Both used the full projected vector. A two-feature OLLMSP02
strand represents this constant offset with a zero feature row and a bias
row. [Identifiers and norms](results/projections.tsv) are from the exporter.
This is a direct construction with no training, no donor and no tuning on
the transfer panel. Helix applied one strand at weight one in each active
arm. This experiment measures an inference residual. The original
[Conductor W2 edit](../README.md) remains a separate failed experiment.

[select.om](select.om) consumed 325243722 tokens from the [available
reference streams](reference.sha256), including repeats. A shared 64-token
hash disqualifies a window, including a collision or a match spanning two
reference streams. Each file's first eligible segment was [256,769).
The [selection](results/pick.tsv) also excludes matches between selected
segments. The reference streams cover available training, validation and
SFT material. The sealed test stayed closed. This screening cannot exclude
undocumented training, shorter overlaps or outside exposure. Loss on four
segments cannot establish compiler correctness or proof completion.

The Spark AArch64 CPU ran [all twenty forwards](results/transfer.txt)
with no devices, network or external models available inside the scoring
processes. A separate Helix zero pack matched each reconstructed zero
pack. Changing a payload bit caused exit 61 before any scoring. The
[score reader](score.om) validates the order, sizes, strand identities,
weights, bit patterns, restoration and score fields. The SHA-256 pin binds
the original measurement. A partial, extended or altered transcript is
ineligible. A model rejection returns 76. Reproducing the rejection is
a successful test run.

## Proof and memory

The native [proof](results/Transfer.evp) adds exact decimal columns for
the three totals, the signed domain comparisons and the integer 1% test.
The final two statements apply the existing restoration and refusal laws.
The OMEV02 kernel verified [289 declarations](results/Transfer.omev2)
with zero declared axioms. Bazinga reran the same verifier on the required
root. A changed carry, the wrong restore operand and a false admission
each failed with 76. These checks cover arithmetic and policy. Actual
floating-point behavior, provenance, masking and file equality depend
on the executable checks. The kernel does not prove model quality.

[Transfer.lean](Transfer.lean) checks the integer bias model, decimal
composition, decision rule, sample count, score sums and both rejections.
[All 19 checks](results/Lean.txt) use only standard axioms. The five
[false controls](refuted.lean.in) cover a tie, sample count, bias, margin
and proof direction.

```yaml
lean_version: 4.36.0
sorry_count: 0
native_decide_count: 0
axioms: [propext, Classical.choice, Quot.sound]
broken_model_controls: 5/5 refuted (REFUTED_AS_EXPECTED)
gpu_verdict: NOT_RUN
```

The [prior A9 discovery](origin.tsv) is row 34 of the public
`omega-mind4d/shards/om4d2_artisan_a0_a10.tsv` shard. The feedback path
matches that row retrospectively. The frozen plan selected the candidates.
The program verifies the prior graph, checkpoint, reference streams and
proof, then adds one [conditional hold and dependency](hold.tsv) to a
private copy. This preserved the earlier row-1178 hold. Reingestion
produced exactly the same bytes. A fresh recall checked the [context](context.txt),
verified the proof again and stopped with zero proposals, model forwards
and promotions. A detached, stale, altered or weakly linked hold fails.
The reader can decline an experiment only. Other contexts need their own
evidence.

## Reproduce on Linux AArch64

Use an empty private absolute output directory for each invocation.
The public checks use the compiler, inspector, Evidentia, Bazinga,
bubblewrap, Lean and the Mind4D CLI. Override paths in the Makefile as
needed. See [identifiers](results/identifiers.txt) for the measured pins.
The optional compatibility target applies [a register-pressure split](compat.patch)
only to a derived build for the earlier compiler. The current exporter
and the compatibility build produced identical candidate and zero packs.

```sh
sha256sum --quiet -c SHA256SUMS.txt
make check theory memory-test OUT="$(mktemp -d)"
```

The following also require the owner's pinned checkpoint, streams,
strands, probes, Loom checkout, Helix binary and local source mirrors.
The replay is a deliberate remeasurement of the same panel. The feedback
and recall targets verify the archived decision without replaying the model.

```sh
make prepare compatibility OUT="$(mktemp -d)" ALT=/path/to/omc-6c562dd1
make replay JOBS=2 OUT="$(mktemp -d)"
private="$(mktemp -d)"
make feedback OUT="$private" MAP=/path/to/verified-snapshot.om4d2
make recall OUT="$(mktemp -d)" MAP="$private/memory.om4d2"
```

# One rank-one W2 edit recovered six operators and failed transfer

On 14 December 2026 the Spark CPU rebuilt a single OLLMSP01 candidate.
The model passed the diagnostic and **failed the transfer screen**.
The run promoted zero weights. The GPU remained unavailable.

| Prompt group | Count | Full operator before | After | First-token gains | Rival gains | Rival losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Design ADD | 8 | 0 | 6 | 6 | 7 | 0 |
| Design MUL | 8 | 0 | 0 | 0 | 0 | 0 |
| Historical reverse ADD | 8 | 0 | 0 | 0 | 4 | 0 |
| Historical reverse MUL | 8 | 0 | 0 | 0 | 0 | 1 |
| Authored ADD | 16 | 0 | 1 | 2 | 6 | 0 |
| Authored MUL | 16 | 0 | 0 | 0 | 0 | 6 |

All eight design controls kept their original residual bits and top
tokens. None of the 16 separate historical controls kept all residual
bits. Fourteen kept their top tokens. Only 51 of 96 other prompts kept
their top tokens. The [decision](results/report.tsv) lists groups 0
through 5 in reverse ADD, reverse MUL, authored ADD, authored MUL, control
and remaining suite order. Word fields for the final two groups are
unused. The design and reverse splits have prior queries. The authored
prompts are a new diagnostic, with related templates and no claim of
statistical independence. The sealed test stayed closed.

## What changed

The [geometry plan](PLAN.md) asks whether a single rank-one matrix is
more expressive here than the [one-row family](../frontier/README.md).
The earlier impossibility finding was specific to row 1178. This matrix
excludes that row and every feature positive on a design control.
Of 1,536 features, 1,167 survived and 207 were active on the design
states. The [measured thresholds](results/dimension.tsv) cover the
first ADD token and a teacher-supplied continuation at token 2588.
They measure feasibility only.

The [construction rule](DESIGN.md) preceded the edit. The [solver](direct.om)
tested 255 nonempty subsets and found 129 feasible under its sufficient
equalities and numerical checks. The largest selected six ADD cases,
mask 231. This is a finite search over that rule. It does not establish
the best possible rank-one matrix. The exact dyadic outer product has
204 nonzero rows and 78,336 nonzero coefficients. Its Frobenius norm
lies strictly between 36.979251 and 36.979252, below the limit of 40.
One masked byte comparison counted 478,030 changed bytes, checksum
included. Reading the file back verified every coefficient. Restoring
the affected words and header checksum reproduced all 14,165,040
parent bytes before any candidate scoring.

The design selects on the old labels. All six [observed successes](results/design.tsv)
began with token 2588 followed by newline 10 in free generation.
The five-token logs show that generation continued after the delimiter.
There is no termination or whole-program claim. The [transfer plan](PANEL.md)
froze this exact artifact before any [transfer scores](results/reverse.tsv).
The separate reader checked full prompt tokenization, the 16 excluded
design cases and absence of duplicate inputs. It scored 160 other
prefixes over the entire vocabulary. No coefficient or threshold changed
after transfer.

On [authored row d_000](results/phrases.tsv), panel index 144, the answer
started with 2588 and 10. On d_020, index 148, it started with 2588
and 115. The extra letter turns the operator into a different word.
Rival wins alone miss both this error and unrelated prediction changes.
A row that is silent on the eight design controls can be active elsewhere.
This experiment measured collateral changes. It does not isolate each
feature's contribution to them.

## Verification and memory

The [native arithmetic receipt](results/Rank.evp) checks strict bounds on
the two integer squared norms, a gain of at least one percentage point
on the diagnostic, the measured retention failures, paired score
conservation, and the existing restoration and refusal laws. Both
Evidentia and Bazinga checked the required [OMEV02 root](context.txt)
with 109 declarations and zero declared axioms. Four false columns
failed with exit 76. The [reader](observe.om) and [proof writer](decision.om)
check the two transcripts and their joint SHA-256. Replay from source
is needed for the model and file claims.

The [integer model](Rank.lean) checks rank-one minors, dyadic bounds,
byte indexing, masked rollback, the measured norm interval and the gate.
The [real model](Geometry.lean) checks outer products, thresholds and
orthogonal projection. The models do not certify floating-point execution
or the neural scorer. [Lean output](results/Lean.txt) and [Mathlib output](results/Geometry.txt)
list all axioms. The [six broken models](refuted.lean.in) were refuted.

```yaml
lean_version: 4.36.0
sorry_count: 0
native_decide_count: 0
axioms: [propext, Classical.choice, Quot.sound]
broken_model_controls: 6/6 refuted (REFUTED_AS_EXPECTED)
gpu_verdict: NOT_RUN
```

A cycle first verifies the original Mind4D selection and the prior
[one-row](../frontier/context.txt) and [FORGE](../transfer/context.txt)
holds. Those prior decisions concern different checkpoints. The
[selector](remember.om) can allow exactly one replay of this diagnostic
or withhold it. The experiment supplied the design and the acceptance
rule. There is no search for arbitrary new tasks. The rejection adds
one [conditional circuit and dependency](hold.tsv) to a private copy.
The reader checks the node, scope, proof, edge type, weight, provenance
and support. Repeating the ingest must produce identical bytes. Later
cycles with that exact copy stop before any model forward. No live
Cortex, production memory, key or weight store is written. No external
model, GPU or network is available to the model processes.

## Reproduce

Use the pinned Linux AArch64 dependencies from the [parent](../Makefile)
and [transfer](../transfer/Makefile). Each invocation needs a new absolute
output directory. Override MV, EV, MIND, CONDUCTOR, LOOM, ALT and MATHLIB
as needed. EV must contain the native arithmetic and induction specs.
See [source](units.sha256), [Linux](arm64.sha256), [earlier Linux](compat.sha256)
and [Mac](results/mac.sha256) digests. The compatibility run checks the
archived decisions and control paths. Only the current Linux build ran
full inference. The Mac tests ran native control paths and the audit.

| Compiler | SHA-256 |
| --- | --- |
| Linux AArch64, 67a26bb1 | `6ac2b1e7bd9b37f8800a0199960f9cb8170707d9fc58f51f3f00125a2d070173` |
| Linux AArch64, 6c562dd1 | `34d611ca0415eab1728d3234911d90e74af17ba9ab0c581d559f48274d7ca6d3` |
| Apple Silicon, a64macos | `31e72871859828e19493d7395b9c70ff52e6f318bf1a8739863536d1897e2a72` |

```sh
sha256sum --quiet -c SHA256SUMS.txt
make check compatibility theory geometry OUT="$(mktemp -d)"
```

With the private parent, checkpoints and the verified graph from the
[prior feedback](../transfer/README.md), use one bounded CPU slot.
Keep the working directories private. The first directory will contain
the rejected candidate, its restoration and the private graph copy.
The second invocation checks whether that memory suppressed the proposal.

```sh
run="$(mktemp -d)"
make cycle OUT="$run" MAP=/path/to/transfer/memory.om4d2
make cycle OUT="$(mktemp -d)" MAP="$run/memory.om4d2"
```

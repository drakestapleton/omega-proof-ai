# Why the next local cycle skips row 1178

**EXP-RSI-004. REJECTED. CPU_ONLY. Zero promotions.** With the
[pinned inputs](context.txt), a change to this W2 row alone cannot produce
a complete ADD answer in the measured linear readout model within L2 radius
40. Every spelling fails on all eight ADD prompts. That is enough to stop
the original gate. A verified negative result now goes into a private Mind4D
copy. The next pass can refuse the same proposal before model evaluation.

The sixteen operator prompts have prior queries. No claim of fresh transfer,
general model impossibility, GB10 execution or an improvement in capability
follows. The eight control prompts are separate. No live graph, model, proof
history or owner key changed. The public files contain no weights or map.

## Evidence from the two planned edits

The [plan](PLAN.md) fixed the two directions at scale 40 after the
[half-scale result](../results/half.tsv). Both ran through the real
Conductor editor with independent checks of all 384 coordinates. Both
returned 76. Reversing just the selected row and the checksum restored
14,165,040 bytes in each case. Network and external models were unavailable
inside the trial process.

| Arm | ADD vs MUL | MUL vs ADD | Total rival | Correct first ID | Complete word | Exact controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unedited | 0/8 | 8/8 | 8/16 | 0/16 | 0/16 | 8/8 |
| [2588 against 287](results/1.tsv) | 7/8 | 5/8 | 12/16 | 1/16 | 0/16 | 8/8 |
| [2588 against newline 10](results/2.tsv) | 6/8 | 7/8 | 13/16 | 1/16 | 0/16 | 8/8 |

Both produced tokens 2588 and 115 on ADD case 5. Those bytes spell
` adds`. The fifth byte continues the identifier. Five greedy tokens per arm
were graded without conditioning. Teacher-forced states in subsequent
diagnostics contribute **zero** answers to the scores.

## How the obstruction was checked

1. For each prefix the zero W2 parent gives residual `h` and nonnegative
   row activation `a`. One row vector `v` yields `h + a v`. For competitor
   `r` and target `t`, set `q = gamma * (W[r] - W[t])` componentwise.
   The final RMS denominator is positive and common to both logits.
   A strict gap `h·q > 40 a ||q||` excludes the target by Cauchy-Schwarz.
   Ties remain open. [First-ID tests](results/0.tsv) alone excluded two
   ADD prefixes and seven MUL prefixes. The printed need is the largest
   measured pairwise displacement lower bound, scaled by 1,000.
2. [A direction-specific diagnostic](results/limits.tsv) bounds the
   intervals consistent with retaining the eight MUL rival wins. The last
   MUL comparison forces scale below 20.125 or 35.042 respectively in the
   padded affine model. Eight and seven ADD first-ID tests remain excluded.
   Forcing the canonical ADD ID gives exactly zero activation followed by
   token 115 on all eight prompts. These observations motivated the next,
   **exploratory** check over alternate spellings.
3. [The tree](results/paths.tsv) enumerates every ID from 0 through 4095
   at every reachable prefix. The original BPE expander and boundary rule
   check the first five bytes. No prefix needs more than five tokens.
   An inactive row can only retain the measured greedy ID. At other
   prefixes, a single strictly separating competitor suffices. The search
   initially allows different vectors at each step. Fourteen strict cuts
   and the inactive states leave one spelling on case 5, IDs
   `32 440 100 10`. No forced prefix is ever graded as a success.
4. One fixed vector has to win both 32 against 440 and, after 32, 440
   against 40. An exploratory search for a nonnegative combination suggested
   the simple weights 1 and 3. The replay uses just these integers. The gap
   lower bound in units of 2^-32 is `-67575715510 + 3 * 221257468952 =
   596196691346`. The upper bound on movement along the combined direction
   is `586395156480`. Even this relaxed comparison fails. The proof depends
   on a **shared** vector at both steps.

`cone.om` truncates measured coordinates to units of 2^-16, expands both
sides by two units and rounds norms upward with an integer square root.
`paths.om` adds the weighted axes before taking the norm. Scalars outside
the implemented ranges abort. The argument models the observed binary64
states as inputs to a real linear readout. Full floating-point error through
the transformer, BPE tables and the mapping from files to measurements are
outside the formal proof.

## Replay and memory

Run from this directory on Linux AArch64 using [the parent dependencies](../README.md).
Pass a fresh private absolute output directory for each invocation.
`CONDUCTOR`, `MIND`, `EV`, `KERNEL`, `STORE` and `ZINGA` accept absolute
paths. Each model process has a 120-second bound.

```sh
sha256sum --quiet -c SHA256SUMS.txt
make check OUT="$(mktemp -d)"
```

The public check consumes the complete pinned trace, checks queue
conservation, verifies all high-word separations and the joint sum, and
regenerates [the native proof](results/Paths.evp). Evidentia and Bazinga
verify the same 63-declaration OMEV02 root with zero declared axioms.
Each of the 15 new arithmetic statements writes a gap high word as a
movement high word plus a strictly positive natural. The last new theorem
applies the existing no-gain rule. Changing the joint slack or permitting a
wordless promotion fails kernel verification with 76. A lost cut, coefficient
change, tie, short input or trailing data returns 65 before proof emission.

[Paths.lean](Paths.lean) checks the integer model. [Projection.lean](Projection.lean)
checks the real inner-product argument. The captured [axiom report](results/Lean.txt)
is from Lean and Mathlib 4.36.0. In that environment run
`lake env lean -DwarningAsError=true` separately on each file. The independent
integer check also ran on Lean 4.34.1. Reversing the strict gap, accepting
a tie and keeping the final MUL win at 35.042 all failed.

```yaml
lean_version: 4.36.0
sorry_count: 0
native_decide_count: 0
axioms: [propext, Classical.choice, Quot.sound]
broken_model_controls: 3/3 refuted (REFUTED_AS_EXPECTED)
gpu_verdict: NOT_RUN
```

The following commands also require the private inputs. The first two are
the pre-edit hold path. Neither mounts the editor. The final command
reproduces the two rejected candidates in separate scratch directories.

```sh
cold="$(mktemp -d)"
make preflight OUT="$cold" MAP=/absolute/path/to/snapshot.om4d2
make recall OUT="$(mktemp -d)" MAP="$cold/memory.om4d2"
make replay OUT="$(mktemp -d)" MAP=/absolute/path/to/snapshot.om4d2
```

The preflight reads the selected row, replays the tree and checks the complete
transcript before adding [one conditional observation and dependency](hold.tsv)
to a copy. Reingestion leaves the slab byte-identical. A later invocation
checks the pinned inputs, proof, selected row, linked observation and proof
root. A missing observation means a cold cache. A malformed match fails
closed. A matching hold returns 76 internally and emits no proposal.
The Make targets report successful reproduction of that refusal. Using a
different checkpoint, intervention, radius, tokenizer or grade requires a
new context and evidence. This cache cannot approve a weight edit.

[Reproduction identifiers](results/identifiers.txt) cover both compiler
pins, the native Mac checks, the private snapshot digests and the measured
artifacts. [The manifest](SHA256SUMS.txt) covers the public files.

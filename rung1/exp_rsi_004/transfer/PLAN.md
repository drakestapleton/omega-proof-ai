# EXP-RSI-004 transfer decision fixed before measuring the candidates

14 December 2026. The two raw identities are GB156M A9 ranks 6 (primary)
and 7 (secondary) in the prior eight-candidate summary. Reproduce their
original blind A8 decisions and realize exactly their projected offsets
as separate private OLLMSP02 binary64 bias strands. Do not backfit a
coefficient, re-sort on transfer or select different candidates. Run the
existing Helix CPU-only spchord path with one mounted strand at weight
1. Use weight zero and unmounted results for restoration, a changed byte
as a negative control. No training, foreign teacher or external inference.

Score four new files separately with 4096-entry BPE and the frozen GB156M
checkpoint. Use the following files in order.

1. Compiler, omega-mv@265c3724a444aeba7fd9e8ae126f7799fa186ebb, gpu/moe/emit_plan_moe.om
2. Runtime, same revision, seed/ng/om4/artisan_breaker.om
3. Proof, same revision, docs/proofs/DatacenterGpuM6M12Law.lean
4. Mathematics, omega-principia@c1adb2a56b4137a9c8d64fa1da12eadefa99d1a1, proofs/TransferWindows.lean

Skip the first 256 tokens in each file. Use the earliest 256-aligned run
with at least 513 tokens that shares no contiguous 64-token substring
with the available Gen3 training and unsealed validation streams, the
listed Gen3 SFT streams, or a previous selection. Discard a matching
window conservatively on hash equality. Stop for a missing segment.
Do not use the sealed test. Two 256-position windows per file, one token
of shared context at the seam. Count 2,048 next-token predictions per arm.
These are out-of-probe measurements, with no claim about undocumented
training or prior use elsewhere.

The primary screen requires at least a 1% relative reduction in total
cross-entropy in integer micro-nats per prediction, strict improvement
on the proof file, no individual file regressions, original A8 admission,
exact unmount, and successful rejection of corrupted strands. The
secondary is diagnostic only. Passing this screen cannot authorize
registration or replace the preregistered held-out and compile/proof
gates. Refuse any dropped domain, control failure or unsupported operation.

---

## Audit note added after the replay on 14 December 2026

The first 2,180 bytes above contain the entire original plan. Their hash
is pinned separately in the Makefile and [memory context](context.txt).
The two Lean files listed in the plan supplied tokens. The following
checks apply to the subsequent [transfer model](Transfer.lean) only.
See [the recorded axiom output](results/Lean.txt) and [the five false
controls](refuted.lean.in).

```yaml
lean_version: 4.36.0
sorry_count: 0
native_decide_count: 0
axioms: [propext, Classical.choice, Quot.sound]
broken_model_controls: 5/5 refuted (REFUTED_AS_EXPECTED)
```

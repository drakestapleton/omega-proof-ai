# EXP-RSI-004 direct W2 construction fixed before editing

14 December 2026 UTC. The prior, conditional holds on a single row and
on the two A9 projections stay in force. The read-only geometry pass
(SHA-256 8191c079a3c7b255520a7e2c43b78973aac02e9d4a29f8a5d42671b83970dffd)
found 207 features active somewhere in the historical task states that
are zero on all eight unrelated prefixes and are outside row 1178.
It found one-sided finite thresholds at all 16 ADD positions. These
observations inform the design. All 16 tasks have prior queries.

Compute one W2 matrix as an outer product. The right vector is Conductor's
unit direction 2588 minus newline weighted by the final gain, truncated
toward zero at 22 fractional bits. Mask the input vector as above. For
each nonempty subset of the eight ADD cases solve a minimum Euclidean
norm equality problem on the unmasked features. Require a zero dot product
on all eight MUL prefixes. For each selected case require a positive
shift of the observed all-vocabulary threshold plus one quarter unit on
the initial prefix. On the prefix extended by ID 2588, require a negative
shift of the corresponding newline threshold plus one quarter unit in
magnitude. The threshold is measured in hidden-state units.

Use two-pass modified Gram-Schmidt on the rows, neutral MUL first,
then selected ADD in ascending order, prefix before successor. Reject
dependent or numerically unresolved systems. Truncate the resulting
left vector toward zero at 20 fractional bits and test again. Demand
absolute MUL drift in this scalar below 0.001, all intended shifts
strictly inside their intervals, left norm at most 40, right norm
at most one. Both squared norm tests use integers. Choose the largest
feasible subset size, breaking ties by lowest left squared norm then
lowest mask. Write at most one candidate. This is a direct solve for
the diagnostic labels, not evidence of generalization.

Re-read and check every weight and the pack checksum, including the
zeroed support. Undo the change with a bounded mask in a fresh file.
Require byte-for-byte restoration, a corrupted nonlocal byte refusal
and a changed row refusal. Run the unmodified full-prefix greedy
Conductor scoring and original control and paired gain rules. Count
only actual free generation. Separately require the precise pair
2588 then newline for each selected case. Repeated identifier or
whitespace tokens cannot substitute for the intended newline. Restore
checks must precede scoring. A diagnostic pass still requires a separate
frozen transfer test and cannot authorize promotion. Report every failure.

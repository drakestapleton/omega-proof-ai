# Frozen cross-check of the rank-one W2 candidate

14 December 2026 UTC. Before running any of these evaluations, pin the
one candidate f507cc34376c55ef2cfa30803cc764d81718555d1838fbd2601caca1e5f4e149.
Do not select on this panel or change this artifact. This test checks
whether the capability transfers and whether collateral effects appear.
Do not use the sealed training test split or any production data.

1. The historical Conductor panel at 55cd66cc6033da5be82fad4225d461c76a76bad5
   has public SHA-256 442534837047fc7d8a923b50f530b4e3d5f655aac8d1dfdec2b1f33296b14d29.
   Use the first 16 REDUCE_ADD rows (probe_pos and probe_neg) for a
   reverse-split check. The next 16 are the old design prompts. Check
   their input IDs then exclude them. Neither split is fresh. Test
   all 16 CONTROL prompts for exact residual-bit and argmax retention.
   Test the other three suites (96 prompts) for first-token preservation.
   Report loss and gain of designated rival comparisons where meaningful.
2. Before using this model on any new prompt, freeze 32 paired diagnostic
   prompts in a separate file. Combine four different requested operations
   in pairs with four different objects. Half are ADD, half MUL. No
   arithmetic result or label is in the question. No chat/model API.
   Check against every historical design input and within the new panel.
   This is an authored generalization diagnostic. It is not sealed.
3. On each set of operator prompts, evaluate both checkpoint arms on
   full prefixes and all 4096 vocabulary entries at each step. Generate
   five tokens greedily unless EOS stops decoding. Score words as in
   Conductor. Report canonical operator IDs followed by newline separately.
   A transfer screen needs at least one more full word on each set,
   no paired word, first-token or rival losses, no loss in either
   operation group, and all 16+96 preservation requirements. Reject for
   any failed control. Keep the original diagnostic scores separate.
   A pass would still require the applicable project gates on a genuine
   sealed test, direct execution and independent proof before promotion.

The scorer reads a verified pack without editor code. A malformed,
reordered, aliased or empty panel is not a valid test. Retain all failures.

# Overlap & Zero-Leakage Audit: Training Branch (Anthropic `Flat K`) vs. Evaluation Branch (OpenAI Nov 23/24 + Riemann/Navier–Stokes)

## 1. Branch Partition & Conceptual Overlap Assessment

| Dimension | Training Branch (Anthropic `Flat K`) | Held-Out Evaluation Branch (OpenAI Nov 23/24) | Shared Classical Background (Explicitly Noted) |
| :--- | :--- | :--- | :--- |
| **Proof Mechanism** | `Flat K` Euclidean simplex hub displacement (`(4/81)k` wire saving) + `Paper.lem_balanced` | Strict shortening of diameter cables `C_{D,m}` → iterated wire saving, RAM replay & diagonalization (`paperPairCompiler`, Cartier operators) | Strassen asymptotic spectrum / wire prices (`IsPrice`) |
| **Target / Intermediate Family** | `Paper.fkl` (`k` blocks of `2^((k-1)l)` vars) → `hc` (`kappa=40`) & `perm` (`kappa=3`, `p != 2`) | Explicit VNP-complete `P n` (`2n` vars, degree `n`) + Nov 24 paths/trees/grids (`VF < VBP < VP < VNP`) | Valiant projection completeness for `HC` (all char) and `Perm` (`char != 2`) |
| **Gate-Counting Model** | `Statement.Computes`: variables `X v` & constants `C a` count as gates; binary `+`, `*` | `Valiant.Project.Computes`: variables & scalars are **free**; binary `+`, `-`, `*` | Nonuniform arbitrary-depth DAGs with arbitrary fan-out reuse |
| **Quantitative Bound & Border Model** | `m^((1/1600^2)*(log2 m)^(1/3))` exact & all-degree `LaurentSeries` border (`Approximates`) | Paper: `exp(Omega((log n)^(5/4)))` (Nov 23) & `exp(c*(log N)^2/(log log N)^2)` (Nov 24) degree-N border; Lean: exact `n^C`/`m^C`, `VF < VBP < VP < VNP`, `2^(c*(log2 n)^(5/4))` for `Pstar` | Superpolynomial lower bounds over every field, characteristic-dependent threshold |

## 2. Corpus Composition
- **Anthropic `Flat K` + worked-graph records (unique):** `97` train, `7` val
- **Repeated domain records (6x):** `97`
- **Arboris base rehearsal records (`helix-mathphys/corpora_v2`, filtered):** `32` (24.8% of train)
- **Total NUL-delimited training records:** `129` (`68490` bytes)

## 3. Automated Forbidden-Term Scan (OpenAI Held-Out Declarations & Concepts)
- **Forbidden terms checked:** `19`
- **Hits in training corpus:** `0` (`{}`)

## 4. Automated Prompt & 8-Gram Leakage Scan vs. `eval_suite.jsonl`

| Eval ID | Branch | Exact Question Match | Question 8-gram Hits | Reference 8-gram Hits | Status |
| :--- | :--- | :---: | ---: | ---: | :--- |
| `VP-1` | `openai_heldout` | `False` | `0` | `0` | **CLEAN** |
| `VP-2` | `anthropic_unseen` | `False` | `0` | `0` | **CLEAN** |
| `VP-3` | `openai_heldout` | `False` | `0` | `0` | **CLEAN** |
| `VP-4` | `general_circuit` | `False` | `0` | `0` | **CLEAN** |
| `VP-5` | `core_explanation` | `False` | `0` | `0` | **CLEAN** |
| `VP-6` | `char2_test` | `False` | `0` | `0` | **CLEAN** |
| `VP-7` | `openai_heldout` | `False` | `0` | `0` | **CLEAN** |
| `VP-8` | `core_explanation` | `False` | `0` | `0` | **CLEAN** |
| `RH-1` | `riemann_heldout` | `False` | `0` | `0` | **CLEAN** |
| `RH-2` | `riemann_heldout` | `False` | `0` | `0` | **CLEAN** |
| `NS-1` | `navier_stokes_heldout` | `False` | `0` | `0` | **CLEAN** |
| `NS-2` | `navier_stokes_heldout` | `False` | `0` | `0` | **CLEAN** |

# F04 finite falsification results

## Standard-library clause-equivalence checker
Executed 2026-10-05.

All monotone 3-clause families on:
- n=3: 2 formulas (2 YES, 0 NO)
- n=4: 16 formulas (15 YES, 1 NO)
- n=5: 1,024 formulas (476 YES, 548 NO)

Total: **1,042 formulas = 493 YES + 549 NO; zero mismatches** between exhaustive Boolean one-in-three satisfiability and exhaustive molecular-count feasibility.

## Arbitrary-atom-set cross-check
A separate SciPy/HiGHS MILP model encoded journal Definition 6 directly with integer decomposition variables, enumerating every nonempty Delta for:
- all formulas on n=3 and n=4;
- the first 150 deterministic n=5 formula families tested, including 23 Boolean-NO formulas.

No mismatch was found and no unintended atom set made a Boolean-NO instance subset atomic.

These computations are falsification/cross-checks. The theorem is the symbolic reduction in F04/THEOREM.md and does not rely on finite testing.

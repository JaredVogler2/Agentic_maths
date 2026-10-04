# PS-L005 reproduction

Baseline reproduced 2026-10-04: Woeginger's (STACS 2018, p. 4:8–4:9) lower-bound family W(m) (m jobs with
p_jj = m − 1, one job with all operations 1): claimed β* = m, C* = ⌈m/2⌉ + m − 1.

| m | claimed C* | CP-SAT C* (optimal; infeasible at C*−1) | DFS oracle (feasible at C*, infeasible at C*−1) | checker | ratio |
|---|---|---|---|---|---|
| 2 | 2 | 2 | yes | pass | 1 |
| 3 | 4 | 4 | yes | pass | 4/3 |
| 4 | 5 | 5 | yes | pass | 5/4 |
| 5 | 7 | 7 | yes | pass | 7/5 |
| 6 | 8 | 8 | yes | pass | 4/3 |
| 7 | 10 | 10 | not run | pass | 10/7 |

W(3) + empty machine (O4): C* = 4, β* = 3, ratio 4/3 (both oracles, checker).
Also reproduced: ρ(3) = 4/3 is consistent with the exhaustive values M(3, B) = ⌊4B/3⌋, B = 1..7 (F03).

Code: `../work/A0_tools/` (`reproduce.py`, `cpsat_solver.py`, `dfs_oracle.py`, `checker.py`, `negative_controls.py`).
Command: `cd ../work/A0_tools && python3 reproduce.py && python3 negative_controls.py` (seconds; needs `ortools`).

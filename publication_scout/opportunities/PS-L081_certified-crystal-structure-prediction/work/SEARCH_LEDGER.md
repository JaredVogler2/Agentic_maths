# PS-L081 search ledger

| id | method | params | status | outcome |
|---|---|---|---|---|
| A1 | exhaustive enumeration, translation-fixed (Sr at origin) | SrTiO3 Z=1, a=3.9, g=4, P1; 2,382,660 allocations | done 0.25 s | optimum -158.4196662083 eV, unique, gap 4.869 eV (F01) |
| A2 | orbit-file audit (union-find int arithmetic) + exact-Fraction witness search | all 246 ipcsp CO*.json | done | 62/246 strict refinements incl. 6 Table-1 settings (F05) |
| A3a | HiGHS MIP, sign-aware McCormick | SrTiO3 Z=1 g=4 P1, 500 s, 1 thread | time limit | primal optimal, dual bound -397 (F03, negative) |
| A3b | HiGHS MIP | SrTiO3 Z=8 g=8 P23 (CO8G195) | optimal 66 s | -1267.3573296668 = 8 E* (F02) |
| A3c | HiGHS MIP | SrTiO3 Z=27 g=6 Pm-3m (CO6G221) | optimal 208 s | -4277.3309876 = 27 E* (F02) |
| A3d | HiGHS MIP | SrTiO3 Z=27 g=6 Pm-3 (CO6G200) | stopped after ~5 min (time budget), no result | Gurobi 53 s published |
| - | not tried | P1 with symmetry breaking / RLT cuts / CP-SAT integerised; new compositions; discretisation gap bounds | - | parked |

| RT | exhaustive orbit DFS (red team, C++, feasibility pruning only) | MgAl2O4_3 G196 g8; MgAl2O4_4 G195 g8; SrTiO3_2 G195 g8; SrTiO3_5 G195 g6 | done, <= 3.6 s each | certified optima; F07 |
| RT | full P1 enumeration, closeness off (control) | SrTiO3 Z=1 g=4 | done 1.5 s | -301.06 eV, F08 |
| FZ | finalizer re-run of compiled dfs2 on red-team exports | MgAl2O4_4, SrTiO3_5 | done 3.4 s, 3.3 s | identical Emin and counts (work/FZ_verify) |

Dead approaches: naive McCormick in P1 (A3a). Compute used: about 0.6 CPU-h.

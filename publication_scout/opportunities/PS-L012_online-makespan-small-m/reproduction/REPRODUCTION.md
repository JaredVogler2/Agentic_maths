# PS-L012 reproduction of baselines (2026-10-04)

Target: published lower bounds 3/2 (m = 2), 5/3 (m = 3) (Faigle–Kern–Turán 1989, exact) and the Faigle–Kern–Turán
1 + 1/sqrt2 ≈ 1.7071 construction for m ≥ 4.

| m | published | reproduced (certified tree) | tree | status |
|---|---|---|---|---|
| 2 | 3/2 (tight) | 3/2 (jobs 2,2,4) | `work/A1_minimax/t_m2.json` | exact match |
| 3 | 5/3 (tight) | 5/3 (jobs 1,1,1,3,3,3,6) | `t_m3.json` | exact match |
| 4 | 1.7071 (FKT), 1.7310 (CvVW), sqrt3 (R–C) | 1.70 (jobs 2×4, 5×4, 10) | `t_m4_17_10.json` | FKT structure reproduced to grid accuracy; 1.7310 NOT reproduced |
| 5 | 1.7071 (FKT), 1.7462 (CvVW) | 1.70 | `t_m5_17_10.json` | FKT structure only |

Command: `bash work/A1_minimax/run_all.sh` (≈ 2 s). Checker output: `work/A1_minimax/check_tree.out`.
Discrepancy note: none (the rational grid cannot reach the irrational FKT value; 99/58 ≈ 1.7069 is not reached
within G ≤ 24 at N = 9, consistent with the 1.7 grid value being the best for these small grids).

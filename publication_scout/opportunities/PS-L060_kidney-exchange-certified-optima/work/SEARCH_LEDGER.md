# PS-L060 search ledger

| date | attack | region / parameters | method | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A0 census | all 432 groups, report "opt" | websocket queries of the S1 results app | 296..371 weighted instances unsolved by every method; 0 unweighted | work/A0_benchmark_data/ |
| 2026-10-03 | A0 LP cells | 5 groups (see F02), reports lpval, lpgap | websocket | published means used for reproduction | work/A0_benchmark_data/lp_cells/ |
| 2026-10-03 | A1 reproduction | (50,.05,3,3,w) (100,.10,4,5,w) (200,.20,5,10,w) (100,.05,6,6,u) (200,.10,3,6,u), all 10 each | PIEF-CYCLE+PIEF-CHAIN HiGHS 1 thread; CF-CYCLE on 3 groups | 50/50 optimal, means match S1; 42/50 LP-certified | work/A1_cf_pief_highs/runs/ |
| 2026-10-03 | A2 baseline | (500,.10,4,8,w) instance 0 | CF+PIEF, HiGHS MIP default, 200 s | primal 6260 only (HiGHS heuristics weak), dual 24024 | work/A2_open_group_attempt/runs/baseline_* |
| 2026-10-03 | A2 dive | (500,.10,4,8,w) instance 0 | LP dive (fix x>=0.9) -> 23830; float RCVF (keeps 127,469/202,404 cols); HiGHS MIP | HiGHS "Optimal" 24000 in 569 s; certified LP bound 24025 -> certified gap 25 | work/A2_open_group_attempt/runs/dive_500_0.10_0* |
| 2026-10-03 | A2 dive | (500,.10,4,8,w) instance 1 | same, 900 s | dive 26571, RCVF keeps 122,637/155,207, HiGHS time limit: primal 26,576, certified LP bound 26,802 (gap 226) | work/A2_open_group_attempt/runs/dive_500_0.10_1* |

Dead / weak approaches: HiGHS MIP without a warm start on |R| = 500 weighted (primal far from bound after 170 s).
Not yet tried: exact re-check of the RCVF step; certified tree (VIPR-style or LP-dual-per-leaf) for the reduced MIP;
PIEF-CYCLE variant on K >= 5; groups with |R| >= 750.

# PS-L038 search ledger

All runs 2026-10-03/04 (UTC), session claude/jolly-faraday-tnc5k0, <= 2 cores. "best" is the exact best achievable
ratio of the best instance seen (goods: alpha, lower is better for us; chores: beta, higher is better).
Target: goods alpha < 39/40 = 0.975; chores beta > 44/43 = 1.02326.

| row | attack | space / parameters | budget | outcome |
|---|---|---|---|---|
| R0 | reproduction | FST goods 9 and chores 9 instances, `verification/mms_exact.py` and `mms_sa.c` (0 s anneal) | < 1 s | 39/40 and 44/43 reproduced by both |
| R1 | A1 soft-max annealing, random start | goods, m = 9, values 0..30, K = 200 and 600, seeds 1-2, 40 s each (~130k evals each) | 160 core-s | best ratio 1 in all 4 runs: no negative example found at all (calibration FAILED: the method cannot find the known 1/40 gap from scratch) |
| R2 | A1 annealing from FST seeds | FST x2 / x3 plus zero-valued extra items, m = 10, 11, goods and chores, K = 400, values <= 90, 90 s each | 450 core-s | see `A1_soft_annealing/runs/` and below |
| R3 | A2 MILP lazy cut generation (HiGHS) | fixed MMS partitions = FST structure (rows / columns / pair-diagonal-quadruple), m = 9, CAP = 3.3 | 900 s wall cap | see below |

Outcomes for R2 and R3 (filled 2026-10-04):
- R2: all five runs ended at the seed's value: goods m=10 x2 78/80, m=10 x3 117/120, m=11 x2 78/80 (all = 39/40);
  chores m=10 x2, m=11 x2 88/86 (= 44/43). 34k-103k evaluations each. No improvement (F03).
- R3: no convergence; delta stuck at its 0.25 box bound after 320 cuts, per-round MILP time up to ~50 s, stopped at about
  6 min wall (F04).

Dead approaches (do not retry as is): generic integer local search on values (R1, R2); big-M disjunctive MILP with
lazy allocation cuts (R3).
Untried: FST-style per-class LP (fix MMS partitions plus which agent blocks each candidate partition, pure LP);
CP-SAT with integer values; n = 4 search around Ezra-Garbuz's 11-item instance (red-team correction 2026-10-04: the
EG instances have only two distinct valuation rows, each held by two agents, so nothing was missing; goods v1 =
(1,17,3,10,1,10,7,7,7,3,18), v2 = (1,14,5,10,1,9,6,7,7,5,19); chores c1 = (19,40,31,37,16,37,25,40,25,31,59),
c2 = (21,45,27,39,15,39,24,45,24,27,54); re-verified 20/21 and 31/30 in `red_team/rt_2026-10-03c/rt_eg4.py`).

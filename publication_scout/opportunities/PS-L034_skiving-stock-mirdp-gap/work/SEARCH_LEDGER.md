# PS-L034 search ledger

Every computational search region, with completeness status. Gap = z_LP - z_IP (exact rationals).
"Exhausted" means every instance in the region was either skipped by the sound bound
gap <= l.b/L - (feasible bin count) <= THR, or evaluated exactly.

| date | script | region | status | result |
|---|---|---|---|---|
| 2026-10-03 | work/search_exhaustive.py 3 16 2 8 1 | all multisets of n in [2,8] item lengths from [1,L-1], L in [3,16] (1,307,361 instances in 98 (L,n) cells; 357,665 needed exact LP; per-cell counts in work/exhaustive_L3-16_n2-8.json) | EXHAUSTED (one implementation; sound skip bound l.b/L - heuristic bins <= 1) | no instance with gap > 1. Max gap <= 1 per cell not recorded. 856 s, 1 core. |
| 2026-10-03 | work/search_local.py 20261003 600 | simulated annealing, L in [12,120], n <= 12, 43,639 exact evaluations | HEURISTIC, not exhaustive | best gap 11/10 (L=64, 12 distinct items, b=1), certified: verification/certificates/sa_L64_gap11over10.json. Below record 1.1795. |

Dead / weak approaches: random-restart annealing from random multisets plateaus at 1.1 within 10 CPU-min; the
Kartak-Ripatti record needs their dominance-cut branch-and-bound or structured constructions (Pesquisa Op. 2019).

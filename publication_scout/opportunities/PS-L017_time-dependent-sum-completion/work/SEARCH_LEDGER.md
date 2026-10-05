# PS-L017 search ledger (§9.2)

All runs 2026-10-04, branch claude/jolly-faraday-q88f9i, at most 2 cores. Exact arithmetic unless stated.

| id | method | what was explored | result | status |
|---|---|---|---|---|
| A1 | exhaustive V-shape enumeration (C, int128) + definition-level Python (brute force, Fractions) | S1 Examples 1-5; 990 random instances (int 2..99, int 2..20, rational /7, near-ties /100 and /1000), N = 4..16, 430 by full brute force | 0 disagreements; all published example data reproduced; Properties 1-3, Thm 1(i), Thm 3(i) hold on all | done (F02) |
| A1-T1 | Monte Carlo over S1 Table 1's sampling model | 2 x 220,000 instances (pools {1..99} and {2..99}), 10^6 resamples per cell | 21/22 cells consistent; n = 12, k = 15 (12.51) has P(mean <= 12.51) = 0 in 10^6 resamples (both pools); n = 16, k = 15: P = 3.4e-3 / 1.3e-4 | done (F03) |
| A2-a | regular family a = (N+1, ..., 2) | N = 5..27 (C), Python re-check N <= 23 | optimum unique up to mirror; period-4 rank pattern R L L R R L L ... for every N | done (F05) |
| A2-b | landscape of S1 Sec. 7 cyclic-shift descent | all V-shapes, flip neighbourhood; insertion and swap neighbourhoods on Examples 1, 4 | non-optimal local optima exist in 297/300 random u99 instances and in every regular instance N >= 6; Example 1: (10,9,8,4,2,3,5,6,7), +1.66 %, local for all cyclic shifts | done (F04) |
| A2-c | hypothesis "period-4 pattern optimal for all instances" | 300 u99 instances | false: 101/300 | FALSIFIED (F07) |
| A2-d | hypothesis "no 3 consecutive ranks on one branch" | u99, u20, logu, geom | false: 12/400 logu instances | FALSIFIED (F07) |
| A2-e | hypothesis PAIR "level-k pair = ranks {2k-1, 2k}" | 4,000 mixed instances | false: 374 of 8,004 optima (cluster instances) | FALSIFIED (F07) |
| A2-f | conjecture P4 "two largest of a_1..a_n at positions 1 and n" | layers 8,004 optima; hunts 4,837 + 2,484 + 5,500 instances (5,325 outside L1's proved range); independent Python 600 instances (583 outside L1) | 0 violations; proved when n - 3 <= c_1 (Lemma L1) | CONJECTURE + partial proof (F06) |
| A2-g | proof attempts for P4 beyond L1 | swap y<->c_2, reversal of M, reversal of (y,M,c_2), moving c_1 / c_2 / y (cyclic shifts) | each move alone gives only a necessary inequality (e.g. A >= (1+c_1)B, A >= B, yA >= c_2B); no contradiction yet | open |

Dead approaches: rank-pattern rules (A2-c/d/e) as exact algorithms. Not tried: DP over branch states, Atsmony-Mosheiov
heuristic (paper unread), signature algorithms of GKP 2006 (unread), Kubale-Ocetkiewicz special case (unread).

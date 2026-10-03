# PS-L041 search ledger

All runs 2026-10-03, branch claude/jolly-faraday-hmxakl (no commit hash: the orchestrator commits). Counts in this
ledger are from the search code; every instance file that supports a claim was recounted by the Python verifiers.

## A1 simulated annealing over profiles (`A1_backtrack_sa/sa.c`)
Move: swap two entries (adjacent with prob. 1/2, else random) in one random person's list. Score = S0 + lambda*S1
(S0 = #stable matchings, S1 = #matchings with exactly one blocking pair). Geometric cooling T0 -> T1 per restart.
Arguments: `sa n seed iters restarts lambda T0 T1 outprefix [init]`.

| n | run (args) | starts | restarts done | best per restart | global best | notes |
|---|---|---|---|---|---|---|
| 4 | 1 200000 3 0.1 2 0.2 | random | 3 | 10,10,10 | 10 | = M(4) |
| 5 | 1 1000000 3 0.1 2 0.2 | random | 3 | 16,16,16 | 16 | = M(5) |
| 6 | 101 5000000 25 0.1 2 0.2 | random | 9 of 25 (stopped for cores) | 44,48x8 | 48 | |
| 6 | 202 5000000 8 0.1 1.5 0.2 | Latin 48 | 8 | 48 x8 | 48 | |
| 6 | 303 5000000 12 0.3 3 0.2 | random | 5 of 12 (stopped) | 48 x5 | 48 | |
| 6 | all 48 instances found have the same stable-matching structure as the A351413 dihedral example (6 stable partners per person, pair multiplicities 5/9/10) | | | | | |
| 7 | 7 200000 1 0.1 2 0.2 | random | 1 | 82 | 82 | first instance above 81 |
| 7 | 701 2000000 10 0.1 2 0.2 | random | 7 of 10 (stopped) | 83,75,74,75,82,78,81 | **83** | F03 |
| 7 | 702 2000000 6 0.1 2 0.2 | random | 6 | 78,82,85,81,82,82 | **85** | F03 (snapshot `runs/n7_b_best_85_snapshot.txt`) |
| 7 | 703 3000000 4 0.1 2 0.2 | random | 4 | 79,81,77,82 | 82 | |
| 8 | 802 1000000 1 0.05 3.0 0.2 | random | 1 | 254 | 254 | below G(8) = 268 |
| 9 | 902 600000 1 0.05 2.0 0.2 | our 388 | 1 | 388 | 388 | no further gain |
| 8 | 801 1500000 1 0.05 1.0 0.2 | G(8) Latin 268 | stopped after ~4 min | no accepted move | 268 | 268 is a strict local max for swap moves at T = 1 |
| 9 | 901 600000 1 0.05 1.0 0.2 | Ong 365 | 1 | 388 | **388** | F04 |
| 11 | 1101 150000 1 0 0.7 0.2 | Ong 1690 | 1 | 1690 | 1690 | no improvement (lambda = 0 for speed: ~300 it/s) |

Speeds (single core): n=6 75k it/s, n=7 16k it/s, n=8 3.6k it/s, n=9 1.5k it/s (lambda > 0), n=11 300 it/s (lambda 0).

## A2 group-invariant exhaustive (`A2_group_symmetric/grp.c`)
Regular simultaneous action, WLOG L[0] = e. Z3, Z4, Z2xZ2, Z5, Z6, S3, Z7 done (F05). Max at n = 6: 48 (S3), 28 (Z6).
Not done: order-8 groups; non-regular actions (Z3 with 2 orbits, Z2 with 3 orbits): too large to enumerate here.

## A3 composition
Not run as a separate attack: the composition bounds of Thurber (A357271) were taken as published; the power-of-2
G(8) instance (268) was rebuilt (reproduction/). Better gluing of small extremal instances was not tried.

## A4 CP-SAT "at least K stable matchings" (`A4_cpsat/`)
v1 (`cpsat_k.py`, matching 0 = identity, lexicographic order): n=3 K=3 SAT, K=4 INFEASIBLE; n=4 K=10 SAT 0.1 s,
K=11 INFEASIBLE 0.6 s; n=5 K=16 SAT 78 s (1 worker).
v2 (`cpsat_k2.py`, M0 = identity, Mz = fixed derangement of each cycle type): n=4 K=11 INFEASIBLE for types (4) and
(2,2); K=10 only with type (2,2); n=5 K=16 type (5) SAT 82 s, type (3,2) UNKNOWN after 300 s.
n=6 K=49 type (2,2,2): see `A4_cpsat/n6k49_222.out` (600 s limit, 1 worker).
Dead end for exact M(6) at this budget: the n=5 K=17 UNSAT proof was not attempted; SAT time already grows ~1000x
from n=4 to n=5.

## Wave 2 (2026-10-03, run claude/jolly-faraday-hmxakl wave 2, follow-up agent)

### A5 rotation-poset counter + annealer (`A5_rotation_poset/rp.c`; build `gcc -O2 -o rp rp.c -lm`)
Counter validated vs brute force on 908 instances (`validate_rp.out`). Annealer: `rp anneal n seed iters restarts T0 T1
out [init]`, swap moves, score = #stable, Metropolis on log(count) (T relative).

| n | start | T0 -> T1 | moves | result | notes |
|---|---|---|---|---|---|
| 7 | random x2 (seed 5) | 0.05/0.02/0.01 -> 0.002 | 200k | 80, 82, 81 | calibration |
| 9 | Ong 365 | 0.005 -> 2e-4 | 400k | 388 | calibration (re-finds F04 value) |
| 9 | Ong 365 | 0.002 -> 2e-4 | 400k | 365 | too cold |
| 11 | Ong 1690 | 0.03 -> 0.002 | ~2 runs, stopped | 1690 | too hot (runs/hotT/) |
| 13 | Ong 7123 | 0.03 -> 0.002 | ~2 runs, stopped | 7123 | too hot (runs/hotT/) |
| 11 | Ong 1690, seed 1111 | 0.005 -> 2e-4 | 2M | 1733 | |
| 11 | Ong 1690, seed 1112 | 0.005 -> 2e-4 | 2M | **1790** | poset = helix H(50;5,6) |
| 13 | Ong 7123, seed 1311 | 0.005 -> 2e-4 | stopped after 3.5 min | 7123 | |
| 13 | helix 8048, seed 1321 | 0.002 -> 2e-4 | 240 s (timeout) | 8048 | |
| 11 | helix 1790, seed 1121 | 0.002 -> 2e-4 | 1.5M | 1790 | |
| 9 | helix 388, seed 921 | 0.003 -> 2e-4 | 1.5M | 388 | |

### A3 composition (`A3_composition/direct_sum.py`)
Direct sums as seeds only: 85+10 = 850 (n=11), 388+2 = 776 (n=11), 85+48 = 4080 (n=13), 388+10 = 3880 (n=13). Not
annealed (superseded by A7).

### A6 structure (`A6_structure/`)
Rotation posets of all record instances (poset_structure.out, levels.out, Hasse via hasse.py); cylinder posets
(cylinder.out); helix posets (helix.out); isomorphism with H(2k^2;k,k+1) (helix_iso.out, helix_iso_summary.out):
Ong 81, our 388, CP-SAT 16s, annealed 1790 are helices; Ong 365/1690 and our 85 are not.

### A7 helix family (`A7_helix_family/`)
helix_build.py / helix_explicit.py: S_k for k = 1..9 (n = 3..19), counts = H(2k^2;k,k+1): 3, 16, 81, 388, 1790, 8048,
35525, 154684, 666498. No repeated couple for k <= 40. helix_general.py: all lags a + b = n, n = 3..16 (node limit
1e5): even n far below published; odd n best at (k, k+1). n = 21 (k = 10) not built as a file (rp MAXN = 20) and
below A357271 anyway.

## Wave 3 (2026-10-03, Daily Discovery run, boundary-defect task) — A8 swap-schedule search (`A8_boundary_defects/`)
Reformulation: instance = swap schedule from M0 = identity (2- or 3-rotations, no repeated couple), canonical lists
(F06 rule); count = DP over "stopped men" (600/600 random schedules agree with rp.c). Annealer `sa.c` / `sa3.c`.

| n | start | mode | runs x moves | best | notes |
|---|---|---|---|---|---|
| 7 | random | 2-rot | 4 x 2M | 85 (3/4) | re-finds F03 |
| 9 | random / helix | 2-rot | 22 x 3-10M / 2 x 3M | 416 (21/22 random) | |
| 9 | random | 2+3-rot (P3 0.1/0.3) | 24 x 10-20M | **420** (16/24) | one 3-cycle |
| 9 | helix, frozen [6,26) / [11,21) | 2-rot | 3 + 2 x 10M | 388 | boundary gadgets: no gain |
| 11 | helix, frozen [8,42) / [17,33) | 2-rot | 3 + 3 x 20M | 1790 | boundary gadgets: no gain |
| 11 | helix | 2-rot | 10 x 30M | 1825 | |
| 11 | random | 2-rot | 15 x 30M + 12 x 60M | **1855** | rugged: 1698-1855 |
| 11 | random / from 1838 / from 1855 | 2+3-rot | 12 + 8 + 6 x 40M | 1854 / 1838 / 1855 | |
| 13 | helix | 2-rot | 10 x 30M | 9836 | |
| 13 | from 9836 / random / from 9936 | 2+3-rot | 3 + 4 + 4 x 40M | **9936** / 9536 / 9936 | |
| 15 | helix, then from 37508 | 2+3-rot (P3 0.05) | 2 x 20M | **37622** | |
Certified in F09 (`verification/check_f09.py`). Not tried: n = 17, even n.

### Wave 3 follow-up (2026-10-03, run v8tfe7 fix-up agent): new-seed annealer runs at n = 11, 13 (`A8_boundary_defects/runs_v8_sched/`)
`sa3` unchanged, P3 = 0.1, T0 = 0.05, T1 = 0.001, one core (taskset), 15 runs, 1097 s in total. Scripts `run.sh`,
`run2.sh`; per-run lines in `RUNS.log`; best schedules `n*_*_seed.s3`.

| n | start | runs x moves | seeds | results | best |
|---|---|---|---|---|---|
| 11 | random | 4 x 30M | 400-403 | 1780, 1712, 1782, 1822 | 1822 |
| 11 | random | 6 x 60M | 440-445 | 1845, 1815, 1780, 1838, 1838, 1854 | 1854 |
| 11 | from 1855 | 2 x 30M | 410-411 | 1855, 1855 | 1855 |
| 13 | from 9936 | 2 x 40M | 420-421 | 9936, 9936 | 9936 |
| 13 | random | 1 x 40M | 430 | 9588 | 9588 |

Outcome: **no improvement**; 1855 (n = 11) and 9936 (n = 13) did not move, and nothing was added to F09. Random
starts at n = 11 stay rugged (1712-1854). Restarts from the records stay on them.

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

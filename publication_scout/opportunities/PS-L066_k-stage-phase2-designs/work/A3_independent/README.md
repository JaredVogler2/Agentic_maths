# A3 — independent second search (blind replication of A1/F02/F03)

Written 2026-10-03 by an independent replicator agent. **Blindness:** the code here was written from the problem
statement only (`README.md`, `STATUS.md`, `deep_dive.md` §1, `findings/F01–F03`). The A1 search code
(`work/A1_exact_bnb/kstage*.c`, `certify.py`, `run_batch.py`) and `verification/*.py` were NOT opened. A1/A2
*result/data files* were read only to pick points (`work/A2_published_check/published_designs.json` for the
published designs, `findings/F03.../corrections_table.md` for the 35 F03 rows) and, after the runs, to compare
(`work/A1_exact_bnb/results_C.jsonl`). Caveat: deep_dive.md §3 summarises A1's pruning rules in prose, which I
read; my bounds L1 (Neyman–Pearson power bound) coincides in idea with A1's P5. Same model family as A1 →
correlated evidence (different code, different bounds L2/L3, different numerics bookkeeping, same conventions).

## Problem conventions (class C, as in F02)
Cumulative N_1 < ... < N_K, stage sizes n_k >= 1; cumulative boundaries with 0 <= R_1 <= n_1,
0 <= R_k − R_{k−1} <= n_k. Stop after look k iff X_k <= R_k; reject H0 iff never stopped.
alpha(design) <= alpha and power >= 1 − beta (both inclusive, exact). EN0 = N_1 + sum_{k>=2} n_k P0(continue after k−1).
Optimal: min EN0 over N_K <= Nmax with Nmax = published N_K + 25 (K = 4, 5; same as A1's `Nmax_searched`),
Nmax = 100 for the K = 3 controls, 80 for Simon K = 2. Minimax: smallest N_K for which an exactly feasible design
exists (every smaller N_K, from N_K = K upward, proved infeasible), then min EN0. Ties are reported as full sets.

## Algorithm (`a3search.c` + `run.py`)
Exhaustive depth-first enumeration over (n_1, R_1, n_2, R_2, ...) with three lower/upper bounds that I derived
for this search (proofs below), followed by an exact decision in Python. It is a pruned enumeration (a
branch-and-bound in the broad sense), not a different paradigm; I did not find an ILP/DP formulation that is
exact and fast enough for K = 5 (the continuation probabilities are products over nested boundaries).

State after look d: the sub-distribution f_p(x) = P_p(not stopped up to look d, X_d = x), p in {p0, p1},
propagated by in-place Bernoulli convolution (incremental in n). Notation: Ntop = Nmax (optimal) or N (minimax,
N_K fixed); TGT = 1 − beta.

- **L1 (power upper bound).** Any completion rejects on a subset A of the running paths; viewed in the space of the
  first Ntop observations, P0(A) <= alpha. On running paths the likelihood ratio is
  (p1/p0)^s ((1−p1)/(1−p0))^(Ntop−s), increasing in the total s at Ntop. The fractional Neyman–Pearson knapsack
  (take s from the top until P0-mass alpha) bounds the power of every completion. Prune if < TGT − 1e-9.
  Non-increasing in R_d (running set shrinks) → break the R loop.
- **L2 (q_min, EN lower bound).** For every later look j >= d the continuation set C_j contains the final
  rejection set, so P1(C_j) >= TGT, and C_j is a subset of the running set. Hence
  P0(C_j) >= q_min := min{P0(A): A ⊆ running set (extended to Ntop), P1(A) >= TGT} (fractional NP, largest s
  first). Therefore EN0 >= en_d + n_{d+1} Q0_d + q_min (N_K − N_{d+1}) >= en_d + Q0_d + q_min (N_req − N_d − 1).
  In the stage-size loop, en + n·Q0 + q·(max(N_req, N + n + rest) − N − n) is non-decreasing in n (Q0 >= q) → break.
- **L3 (N_req).** The NP bound of L1 is non-decreasing in the total sample size; N_req = smallest Ntot with bound
  >= TGT − 1e-9 (binary search; the argument in `a3search.c` comments shows a noisy predicate can only return a
  value <= the exact threshold). N_K >= N_req; in the last stage only n >= N_req − N_{K−1} is evaluated.
- **Incumbent.** `best` = float EN0 of a design that is *robustly* feasible (alpha <= a − 1e-9, power >= TGT + 1e-9,
  hence exactly feasible since float error < 1e-12), or the exact EN0 (+1e-12) of the exactly verified published
  design as seed. Nodes are pruned only when a lower bound exceeds best + 1e-9.
- **Candidates.** Every *weakly* feasible leaf (alpha <= a + 1e-9, power >= TGT − 1e-9) with float EN0 <= best + 1e-9
  is recorded, for **every** last boundary R_K in the weak window (no "smallest R_K only" rule), so the candidate list
  is a superset of all exactly feasible designs with EN0 <= OPT (and of all ties).

## Exactness policy
All accept/reject decisions about designs are made in `exact.py` with **integer lattice-path counts** c_k(x)
(number of 0/1 sequences never stopped up to look k with x responses) and Fractions: P_p = sum_x c(x) p^x (1−p)^(N−x)
with p parsed from its decimal string. Feasibility uses `<=`/`>=` on Fractions; optimum = min exact EN0 over exactly
feasible candidates; ties by exact Fraction equality; comparison with published designs by exact Fraction
comparison. Floats are used only to *generate* candidates and to *prune*, always with a 1e-9 slack in the
conservative direction (estimated float error < 1e-11 for EN0, < 1e-12 for probabilities, N <= 220).
"certified" = C search finished without timeout and exact decision found an exactly feasible optimum.

## Files
- `a3search.c` (gcc -O2 -o a3search a3search.c -lm) — candidate generator.
- `exact.py` — exact evaluator; `run.py` — driver (resumable, appends to `results_A3.jsonl`).
- `points.json` — 50 points: the 35 F03 rows, 8 rows where A1 says the published design is optimal, Chen 1997 (2),
  JCGS S4 example (1), Simon 1989 (4). `points_extra.json` — the 2 remaining A1 rows not covered by A1's own P4
  audit (K = 4) and the 4 K = 5 rows A1 could not certify (attempted with a 2700 s per-call limit; `run_extra.log`).
- `results_A3.jsonl` — one record per point (exact EN0 Fraction, exact alpha/power, full tie set, the range of N_K
  proved infeasible for minimax, candidate counts, published-design comparison, run time).
- `selftest.py` → `selftest.out` — evaluator vs 2^N enumeration (60 random designs), literature values (7),
  negative controls (100 perturbed published designs violating alpha or power, all rejected), unpruned exhaustive
  search vs a3search on 7 small instances x {optimal, minimax} (optimum, minimax N, exact EN, full tie sets incl.
  ties of size 15, 6, 3; 209059 designs enumerated).
- `compare_A1.py` → `comparison_vs_A1.md` — comparison table with `work/A1_exact_bnb/results_C.jsonl`.

## Reproduce
```
gcc -O2 -o a3search a3search.c -lm
python3 selftest.py > selftest.out
python3 run.py points.json results_A3.jsonl 3600
python3 run.py points_extra.json results_A3.jsonl 2700
python3 compare_A1.py > comparison_vs_A1.md
```

## Results (2026-10-03)
52 points certified by A3 and compared with A1 (`comparison_vs_A1.md`): **52/52 agree exactly** (N_K, EN0 as an exact
Fraction, full design/tie set). All 35 F03 published designs are strictly beaten by an exactly feasible class-C
design (exact comparison); 8/8 published-optimal controls and 7/7 K = 2/3 literature designs are returned as the
optimum. 52/52 published designs exactly feasible. Total search time 3709 s on one core (max 717 s, K = 5 p0 = 0.3
optimal). The 4 K = 5 rows A1 did not certify: see `run_extra.log` / `results_A3.jsonl` (status `timeout` if not
finished).

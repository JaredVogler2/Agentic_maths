# PS-L041 uncorrelated recount (brief §9.4 independent replicator, §11 second implementation)

Date: 2026-10-03. Agent: independent replicator (separate session). **No code in `work/`, `verification/` (outside
this folder) or `red_team/` was read.** Inputs read: the instance files' comment headers and data, the
`*_stable_matchings.txt` data files, the F06 FINDING.md claim table/format paragraph, the F01 FINDING.md summary, and
the Ong et al. ranking-table file `literature/oeis_a357271_1_ong2025.txt` (its own header comment defines its format).

## Tools
* Python 3.11.15; clingo 5.8.2 (Python API, `--models=0`, single thread); python-sat 1.9.dev15 with CaDiCaL 1.5.3
  (`cadical153`); pairwise cardinality encoding from `pysat.card`. No other solver involved. 1 core used.

## Format interpretation (independent parser `sm_parse.py`)
`#` lines are comments; first data line is `n`; next `n` lines are men 1..n's preference lists over women, best
first; next `n` lines are women 1..n's lists over men, best first; entries are 1-based (parser asserts every row is a
permutation of 1..n, so 0-based is excluded). Confirmation (`controls.out`, FORMAT rows):

| instance | expected | preference-list reading | rank-vector reading (both sides) | men rank-vector only | women rank-vector only | blocks swapped |
|---|---|---|---|---|---|---|
| helix n=3 | 3 | **3** | 1 | 3 | 1 | 3 |
| helix n=5 | 16 | **16** | 4 | 4 | 5 | 16 |
| helix n=7 | 81 | **81** | 4 | 8 | 7 | 81 |
| F03 n=7 | 85 | **85** | 6 | 5 | 5 | 85 |
| Ong n=7 | 81 | **81** | 3 | 6 | 6 | 81 |

Only the preference-list reading gives the expected counts. Swapping the roles of the two blocks gives the same
count, as it must (the problem is symmetric in the two sides), so the count does not depend on which block is
called "men". The published `*_stable_matchings.txt` lists are read as: line = matching, position i = 1-based woman
matched to man i; under this reading each published list is exactly equal (as a set) to the set clingo enumerates.

Ong et al. baselines: re-converted from the `a,b` ranking tables of the OEIS file by `ong_parse.py`
(row i, column j, "a,b" = man i ranks woman j a-th, woman j ranks man i b-th) into `instances/ong2025_n*_uncorr.txt`.
The result is identical to `reproduction/instances/ong2025_n*.txt` for n = 7, 9, 11, 13, 15.

## Encodings
* (a) `count_clingo.py`: choice rules give exactly one woman per man and one man per woman;
  `mprefers(M,W)` / `wprefers(W,M)` are derived from the partner's rank; constraint `:- mprefers(M,W), wprefers(W,M).`
  All answer sets enumerated (`--models=0`).
* (b) `count_pysat.py`: variables x_mw; exactly-one per man and per woman (pairwise); for every (m,w) the clause
  x_mw ∨ ⋁_{w' >_m w} x_mw' ∨ ⋁_{m' >_w m} x_m'w; enumerate with a blocking clause ¬(x_{1,σ1} ∧ … ∧ x_{n,σn}) per model.
* (c) `count_brute.py`: all n! permutations checked against all n^2 pairs (n ≤ 9 only).
For every instance the clingo set and the PySAT set of matchings are compared as sets (not only counts), and for
n ≤ 9 also the brute-force set.

## Commands
```
python3 ong_parse.py ../../literature/oeis_a357271_1_ong2025.txt   # writes instances/ong2025_n*_uncorr.txt
python3 run_recount.py            # all 17 instances -> recount_results.tsv (append); args select instances
NOLOG=1 python3 controls.py > controls.out    # format checks, hand instances, negative controls, random agreement
```
(`controls.out` was produced before the NOLOG switch; its rows were then removed from the TSV.)

## Results (17 instances checked; `recount_results.tsv`)
| instance | claimed | clingo | time | PySAT | time | brute | sets equal | published list |
|---|---|---|---|---|---|---|---|---|
| F06 helix n=3 | 3 | 3 | 0.00s | 3 | 0.00s | 3 | yes | – |
| F06 helix n=5 | 16 | 16 | 0.00s | 16 | 0.00s | 16 | yes | – |
| F06 helix n=7 | 81 | 81 | 0.01s | 81 | 0.00s | 81 | yes | – |
| F06 helix n=9 | 388 | 388 | 0.03s | 388 | 0.02s | 388 | yes | – |
| F03 n=7 (`instance_n7_85`) | 85 | **85** | 0.01s | **85** | 0.00s | 85 | yes | 85 rows, identical set |
| F03 n=7 superseded | 83 | 83 | 0.01s | 83 | 0.00s | 83 | yes | 83 rows, identical set |
| F04 n=9 | 388 | **388** | 0.03s | **388** | 0.02s | 388 | yes | 388 rows, identical set |
| F06 helix n=11 | 1790 | **1790** | 0.15s | **1790** | 0.14s | – | yes | 1790 rows, identical set |
| F06 helix n=13 | 8048 | **8048** | 0.77s | **8048** | 0.87s | – | yes | 8048 rows, identical set |
| F06 helix n=15 | 35525 | **35525** | 4.13s | **35525** | 6.10s | – | yes | – |
| F06 helix n=17 | 154684 | 154684 | 21.3s | 154684 | 30.2s | – | yes | – |
| F06 helix n=19 | 666498 | **666498** | 102.9s | **666498** | 217.3s | – | yes | – |
| Ong 2025 n=7 | 81 | 81 | 0.01s | 81 | 0.01s | 81 | yes | – |
| Ong 2025 n=9 | 365 | 365 | 0.03s | 365 | 0.02s | 365 | yes | – |
| Ong 2025 n=11 | 1690 | 1690 | 0.14s | 1690 | 0.14s | – | yes | – |
| Ong 2025 n=13 | 7123 | 7123 | 0.70s | 7123 | 0.78s | – | yes | – |
| Ong 2025 n=15 | 27059 | 27059 | 3.09s | 27059 | 4.44s | – | yes | – |

(Times are one run on a shared container; brute-force times not recorded. n=9 brute rows came from a second run with the brute limit raised to 9.)

## Controls (`controls.out`)
* Hand instances: n=3 identical lists → 1 (hand-derived, unique); n=3 cyclic Latin → 3 (hand-derived for the three
  diagonal matchings, the other three ruled out by brute force); n=2 textbook → 2. All three counters agree.
* Negative controls, 6 random single-list transpositions per instance (15 instances, n ≤ 15, 90 perturbations):
  the count changed in 88/90 cases (unchanged: helix n=3 M3 swap(2,3); Ong n=15 W10 swap(15,14), a swap of two
  last-ranked entries). Deterministic swap of man 1's top two entries: changed for 13/15 instances (unchanged for
  Ong n=7 and Ong n=13). So the counters respond to the data, and the claimed counts belong to these exact files.
  Incidentally, none of the 105 perturbed counts was above the original. This is an observation about 105 moves,
  not a local-optimality proof.
* 60 random instances (n = 3..7): clingo == PySAT == brute force on all 60.

## Verdict
All claimed counts are reproduced exactly by two third-party solver pipelines written from the definition alone:
85 (F03, n=7), 388 (F04, n=9), 1790 / 8048 / 35525 (F06, n=11/13/15), and also 154684 (n=17) and 666498 (n=19).
For n = 7, 9, 11, 13 the enumerated matching sets also equal the published lists. The Ong et al. baselines
(81, 365, 1690, 7123, 27059) reproduce from an independent re-conversion of the OEIS ranking tables.
Status: REPLICATED (counts). This checks only the counts. It does not check novelty or the poset-isomorphism claim.

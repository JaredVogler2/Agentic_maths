# F04 Five of the eight published five-stage "minimax" designs are beaten by the paper's own four-stage minimax designs

Opportunity: PS-L066 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
In Chen et al. (2026, JCGS 35(3):1291–1304), supplementary Table S2 (five-stage designs, p1 − p0 = 0.15,
alpha = beta = 0.1), the minimax designs at p0 = 0.3, 0.4, 0.5, 0.7 and 0.8 are not minimax in the paper's own
five-stage class: the four-stage minimax design that the same paper lists in Table S1 for the same (p0, p1, alpha,
beta), turned into a five-stage design by one vacuous look (a look whose cumulative boundary equals the previous one,
so it can never stop the trial; Table S2 itself contains such looks, e.g. 0/13, 0/21, 1/22, 2/32, 3/38), is feasible
and has smaller maximum sample size or the same maximum and smaller EN0. Exact values (EN0 = expected sample size
under p0; all alpha/power constraints hold exactly):

| p0 | published five-stage minimax | N | EN0 | embedded four-stage minimax (Table S1) | N | EN0 |
|---|---|---|---|---|---|---|
| 0.3 | 9/34, 14/48, 17/54, 20/61, 25/69 | 69 | 48.9994 | 8/32, 8/33, 12/42, 18/56, 25/69 | 69 | 48.9154 |
| 0.4 | 13/36, 20/50, 26/63, 29/67, 34/73 | 73 | 52.5950 | 9/28, 9/29, 16/43, 23/56, 34/73 | 73 | 52.2598 |
| 0.5 | 17/37, 18/40, 27/54, 36/67, 41/72 | 72 | 53.9709 | 13/31, 13/32, 21/44, 29/57, 41/72 | 72 | 53.5200 |
| 0.7 | 2/6, 2/8, 25/35, 36/47, 39/51 | 51 | 37.7442 | 15/23, 15/24, 26/36, 36/47, 39/51 | 51 | 34.9765 |
| 0.8 | 4/6, 9/12, 13/16, 21/25, 27/31 | **31** | 15.9735 | 1/3, 1/4, 10/13, 17/20, 26/30 | **30** | 17.4386 |

At p0 = 0.8 the published five-stage "minimax" maximum sample size (31) exceeds the published four-stage minimax
maximum (30). The certified five-stage minimax at p0 = 0.8 (class C, F03) is 1/3, 7/10, 12/15, 17/20, 26/30
(N = 30, EN0 = 16.5567), better still than the embedded design. All eight optimal designs of Table S2 are consistent
with Table S1 in this test (each five-stage optimum has smaller EN0 than the embedded four-stage optimum).
Exact finite check; does not depend on the branch-and-bound.

## Evidence
`verification/internal_consistency.py` (+ `internal_consistency.out`): transcribed tables
(`work/A2_published_check/published_designs.json`, parsed from the supplement; every transcribed EN0 agrees with the
printed value to two decimals, 112/112), exact integer-arithmetic evaluation.

## Verification
The script shares no code with the search or with `exact_eval.py`; it asserts that the vacuous look leaves alpha,
power and EN0 unchanged (exact equality), that every embedded design is in the JCGS parameterisation
(0 <= R_k − R_{k−1} <= n_k, n_k >= 1), checks all 16 Table S2 rows (assert), and runs a negative control (a
non-vacuous insertion changes the operating characteristics). The five improved designs were also re-evaluated by
`exact_eval.py` (DP) with identical rationals. Agent-only checks: correlated evidence, but each claim is a handful of
integers that any reader can re-check in seconds.

## Novelty
No erratum or comment on the JCGS paper found (Crossref/OpenAlex citing count 0 on 2026-10-03; WebSearch 2026-10-03).
Novelty class (§10): correction of a published claim.

## Caveats and open questions
The JCGS main text is now readable and explicitly discusses degenerate K-stage solutions as legitimate in the unconstrained problem; strict boundary increments are an optional practical constraint. It also defines the optimization over all possible K-stage designs. This substantially closes the design-class caveat for the vacuous-look embedding. The paper's code default m1 = 10 is not what the
tables used (they contain n1 = 2, 3, 5, 6). If the five-stage search imposed n1 >= 4, the p0 = 0.8 N = 30 designs are
excluded (B&B run `KS_M1=4 kstage_p4 5 0.8 0.95 0.1 0.1 1 30 50 30`, class C: no feasible design with N = 30 and n1 >= 4; list empty so no bound pruning was active, near = 0), but the four-stage table contains
1/3, ... itself. The p0 = 0.3, 0.4, 0.5, 0.7 cases have first stages 32, 28, 31, 23, so no plausible m1 explains them.
This is a statement about the stated design class only; no clinical recommendation.

## Provenance
Found by the agent on 2026-10-03 (second session) while checking the B&B results. Reproduce:
`python3 verification/internal_consistency.py`. Disclosure status: private.

## Promotion
Not promoted; part of the correction note planned for PS-L066.

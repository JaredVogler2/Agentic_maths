# F05 No violation: exact rational grids (M = 3, 4) and float searches (M = 3, 4, 5)

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
**Exact grids (verified finite result over the stated grids only).** `verification/grid_check.py` (independent exact
FMI implementation, no import from `work/`):

| M | mu_1 = 1, other mu_k from | rho | load shares | weight ratios r_i = g_{i+1}/g_i from | instances | exact E[N] | adjacent comparisons | comparable pairs covered | violations |
|---|---|---|---|---|---|---|---|---|---|
| 3 | {1, 9/10, 1/2, 1/10}, non-increasing | {1/2, 9/10, 99/100} | (1,1,1), (1,6,1), (6,1,1), (1,1,6) | {1/100, 1/10, 1/2, 3/4, 9/10, 1} | 120 | 4,320 | 7,200 | 48,600 | 0 |
| 4 | {1, 9/10, 1/2, 1/10}, non-increasing | {1/2, 9/10, 99/100} | (1,1,1,1), (1,6,1,1), (6,1,1,1), (1,1,1,6), (1,1,6,1) | {1/100, 1/10, 1/2, 9/10, 1} | 300 | 37,500 | 90,000 | 975,000 | 0 |

For every grid instance and every pair alpha <= beta of grid weight vectors (both non-increasing), E[N](alpha) <=
E[N](beta) holds exactly (checked on adjacent steps; transitivity covers all comparable pairs). SHA-256 of all exact
values: M = 3 `b53e6ce9...a6a5e1`, M = 4 `704d2245...e0815e` (full hashes in `verification/grid_M3.json`,
`grid_M4.json`). Minimum relative gap 0 (equal-rate instances, where E[N] does not depend on the weights).

**Float searches (exploration only; no claim).** 
* `work/A2_search/search_float.py` (gradient sign, adjoint formula): M = 3, 4,944,464 samples from three samplers
  (generic, near-equal rates, two clusters), 0 samples with dE/dx_m/E[N] < -1e-9.
* `work/A2_search/search_y.py` (differenced, well-conditioned y-system; ratio r_m = D_m/P_m in [-1, 1]; Nelder-Mead
  from the worst samples): M = 3: 1,461,805 samples (y non-monotone in 25,958), 0 negative derivatives, local
  minima of min_m r_m -> 0.3334 (200 runs); M = 4: 1,390,537 samples (41,782 non-monotone), 0 negative, minima
  -> 0.3342; M = 5: 1,013,878 samples (38,730 non-monotone), 0 negative, minima -> 0.3335.
* Variant V2 (unordered weights, same ratio order; the steady-state c = 1 form of VAB Conjecture 6.2): M = 3,
  889,756 samples, 0 negative derivatives, but the margin approaches 0 (worst sampled r = 0.0376; local search
  drifts to degenerate, overflowing parameters - inconclusive).

## Evidence
`verification/grid_check.py`, `verification/grid_M3.json`, `grid_M4.json`; `work/A2_search/*.json|log`;
`work/SEARCH_LEDGER.md`.

## Verification
Exact rational arithmetic for the grids, with an FMI implementation independent of the search code and validated
against a CTMC (F01). The float searches use a reformulation validated against exact values (1e-13 on 90 instances).
**Recorded false alarm:** the first ratio search (`searchy_M3_11_FALSE_ALARM_float_artifact.*`) reported r = -1 at a
point with 1 - rho = 8.7e-15; exact evaluation gave both derivatives positive. Cause: catastrophic cancellation in y
near rho = 1. Fixed by solving for differences of y directly and capping rho <= 1 - 1e-9.

## Novelty
A finite verification; no published grid exists to compare (Osipova 2008 and VAB 2010 show single numerical curves).
Superseded for M = 3, 4 by the proofs F03/F04 (which cover all parameters); kept as independent evidence.

## Caveats and open questions
A grid check is not a proof. The ratio infimum 1/3 is an observed pattern (F06).

## Provenance
PS-L022 agent run 2026-10-03. Reproduce: `python3 verification/grid_check.py 3` (1 s), `... 4` (11 s).

## Promotion
Not promoted.

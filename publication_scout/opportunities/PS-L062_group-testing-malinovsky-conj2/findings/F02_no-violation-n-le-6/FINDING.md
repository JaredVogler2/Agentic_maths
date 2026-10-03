# F02 No violation of Conjecture 2 for N <= 6 on exact rational grids and random samples

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
For N = 2..6 and every p vector checked (strictly inside the R-range), OPT_nested(p) = GPTA*(p) exactly:
* exact grids, p_i in {0.30,0.31,...,0.38} (all multisets): N=2: 45, N=3: 165, N=4: 495, N=5: 1287, N=6: 3003
  instances, plus the coarse N=6 grid {0.30,0.32,...,0.38} (210);
* exact random p_i = k/100000, k uniform in [29290, 38196]: N=3: 500, N=4: 500, N=5: 300, N=6: 100;
* float random N=6: 2000 (max gap 1.8e-15).
This is evidence, not a proof for all p in the range: a finite set of p vectors was checked.

## Evidence
`verification/exact_grid.py` (outputs `verification/exact_grid_small.out`, `exact_grid_N5_N6.out`,
`exact_grid_N6_full.out` and per-instance `.jsonl`), `work/random_scan.py` (`work/random_scan.out`),
`work/scan_float.py` (`work/scan_float_N3-6.out`).

## Verification
OPT computed by two implementations (A bitmask DP, C multiset DP) with 0 mismatches over 5205 exact grid instances;
GPTA* by implementation A only (memoised recursion over all orders); GPTA recursion cross-checked against the 12
published values of Malinovsky 2020 Table 1 (F04) and against direct simulation on the N = 7 certificate (F01).
Same-agent caveat applies.

## Novelty
The 2020 paper reports no computation of Conjecture 2. Novelty class: stronger or certified verification of a known
claim (finite range only) -- minor on its own.

## Caveats and open questions
A proof that N <= 6 never violates (or a violation at N <= 6 outside our sample) is open. Piecewise-polynomial
certification over the whole box was not attempted.

## Provenance
Agent session 2026-10-03. Reproduce: `cd verification && python3 exact_grid.py 5 30,31,32,33,34,35,36,37,38`.

## Promotion
Not promoted.

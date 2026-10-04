# F04 A naive interval exclusion search for the symmetric class does not reach n = 8 here (cost of the symmetric n = 8 unit by better methods undetermined)

Opportunity: PS-L043 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` (downgraded from `INFEASIBLE_WITH_CURRENT_RESOURCES` by red team 2026-10-04) · Track(s): P

## Claim
Observed (pilot, not a proof). In the reduced reflection-symmetric system (a axis bodies, p mirror pairs, n = a + 2p
unknowns, S1 Theorem 11/Theorem 6 a priori bounds rescaled to unit masses, ordering reductions), a bisection search
using only the natural interval extension of F and the distance bound needs, to reduce every surviving box to width
1e-2:
| n | (a,p) | dim | boxes processed | surviving boxes (w<1e-2) | clusters | time (numpy) |
|---|---|---|---|---|---|---|
| 3 | (1,1) | 3 | 5,143 | 84 | 3 | 0.0 s |
| 3 | (3,0) | 3 | 20,783 | 54 | 1 | 0.0 s |
| 4 | (2,1) | 4 | 240,161 | 3,678 | 47 | 0.3 s |
| 4 | (0,2) | 4 | 3,497,935 | 557,054 | >2000 | 9.0 s |
| 4 | (4,0) | 4 | 2,346,015 | 796 | 18 | 2.4 s |
| 5 | (3,1) | 5 | 8,997,141 | 342,258 | 1905 | 539 s |
| 5 | (1,2) | 5 | > 16,632,975 (stopped, 4.4e6 pending) | — | — | > 34 s (cap) |
For n = 3 the clusters equal the true symmetric CCs (3 and 1); for n >= 4 the surviving boxes are dominated by
spurious regions near the collision boundary (pair separation close to the Theorem 6 bound, about 1e-2), where the
natural extension cannot exclude. Box counts grow by roughly 10-40x per added dimension; extrapolating 9e6 (dim 5) by
15^3 gives about 3e10 boxes for one 8-dimensional n = 8 subclass, i.e. order 10-100 CPU-hours per subclass even in
compiled code at 1e5-1e6 boxes/s, before Krawczyk exclusion and MZ's cluster tests (S1 §4.2-4.3) that would be
needed to clear the near-collision residue. Compare S1 Table 4: dimension 7 (n = 5) 204 CPU-s, 9 (n = 6) 42,430
CPU-s, 11 (n = 7) 8.5e6 CPU-s in optimised C++ with those tests.
Conclusion: with the published method the symmetric n = 8 class (4 non-collinear subclasses (a,p) = (0,4), (2,3),
(4,2), (6,1), each 8-dimensional; the collinear (8,0) is Moulton's) plausibly costs CPU-days on 4 cores in C++ with
directed rounding; n = 10 (10-dimensional subclasses) is likely CPU-weeks to months. Not feasible in this run or in
Python.

**Red-team correction (2026-10-04, `red_team/RED_TEAM_2026-10-04.md`).** The extrapolation above is for the naive
method only and does not bound the cost of the published method. Interpolating S1 Table 4 by dimension (2n - 3 = 7:
203.82 CPU-s; 9: 42,430 CPU-s) gives about 3e3 CPU-s (order one CPU-hour) for an 8-dimensional system, though an
8-body subclass has more collision regions than a 5-body full system. The cost of one symmetric n = 8 subclass is
therefore undetermined (roughly 1 to 100 CPU-hours) and may be below the K2 threshold; "CPU-days" and
"infeasible" are withdrawn as claims.

## Evidence
`work/A2_symmetric_bnb/sym_bnb_pilot.py`, `work/A2_symmetric_bnb/out/pilot_scaling.txt`.

## Verification
None beyond the n = 3 sanity check (clusters = known symmetric CCs). The interval arithmetic lacks directed rounding,
which does not matter for a cost measurement but makes the script unusable as a proof.

## Novelty
Novelty class (§10): not a result; a feasibility measurement.

## Caveats and open questions
The extrapolation is crude (3 data points in dimension); MZ's Krawczyk-based pruning makes their scaling much better
near solutions. A compiled pilot of one n = 8 subclass is the falsifiable next step (kill criterion K2: > 200
CPU-hours).

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `cd work/A2_symmetric_bnb && for ap in "1 1" "3 0" "2 1" "0 2" "4 0"
"3 1" "1 2"; do python3 sym_bnb_pilot.py $ap 0.01 1e10 120; done` (about 12 minutes, one core). Private.

## Promotion
Not promoted.

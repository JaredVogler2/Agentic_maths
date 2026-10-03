# F02 Conjecture 1(ii), case γ1 = γ2: no counterexample on an exact grid of 3,090 parameter points

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Normalise γ1 = γ2 = 1 and w2 = 1 (WLOG). Let µ1, µ2 range over M13 = {1/8, 1/4, 1/3, 1/2, 2/3, 3/4, 1, 4/3, 3/2, 2,
3, 4, 8} and w1 over W15 = {1/4, 1/3, 1/2, 2/3, 3/4, 4/5, 9/10, 1, 10/9, 5/4, 4/3, 3/2, 2, 3, 4}, excluding identical
types. Add "boundary" points: for each µ1 ≠ µ2 in M13, w1 = w* (1+s) with w* = max(µ2/µ1, (µ2+1)/(µ1+1)) (the least
w1 satisfying (C)) and s ∈ {0, +1/1000, +1/100, −1/100}. That is 3,090 distinct points (duplicates removed). For
every one of the 1,575 points satisfying (C), **SP1 is optimal for every initial state in the domain** D = [0..80]² ∪
{(n1,n2) : min(n1,n2) ≤ 2, max(n1,n2) ≤ 800}. That is, Δ(m) ≥ 0 at every m ∈ D with m1, m2 ≥ 1, decided in exact
rational arithmetic. 28,675,200 exact Δ values were computed in total.
* Ties: 78 of the (C)-true points have Δ = 0 at exactly one state, always (1,1), and these are precisely the C2-tight
  points. The smallest strictly positive minimum of Δ over D among (C)-true points is 2.92e−6.
* (C)-false points (1,515): 1,502 have an exact violation in D. The first violating state (by n1+n2) is (1,1) for all
  1,318 points with C2 false, on an edge min(n1,n2) ≤ 2 for 177 points, and in the interior for 7. The remaining 13
  are boundary points with C1 violated by 1% and slow type-1 service (µ1 ∈ {1/8, 1/4, 1/3}); their violations lie
  outside D. They exist by F04, and certified witness states are listed in `G_N80_L800_summary.json` where the search
  for B(n) < 0 terminated.

This is a statement about a finite domain and a finite parameter grid. It is not evidence about states outside D.
Asymptotically, Δ(1,n) on the C1 boundary tends to 0 from above (F06), so a large-state counterexample cannot be
excluded by this computation.

## Evidence
`work/A1_exact_dp/run_grid.py G 80 800` (954 s on one core); raw results `work/A1_exact_dp/results/G_N80_L800.jsonl`
(one JSON line per point with exact (C) margins, number of negative and zero Δ, first violation with its exact value,
minimum Δ and its location); summary `G_N80_L800_summary.json` (copied here).

## Verification
* The DP was validated on Table 1 and Theorem 1 (F01). The independent verifier (different algorithm) agrees with it
  exactly on 120 random points, 1,870 states (`verification/cross_check.py`).
* Spot re-verification of grid points by the independent verifier: see `verification/grid_spot_certificates.json`
  (verifier output in LOG.md).
* Correlated-verification caveat: all code was written by the same model family.

## Novelty
Stronger, exact verification of a conjecture that its authors supported with "an extensive numerical study"
(floating point, ranges not stated). Novelty class: stronger or certified verification of a known claim (finite
range only).

## Caveats and open questions
Grid resolution: rates span 1/8..8 relative to the abandonment rate. Random rational points with rates 1/40..40 are
covered by F06. The domain is finite; edges are covered to n = 800 only.

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A1_exact_dp && python3 run_grid.py G 80 800 &&
python3 summarize_grid.py results/G_N80_L800.jsonl`. Disclosure status: private.

## Promotion
Not promoted (supporting evidence for a later proof of (ii) for γ1 = γ2).

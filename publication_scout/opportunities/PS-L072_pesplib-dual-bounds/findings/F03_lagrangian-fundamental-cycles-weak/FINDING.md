# F03 Negative: Lagrangian decomposition over one fundamental cycle basis gives only ~70k on BL1

Opportunity: PS-L072 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
For BL1, splitting each activity weight among the fundamental cycles (of a single Kruskal spanning tree) that contain
it and summing exact per-cycle minimum slack costs gives, after 120 projected-supergradient iterations, a float lower
bound of at most 70,439 (best of step sizes eta0 = 5, 50, 500; equal split: 24,354 for a weight-keyed tree, 18,454 for
a cap*(w+1)-keyed tree, 24 for a capacity-keyed tree). This is 1.7% of the best known bound 4,252,778 (F01).
Observed, not certified (no certificate was checked; it is far below every published bound, so certification would
add nothing).

## Evidence
`work/A1_cycle_lagrangian/cycle_bound.py`, logs `BL1_w_eta{5,50,500}.log`. Runtime about 4 s per 120 iterations.

## Verification
None beyond the logs (exploratory pilot). The per-cycle subproblem logic was reused in a corrected, exact form in the
verifier of F04.

## Novelty
Novelty class (§10): none (negative pilot of a textbook decomposition).

## Caveats and open questions
A fixed cycle family is the weakness: one fundamental basis (5,298 cycles, average length 6 for the weight-keyed tree)
cannot express the long cycles that carry the bound; the adaptive separation of F04 is far stronger (~40x after
minutes). Subgradient ascent was not tuned further.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Private.

## Promotion
Not promoted.

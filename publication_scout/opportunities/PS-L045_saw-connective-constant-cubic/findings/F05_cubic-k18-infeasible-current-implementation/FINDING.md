# F05 Z^3 memory 18 not reachable with the current in-memory implementation (negative)

Opportunity: PS-L045 · Date found: 2026-10-03 · Label: `INFEASIBLE_WITH_CURRENT_RESOURCES` · Track(s): P

## Claim
State counts for d = 3 grow 237, 3084, 46562, 759774, 12994574 for k = 8..16 (ratio about 13-17 per step of 2), so
k = 18 needs about 2e8 states; with 8-byte keys, a hash table, CSR edges and two double vectors this is about 13-15 GB,
more than the shared machine allows. Not run. Extrapolating the differences mu(3,k) - mu(3,k+2) (0.00889 for 12->14,
0.00672 for 14->16, ratio about 0.76) suggests mu(3,18) about 4.727 (OBSERVED_PATTERN, not certified).

## Evidence
`work/A1_pt_automaton/RESULTS_SUMMARY.txt`.

## Verification
Estimate only.

## Novelty
Novelty class (§10): none (resource note).

## Caveats and open questions
Routes: compact open-addressing store + on-disk CSR (est. 6-8 GB), Couronné's small-bridge simplification (valid in
Z^3 per S2), or a run on a larger machine.

## Provenance
claude/jolly-faraday-tnc5k0, 2026-10-03.

## Promotion
Not promoted.

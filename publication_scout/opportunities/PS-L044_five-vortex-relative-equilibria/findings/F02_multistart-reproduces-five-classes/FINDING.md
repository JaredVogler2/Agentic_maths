# F02 Float multistart (4000 starts) finds exactly Wang's five N = 5 classes

Opportunity: PS-L044 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
4000 random starts of scipy `root` (hybr, seed 20261003) on sum_{j!=i} 1/(z_i-z_j) = 2 conj(z_i), N = 5, all
converged, giving exactly five distinct sorted mutual-distance spectra, with Delta approx 82.40 (collinear, 213 hits),
801.56 (E+, 909), 2347.84 (E-, 1293), 2384.19 (centred square, 548), 3125 (pentagon, 1037). Observed, not proved;
a numerical search is not a completeness proof.

## Evidence
`work/A1_ball_crosscheck/certify_n5.py`, `work/A1_ball_crosscheck/certify_n5_output.txt`, `work/SEARCH_LEDGER.md`.

## Verification
Matches Wang's exact classification (five shapes) and F01's certified enclosures. One model family (correlated).

## Novelty
Novelty class: rediscovery (reproduces Wang 2026 / Faugere-Svartz 2012).

## Caveats and open questions
Small search, no homotopy, no N = 6. Hit frequencies depend on the start distribution.

## Provenance
Agent session, run claude/jolly-faraday-ajtslt, 2026-10-03 (AI-core). Reproduce: `python3 certify_n5.py`. Private.

## Promotion
Not promoted.

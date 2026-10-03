# F03 Binary-flow and small-cell sweep of the other open cases: no further refutation; cases 16-18 reduce to b4/b5

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (observed, floating point, negative pilot result)
1. Apart from 78 and 123 (F01), none of the 72 open cases is beaten by the hexagonal packing or by any explicit binary
   flow of Fernique 2022 evaluated at the ratios r, s or s/r. The best margins (competitor - δ_T) are: 67 -2.19e-4
   (r8-r7 flow at 1:s), 87 -2.80e-4, 90 -2.92e-4, 82 -4.91e-4, 127 -5.86e-4, 148 -9.53e-4, 157 -1.28e-3, 114 -1.32e-3,
   85 -1.39e-3. Full list: `work/A1_binary_flow_competitors/compare_out.txt`.
2. A small-cell periodic search (binary cells with up to 3+3 discs, SLSQP, 12 restarts, 17 near-miss cases × 3 ratios,
   433 s) found nothing better than the flows. For case 67 it found the same configuration (0.9246181 vs δ_T 0.9248371).
   The optimiser is weak: it fails to recover b2 with 6 discs from 4 restarts. So this is weak evidence only.
3. Cases 16, 17 and 18 (two-corona cases with s = r5 exactly; in case 16 also r = √2-1 = r4) are dominated by the
   triangulated binary packings b5 (0.920063) and, for case 16, b4 (0.920151 > the 0.920063 recorded in the csv
   'density' column). Their δ_T is 0.9180 / 0.9156 / 0.9156. These are not counterexamples: the conjecture there is
   equivalent to "b4 (case 16) / b5 (cases 17, 18) stays optimal when the third size is allowed".

## Evidence
`work/A1_binary_flow_competitors/compare.py` (→ compare_out.txt/json); `work/A4_small_cell_search/search.py`
(→ search_out.jsonl, summary.txt).

## Verification
Floating point only, with no certificates. Items 1-2 are a search outcome over a stated domain, not a theorem. Item 3
uses the exact facts s = r5 and r = r4 (identical minimal polynomials in cases.csv) and the published b4/b5 densities.

## Novelty
Item 3 is implicit in the authors' csv ('density' column) and in their Sec. 5.1 discussion of two coronas. The b4
value for case 16 is a small discrepancy with the csv column. Novelty class: none (observation / negative result).

## Caveats and open questions
Not covered: the implicit flows r6<->1 and rx<->r5, the non-triangulated bA/bB packings beyond their explicit flows,
ternary flip-and-flow, and larger or ternary cells. The near-miss cases 67, 87, 90 and 82 are the natural targets.

## Provenance
claude/jolly-faraday-7qhvlh, 2026-10-03.

## Promotion
Not promoted.

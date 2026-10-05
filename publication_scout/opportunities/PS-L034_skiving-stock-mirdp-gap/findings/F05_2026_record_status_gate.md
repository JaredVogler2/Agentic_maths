# F05 — 2026 novelty / record-status gate

**Date:** 2026-10-05  
**Opportunity:** PS-L034 — MIRDP gap of the one-dimensional skiving stock problem  
**Run seed:** `2026-10-05T18:54:05-04:00|PS-L034|PS-L120|PS-L047|PS-L079`  
**Complete draw set:** PS-L034, PS-L120, PS-L047, PS-L079  
**Selected:** PS-L034  
**Redraws:** none.

## Falsifiable milestone

Before spending another search budget, test whether the repository's target is still scientifically live: (i) is the Kartak–Ripatti 1.1795 dual-gap record still the identifiable published benchmark, and (ii) has 2026 SSP work already improved or superseded the additive-gap target?

## Result

A current literature search located Kartak–Ripatti, *Journal of Global Optimization* 74 (2019), “Large proper gaps in bin packing and dual bin packing problems.” Its abstract explicitly reports raising the best-known dual gap from 1.0476 to **1.1795** and the proper dual gap to **1.1319**.

The search also located Delorme–Martinovic, *European Journal of Operational Research* 334(1) (2026), “Extending the reflect flow formulation to variable-sized one-dimensional cutting and skiving stock problems,” DOI 10.1016/j.ejor.2026.04.027. This is directly current SSP work, but its stated contribution is improved reflect-flow formulations, reductions, variable-sized SSP modelling, and computational performance. The accessible article text does not claim a new additive-integrality-gap record or a resolution of MIRDP.

Martinovic's 4OR paper (2022), “A note on the integrality gap of cutting and skiving stock instances,” proves a 4/3 upper bound for the **divisible case**. That does not resolve the unrestricted MIRDP target.

## Disposition

**KEEP / level unchanged at 2 (REPRODUCED_BASELINE).** The bounded current-source gate found no collision with the unrestricted record-search target. This is not a novelty proof and not evidence of a better gap.

The next falsifiable milestone remains stronger than another blind anneal: recover the exact Kartak–Ripatti 1.1795 instance from the full paper/supplement or an archival source and run it through the repository's exact evaluator/certificate checker. Only after reproducing that record should a guided search be compared against it.

## Negative result / blocker

The accessible indexed sources confirm the record value but did not expose the exact record-instance vector in machine-readable form. Therefore no claim of record reproduction is made in this finding.

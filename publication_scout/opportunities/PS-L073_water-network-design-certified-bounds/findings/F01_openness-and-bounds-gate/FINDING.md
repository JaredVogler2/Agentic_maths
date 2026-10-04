# F01 Openness gate: pescara closed in MINLPLib; foss_poly_1 and modena open

Opportunity: PS-L073 · Date found: 2026-10-04 · Label: `PARTIAL_PRIOR_ART` · Track(s): P, O

## Claim
Literature state as of 2026-10-04 (sources in `literature/sources.md`):

| instance | best lower bound (source) | best upper bound (source) | status |
|---|---|---|---|
| foss_poly_1 / waternd_fosspoly1 | 27,269.65 (S1 Table 3) | 28,462.34 (S1; not independently re-checked, no solution file) ; MINLPLib best point feasible at 1e-8: 322,922.2382 ; S2 heuristic 27,051 at tol 1e-5 lies below S1's LB (F03) | open (gap ≥ 4.2% vs S1 UB) |
| pescara / waternd_pescara | MINLPLib: SCIP dual bound 1,837,440.41 | MINLPLib primal 1,837,440.41 (re-checked feasible, F02) | closed in MINLPLib's definition (PRIOR_ART for closure). Conflict: S1 reports UB 1,798,252.52 and S2 reports 1,812,564, both below MINLPLib's optimum, so their instance definitions or tolerances differ |
| modena / waternd_modena | 2,206,914.89 (Raghunathan 2013 via S1 Table 3); MINLPLib best dual 2,135,827.627 (SCIP) | 2,580,379.532 (MINLPLib, re-checked feasible, F02); S2: 2,529,012 / 2,539,446 at tol 1e-5 (not re-checked) | open (gap 14.5% using the re-checked UB) |
| balerma | not checked (not in MINLPLib) | heuristic only (lead record, UNVERIFIED_FROM_MEMORY) | not assessed |
| shamir, hanoi, blacksburg, foss_poly_0, foss_iron | closed (S1; MINLPLib dual = primal) | | closed |

## Evidence
S1 full text (Table 3), S2 full text (Tables 6, 10, 11), S3 MINLPLib pages (bounds copied verbatim 2026-10-04).

## Verification
Bounds are copied from sources; the UBs marked "re-checked" were verified by the independent checker (F02). Lower
bounds are solver claims (Gurobi-based OA in S1, SCIP in MINLPLib), not certificates.

## Novelty
Searches listed in `literature/sources.md` (WebSearch x5, Semantic Scholar citations, MINLPLib). OpenAlex blocked
(budget), Google Scholar not available, one 2025 WST article blocked (403). Openness of foss_poly_1 and modena:
OPEN_CONFIRMED_AS_OF_20261004 at web-search level (not bibliographic-database level).
Novelty class (§10): literature identification (pescara closure is in MINLPLib, not in the lead record).

## Caveats and open questions
Date and provenance of the MINLPLib pescara dual bound unknown (owner task: MINLPLib changelog). Instance definitions
differ between S1 (exponent 4.8704, constant 10.7) and MINLPLib (exponent 4.87 via (4A/π)^2.435, per-arc constant K_a,
velocity bounds |q| ≤ v·A); comparisons across papers are not apples to apples.

## Provenance
claude/jolly-faraday-yp0iq0, 2026-10-04. Re-run: read `literature/sources.md`; bounds re-fetch:
`curl -s https://www.minlplib.org/waternd_pescara.html` (and the other seven pages).

## Promotion
Not promoted.

# F02 Exact certified reproduction of two published SSP gaps (43/42 and 20/21)

Opportunity: PS-L034 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For E1 = (3, (21,14,6), 42, (1,2,6)): z_LP = 85/42, z = 1, Delta = 43/42. For E2 = (9, (62,40,37,32,29,16,9,6,4), 81,
(1,1,1,1,1,1,1,2,1)): z_LP = 62/21, z = 2, Delta = 20/21. Both agree with Martinovic 2020 preprint, Remark 1.
Computationally certified (exact rationals; CP-SAT infeasibility proof for z+1 bins).

## Evidence
work/ssp_core.py (exact column generation in Fractions; exact IP recursion), work/make_certificate.py,
verification/certificates/remark1_E1_gap43over42.json, remark1_E2_gap20over21.json.

## Verification
verification/check_certificate.py (independent of work/): primal feasibility and value, dual feasibility over every
minimal packing pattern by DFS enumeration (8 and 573 patterns), b.y = z_LP, IP solution check, CP-SAT (1 worker)
INFEASIBLE for z+1 bins. verification/negative_controls.py: 8 mutants per certificate, all rejected (24/24 over the 3
certificates). verification/cross_check_evaluator.py: 300 random instances, ssp_core vs HiGHS LP over brute-force
patterns + CP-SAT IP, 0 mismatches. Correlated-verification caveat: the search code, the checker and the cross-check were all written by agents of the same model family in one session; they are AI-written algorithmic cross-checks, not independent human verification.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (minor; not a publishable unit on its own).

## Caveats and open questions
None for these two values.

## Provenance
Agent session 2026-10-03. Reproduce: `cd verification && python3 check_certificate.py certificates/*.json`.
Disclosure status: private.

## Promotion
Not promoted.

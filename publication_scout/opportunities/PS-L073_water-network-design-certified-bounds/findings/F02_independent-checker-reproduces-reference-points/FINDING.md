# F02 Independent checker reproduces published feasible designs on all eight instances

Opportunity: PS-L073 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P, O

## Claim
Under the MINLPLib waternd model (head loss h_i - h_j = R_a q|q|^0.852, R_a = 1/(K_a (1.27323954473516·A)^2.435),
i.e. D^4.87 with D² = 4A/π; |q_a| ≤ v_a A_a; junction head bounds; fixed reservoir heads), the designs read from the
MINLPLib reference points are feasible with the following costs (cost recomputed from the cost table; hydraulic state
recomputed from the design alone, 50-digit Newton):

| point | cost | min head margin (m) | min velocity margin (m³/s) |
|---|---|---|---|
| shamir p1 | 419,000 | 0.413 | 8.6e-4 |
| hanoi p1 | 6,109,620.9 | 0.00497 | 1.1e-2 |
| blacksburg p2 | 118,251.093 | 0.950 | 2.7e-4 |
| fosspoly0 p4 | 70,680,507.9 | 2.229 | 3.2e-5 |
| fossiron p4 | 178,494.141 | 6.326 | 2.5e-5 |
| fosspoly1 p4 | 322,922.238 | 11.20 | 9.9e-5 |
| pescara p2 | 1,837,440.41 | 0.626 | 2.9e-5 |
| modena p1 | 2,580,379.532 | 0.0738 | 3.3e-4 |

The values for shamir, hanoi, blacksburg, foss_poly_0, foss_iron coincide with the optima in S1 Table 3 (hanoi:
S1 6,109,620.90). Three further fosspoly1 points (p1, p6, p7) are infeasible (F03). 11 points checked.

## Evidence
`work/A1_oa_micp/check_minlplib_points.py` → `work/A1_oa_micp/minlplib_points_check.json`, designs in
`work/A1_oa_micp/designs/`. Instance files `work/data/*.gms` (MINLPLib, CC-BY 4.0; sha256 in `work/SEARCH_LEDGER.md`).

## Verification
Checker (`checker.py`) is written from the physical definition (unique hydraulic state = minimiser of a strictly
convex dual function; Newton at 50 digits; conservation residual ≤ 1e-41 except pescara 1.1e-9, which is 4 orders below
its smallest margin). It does not use the .sol heads/flows. Negative controls: shamir all-small design (cost 184,000)
rejected with head margin -464.6 m; three fosspoly1 points rejected. Shares only the .gms parser with the MILP code.
Not ball arithmetic: margins are ≥ 2.5e-5 against residuals ≤ 1e-9, so the verdicts are robust, but no interval proof.
Optimality of shamir is NOT reproduced by this finding (see F04).

## Novelty
Reproduction only. Novelty class (§10): stronger or certified verification of a known claim (independent re-check of
library reference points); no new result.

## Caveats and open questions
Feasibility only; optimality is from the sources. Agent-only verification (correlated-verification caveat).

## Provenance
claude/jolly-faraday-yp0iq0, 2026-10-04. Re-run:
`cd work/A1_oa_micp && python3 check_minlplib_points.py` (about 1 minute).

## Promotion
Not promoted.

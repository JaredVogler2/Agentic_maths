# F03 Absolute-tolerance artefacts produce sub-lower-bound "solutions" on fosspoly1

Opportunity: PS-L073 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
(a) Verified: the MINLPLib fosspoly1 points p7 (27,431.4176), p6 (27,978.5416) and p1 (29,032.3333), which MINLPLib
lists as "other points" with absolute infeasibility 5e-7 to 8e-7, are physically infeasible designs: the unique
hydraulic state of each design violates junction minimum heads by 5.99 m, 7.22 m and 5.18 m and the velocity bound by
up to 7.6e-4 m³/s. In p7, pipe x42 carries q = 2.01e-4 m³/s; its head loss by the model equation should be 24.78 m,
the point uses 1.04 m, yet the residual of the equation as written (q|q|^0.852 - K·D^4.87·Δh) is only 1.4e-7,
because q^1.852 ≈ 1e-7 for such small flows.
(b) Observation: S2 (Choudhary-Dey-Sahinidis 2026) reports a fosspoly1 design of cost 27,051 with feasibility
tolerance 1e-5, which is below S1's lower bound 27,269.65, and pescara 1,812,564, below MINLPLib's SCIP-closed optimum
1,837,440.41. Mechanism (a) would explain both; S2's designs are not public, so this is NOT verified.

## Evidence
`work/A1_oa_micp/sol_residuals.py` (residuals of each point with its own values), `check_minlplib_points.py`
(independent re-solve). Output in `work/A1_oa_micp/minlplib_points_check.json` and LOG.md.

## Verification
Two independent views agree: the point's own equation residuals (relative head-loss error 23.7 m) and the 50-digit
re-solve of the design (head margin -5.99 m). Agent-only.

## Novelty
MINLPLib itself flags these points as infeasible at 1e-8, so (a) is a quantification, not a discovery. (b) is a
discrepancy between two preprints not noted in either (S2 does not compare with S1's bounds). Novelty class (§10):
correction of a published claim — candidate only for (b), pending S2's solution files; (a) is a stronger
verification of a known flag.

## Caveats and open questions
(b) may instead be due to a different instance definition in S2 (it uses the MINLPLib/minlp.org instances, so this is
less likely). Contacting the authors is an owner decision (§3.4).

## Provenance
claude/jolly-faraday-yp0iq0, 2026-10-04. Re-run:
`cd work/A1_oa_micp && python3 sol_residuals.py ../data/waternd_fosspoly1.gms ../data/sol/waternd_fosspoly1.p7.sol`

## Promotion
Not promoted. Candidate seed for a "benchmark audit" reframe (deep_dive.md §5).

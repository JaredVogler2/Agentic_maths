# F07 M = 5 coefficient-positivity certificate for the F04 reduction (single implementation)

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For M = 5 classes, all 81 certificate polynomials of the F04 reduction (PROOF.md Steps 1–4 with the differenced
system B_d; the same construction as `work/A4_symbolic/positivity_flint.py` for M = 3, 4) expand with **no negative
coefficient**. If the reduction (PROOF.md, red-teamed SURVIVES on 2026-10-03) is correct, this gives the frozen KK
statement (ordered weights, exponential sizes) for M = 5, as a computer-assisted proof draft.

## Evidence
`work/A4_symbolic/M5_flint_2026-10-03/run_m5_resumable.py` (python-flint 0.9.0, resumable, one JSON per polynomial in
`results/`, 81 files) and `run_2026-10-03.log`: "81 of 81 polynomials done; with negative coefficients: 0", 1,466 s
on one core. The first 27 term counts match the earlier partial run.

## Verification
One implementation only. The sympy-ring re-expansion was not run for M = 5, and neither was the point check of the
polynomials against the definitions (done for M = 3, 4 at 180 random points, `red_team/cert_vs_definitions.out`).
A separate random-instance check found all 400 M = 5 instances consistent with the derivative's sign
(`red_team/redteam_proof_checks_M5_n400_seed5555.out`). That check is evidence, not a proof. Same-model-family caveat.

## Novelty
As for F03/F04: no published proof for K ≥ 3 was found (`literature/OPENNESS_AUDIT_2026-10-03.md`). **Fidelity caveat:**
the 2022 statement S1 probably uses *unordered* weights (snippet-level evidence, same audit). In that case F03, F04 and
F07 cover only the ordered sub-case. Novelty class (§10): new result (partial case), pending S1/S4.

## Caveats and open questions
Needs a second expansion (sympy ring or another CAS) and the point check against the definitions before
`VERIFIED_FINITE_RESULT`-grade confidence in the polynomial facts. Whether the M = 3, 4, 5 cases answer the 2022 question
depends on S1's wording.

## Provenance
Red-team agent, run claude/jolly-faraday-49ssgh, 2026-10-03; no owner direction. Reproduce:
`cd work/A4_symbolic/M5_flint_2026-10-03 && python3 run_m5_resumable.py` (needs python-flint 0.9.0). Disclosure: private.

## Promotion
Not promoted (part of the PS-L022 headline).

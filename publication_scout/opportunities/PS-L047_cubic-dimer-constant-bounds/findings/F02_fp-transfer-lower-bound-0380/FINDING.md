# F02 Best certified Friedland–Peled transfer-matrix lower bound at feasible sizes: λ_3 ≥ 0.38081768 (negative result)

Opportunity: PS-L047 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Using FP 2005 Theorem 6.6 (lower bound
h~3 ≥ [log β~(p+2q,u+2s) − log β~(p+2q,2s)]/(up) − log β~(2q,2v)/(2vp), β~(n,0) = 2^n) with certified intervals for all
torus cross-sections with at most 25 sites plus (2,13), (3,9) and (4,7), the best value over all admissible parameter
sets is λ_3 ≥ 0.3808176864 at (p,q,u,s,v) = (2,1,2,2,6), i.e.
[log β~(4,6) − log β~(4,4)]/4 − log β~(2,12)/24. This is 0.0603 BELOW the known lower bound 0.441075 (and below
Schrijver's 0.440076). Computationally certified as a bound; it is not an improvement of anything except FP's own
0.3794 from the same theorem.

## Evidence
`work/A1_fp_transfer/fp_bound_n27.out` (and the final `fp_bound_final.out`), `work/A1_fp_transfer/runs/`.

## Verification
The '+' term uses certified lower ends and the '−' terms certified upper ends of the β~ intervals; logs and
arithmetic in arb (200 bits). Inputs verified as in F01 (V1–V3). The theorem itself is FP's (read in full, §§3, 6).

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (a marginally larger instance of a published
bound family; no new result). FP 2005 §8 already call this bound "weak".

## Caveats and open questions
Only tori up to 28 sites; no symmetry compression. See F03 for why larger sizes do not change the conclusion.

## Provenance
PS-L047 deep-dive agent, run claude/jolly-faraday-hmxakl wave 2, 2026-10-03. Reproduce:
`cd work/A1_fp_transfer && python3 fp_bound.py`. Disclosure status: private.

## Promotion
Not promoted.

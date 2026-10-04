# F09 Standard-library definition-level checker reproduces F05 (20/20 real) and F08 members exactly; controls behave

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
A new checker written from the definition with the Python standard library only (`verification/minimal_checker.py`,
pseudocode in `verification/SPEC.md`; no project code, no sympy/flint/msolve) computes, in exact rational arithmetic:

| instance | D = dim Q[x]/I | chi squarefree | back-substitution | real solutions |
|---|---|---|---|---|
| F05 `certificate_params.json` (all b_ik > 0) | 20 | yes | all 6 equations vanish mod chi | **20** |
| F08 N = 20 `family_N20.json` | 20 | yes | yes | **20** |
| F08 formula N = 18, N = 30 (rebuilt) | 20 | yes | yes | 20, 20 |
| F08 formula N = 17 (control) | 20 | yes | yes | 18 |
| F05 rounded to 1e-4 (`cand20_pos_den10000.json`) | 20 | yes | yes | 16 |
| F02 params | 20 | yes | yes | 18 |
| F04 params | 20 | yes | yes | 16 |
| `third20_posP_s22_maxcv_den1000.json` | 20 | yes | yes | 14 |
| F05 with b12 doubled (mutation) | 20 | yes | yes | 10 |

Every count agrees with the earlier sympy/flint/Singular/msolve/PARI records. This is a computationally certified
reproduction (a stronger, dependency-free verification of F05/F08), not a new mathematical claim.

## Evidence
`verification/minimal_checker.py` (S1 fraction-free Buchberger, S2 audit of every S-pair of the final basis — 210 pairs —
and of input membership, S3 standard monomials, S4 Krylov minimal polynomial + rational univariate representation,
S5 gcd(chi, chi') = 1, S6 substitution of x_j = g_j(u) into all six defining equations mod chi, S7 exact Sturm count
plus exact bisection isolation into 20 intervals); `verification/negative_controls.py` (controls, tamper tests,
assumption audit, family stress); gate log `verification/verify_publication_local_2026-10-03.log`.
Run times (one core): F05 ~106 s, F08 N = 20 ~27 s.

## Verification
Tamper controls: dropping one Groebner element is rejected by the S2 audit ("S-pair (6,0) does not reduce to 0");
perturbing one RUR coefficient by 1e-30 is rejected by S6 ("an input equation does not vanish on V(chi)"). The
assumption audit confirms sum_{i=1..4} E_i == 0 identically (the dropped 4th equation is implied). Cross-checks in the
same gate: `exact_count.py` (sympy 1.13.3 + python-flint 0.7.1) and `krawczyk_angles.py` (interval Krawczyk + arb).
Caveat: all code is AI-written (same model family as the discovery); not independent human verification.

## Novelty
Not applicable (verification artifact). Novelty class (§10): stronger or certified verification (of F05/F08).

## Caveats and open questions
The checker certifies individual instances; it does not prove the F08 family for all N >= 18.

## Provenance
Part C (C4–C6) agent, 2026-10-03 (claude/jolly-faraday-tnc5k0). Reproduce:
`bash publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/verification/verify_publication.sh`
or `python3 verification/minimal_checker.py findings/F05_twenty-real-positive-coupling/certificate_params.json --expect-real 20`.
Disclosure status: private.

## Promotion
Not promoted: verification component of the PS-L071 headline.

# F01 Putative LJ3-LJ8 minima reproduced, with exact-rational energy upper bounds

Opportunity: PS-L074 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Seeded multistart L-BFGS (400 starts per N, seed 20261004) finds configurations whose energies, recomputed EXACTLY
(python-flint fmpq) after rounding coordinates to multiples of 2^-40, are:

| N | V*_N <= (exact, 12 d.p.) | CCD (S10) |
|---|---|---|
| 3 | -3.000000000000 | -3.000000 |
| 4 | -6.000000000000 | -6.000000 |
| 5 | -9.103852415708 | -9.103852 |
| 6 | -12.712062256809 | -12.712062 |
| 7 | -16.505384168012 | -16.505384 |
| 8 | -19.821489192155 | -19.821489 |

For N >= 5 each exact value is <= the CCD 6-decimal value, so the CCD values are valid upper bounds on V*_N. That fact
is used by the diameter bounds and as the reference for the eps-certificates. The LJ5 value matches Charibde's
-9.103852415707552 (S6) to 1e-12. This is the observation that motivated the lead's "-16.505384 (UNVERIFIED_FROM_MEMORY)";
the value is now confirmed.

## Evidence
`work/A0_local_opt/local_opt.py`, `putative.json` (exact rational coordinates and energies), `local_opt.txt`.

## Verification
`verification/check_putative.py` recomputes all six energies from the committed coordinates in exact rationals and
asserts that they equal the stored fractions and that E <= CCD for N >= 5. It prints "checked 6 configurations: PASS".
This is a different code path from local_opt.py's evaluation, but it is the same formula written by the same agent.

## Novelty
Novelty class (§10): rediscovery (these are the classical Hoare-Pal / CCD values).

## Caveats and open questions
Upper bounds only. Nothing here says these are the global minima.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `OMP_NUM_THREADS=1 python3 work/A0_local_opt/local_opt.py out.json`
(about 15 s).

## Promotion
Not promoted.

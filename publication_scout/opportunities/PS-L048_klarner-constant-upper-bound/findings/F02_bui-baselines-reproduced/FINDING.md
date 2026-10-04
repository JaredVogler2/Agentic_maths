# F02 Bui's three published bounds reproduced exactly; polyomino counts reproduced to n = 18

Opportunity: PS-L048 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
1. Bui 2412.20143: the recurrence G(n) = 2 sum_{m=1}^{n-1} G(m)G(n-1-m) has GF (2x+1-sqrt(1-4x-4x^2))/(4x)
   (coefficients agree for n <= 40), radius (sqrt2-1)/2 and growth exactly 2+2sqrt2 = 4.82842712...; G(n) is OEIS
   A071356; A(n) <= G(n) holds for all n <= 70 with A(n) from the OEIS A001168 b-file.
2. Bui 2511.00461v2 certificates, transcribed from the TeX source, satisfy all their inequalities in exact rational
   arithmetic: 6/6 for lambda <= 4.63 (x = 100/463), 17/17 for lambda <= 4.5238 (zeta = 10000/45238); five of the 17
   (f, g, h, r, t) hold with equality.
3. The growth threshold of Bui's 17-type system itself is about 4.52354 (float bisection on the monotone iteration;
   not certified), so 4.5238 is within about 3e-4 of what that system can give; the 6-type system gives about 4.6287.
4. Own Redelmeier enumerator (C) reproduces A001168 for n = 1..18 (1, 2, 6, ..., 1540820542), matching the OEIS
   b-file fetched 2026-10-04.

## Evidence
`work/A0_reproduce/check_bui_certs.py/.out`, `work/A0_reproduce/repro_2plus2sqrt2.py/.out`,
`work/A1_initial_terms/threshold.py`, `threshold_baseline.out`, `work/A2_enum/redel_hist.c`, `hist18.txt`,
`reproduction/REPRODUCTION.md`.

## Verification
Exact arithmetic (Fraction, sympy). A(n) checked against OEIS (external data). Item 3 is floating point only.

## Novelty
Novelty class: stronger or certified verification of known claims (reproduction).

## Caveats and open questions
Section-4 certificate transcribed by hand from TeX; a transcription error would show up as a failed inequality, and
none did.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.

## Red team
RT01 (`red_team/RT01_20261004.md`): label supported; Bui's printed certificates re-verified from scratch (23/23 conditions,
`verification/rt01/rt_bui_certs.out`); A(n) = OEIS A001168 reproduced by a second enumerator for n <= 20.

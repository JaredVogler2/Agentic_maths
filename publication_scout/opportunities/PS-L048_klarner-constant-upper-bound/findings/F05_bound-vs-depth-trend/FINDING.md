# F05 Bound versus number N of exact initial terms: still falling about 0.003 per step at N = 18

Opportunity: PS-L048 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (floating point, not certified)
Growth threshold 1/zeta* of Bui's 17-type system with the first N terms exact (bisection on the monotone iteration):
N <= 6: 4.52350 (hat = exact up to n = 6, see hat_vs_exact_n14.out); N = 8: 4.52243; 10: 4.51937; 12: 4.51488;
14: 4.50956; 16: 4.50383; 17: 4.50090; 18: 4.49796. Steps are growing (0.0015/step at N = 9, 0.0029/step at N = 18);
no saturation visible yet. For the 2-type system of 2412.20143 the same device gives 4.82843 -> 4.75418 at N = 14.

## Evidence
`work/A1_initial_terms/explore_N.py`, `explore_N_n14.out`, `explore_N_n18.out`, `hat_vs_exact_n14.out`.

## Verification
Floating point only; the certified points are F04 (N = 14: 4.5096; N = 18: 4.4980), consistent with the scan.

## Novelty
Novelty class: observation (not a result).

## Caveats and open questions
Extrapolation is not evidence: the limit as N -> infinity of this system is unknown and certainly >= lambda;
Bui's open Question asks whether richer neighbourhood systems converge to lambda. Pushing N to 25-30 needs a
transfer-matrix counter for polyominoes with a marked local pattern. (Corrected after RT01 C2: the discovery
enumerator would need about 40 min at N = 19 and 2.5 h at N = 20 on one core, but RT01's enumerator did n <= 20 in
12.8 min on each of 2 cores, so N = 20 is cheap; N ~ 22 is feasible with Redelmeier, beyond needs TM.)

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.

## Red team
RT01 (`red_team/RT01_20261004.md`, 2026-10-04): label supported. The pre-registered falsifiable prediction "float threshold at N = 20
< 4.4925" was tested and NOT falsified: certified points N = 19: lambda <= 4.4951 (4.4950 fails) and N = 20:
lambda <= 4.4922 (4.4921 fails), i.e. about 0.0029 per extra term for 18->19 and 19->20. C2 (timing) corrected above.

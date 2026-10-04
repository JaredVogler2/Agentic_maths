# F02 Moczurad–Zgliczyński planar lists for n = 3..7 reproduced, every class Krawczyk-certified in arb

Opportunity: PS-L043 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
A non-rigorous multistart search (damped Newton, uniform random starts, seed 1; 5000 starts for n = 3..6, 20000 for
n = 7) finds exactly 2, 4, 5, 9, 14 classes of planar equal-mass CCs for n = 3, 4, 5, 6, 7 (classes = sorted
mutual-distance vector at lambda = 1, masses 1, i.e. up to isometry and permutation). Each class matches one entry of
S1's published list by Moeckel's potential P = U I^{1/2} (relative difference < 2e-4; S1 states only 4-5 digits of
its listing are correct), with no unmatched published entry, and every class has at least one reflection axis
(numerical check). Each class is computationally certified (existence and local uniqueness up to rotation) by an arb
Krawczyk test: 34 of 34 boxes pass at radius 1e-9 with max |K - x0|/rad <= 2e-5. Completeness is NOT certified by
this run; the counts equal S1's rigorous counts.

Certified P values (rad 1e-9 boxes; digits shown are from the float midpoint): n = 5: 20.240949546, 17.123996630,
15.683971229, 15.656854249, 15.388417686; n = 6 and n = 7 in `work/A1_multistart_krawczyk/out/n6_s1.txt`, `n7_s1.txt`.

## Evidence
`work/A1_multistart_krawczyk/`: `cc_core.py` (equations, Newton), `krawczyk_arb.py` (arb Krawczyk, written from the
definition, independent of cc_core; self-test incl. negative control), `multistart.py`, `compare.py`,
`mz2019_P_values.json` (P values transcribed from S1 App. A.2/A.3), outputs `out/n{3..7}_s1.{txt,json}`.

## Verification
Krawczyk containment checked with arb upper bounds (strict `<`), 128-bit precision; negative control: a configuration
perturbed by 1e-3 fails (`python3 krawczyk_arb.py`). The augmented system's zero has mu = 0 because <Jq, F(q)> = 0
identically (angular momentum identity) and <Jq, Jq0> > 0 in the box; this argument is written in `cc_core.py`'s
docstring and was not independently reviewed. Single agent; the comparison with S1 is an external check on counts
and on P to 4-5 digits.

Red team 2026-10-04: independent re-certification with mpmath.iv and a different rotation gauge (fix y of one body, drop one equation): 34/34 certified, P enclosures pairwise disjoint, all within relative 1e-4 of S1. Command: `cd red_team && for n in 3 4 5 6 7; do python3 rt_krawczyk_mpiv.py ../work/A1_multistart_krawczyk/out/n${n}_s1.json ../work/A1_multistart_krawczyk/mz2019_P_values.json; done`. The mu = 0 step of krawczyk_arb.py (0 = sum <J q_i, F_i> = -mu <q, q0>, and <q, q0> > 0 on the box) is correct but was not written down. Correlated evidence (same model family).

## Novelty
Novelty class (§10): reproduction (baseline); no new mathematics.

## Caveats and open questions
The symmetry-axis count is a floating-point check, not certified (S1 certifies symmetry by a symmetric Krawczyk box).
Dedup tolerance 1e-6 on distances; two n = 6 classes differ in P by 3.4e-6 relative and are correctly separated.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `cd work/A1_multistart_krawczyk && for n in 3 4 5 6; do python3
multistart.py $n 5000 1 out/n${n}_s1; done && python3 multistart.py 7 20000 1 out/n7_s1 && python3 compare.py`
(about 4 minutes on one core). Private.

## Promotion
Not promoted.

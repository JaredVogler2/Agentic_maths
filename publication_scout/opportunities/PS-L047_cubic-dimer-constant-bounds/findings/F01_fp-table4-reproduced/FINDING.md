# F01 Friedland–Peled 2005 Table 4 and the Theorem 6.6 dimer bounds reproduced with certified Perron-root intervals

Opportunity: PS-L047 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For every torus cross-section listed in Friedland–Peled 2005 Table 4 ((2,2)…(7,2), (3,3), (4,3), (5,3), (4,4), (6,3) and
Lundow's (6,4)), the spectral radius β~(a,b) of the FP dimer transfer matrix B~(a,b) lies in a certified interval
whose logarithm agrees with the published value to every published digit. Consequently the published bounds
0.3794013885 (lower, (p,q,u,s,v) = (2,1,2,2,3)) and 0.4575469308 = log β~(6,4)/24 (upper; Lundow 2001) are reproduced;
our certified ball for the former is [0.379401388100 ± 3.3e-13]. Computationally certified (directed rounding,
Collatz–Wielandt); per-site normalisation.

## Evidence
`work/A1_fp_transfer/torus_rho.c` → `work/A1_fp_transfer/runs/t_a_b.out` (hex-exact bounds);
`work/A1_fp_transfer/fp_bound.py` → `work/A1_fp_transfer/fp_bound_n27.out`; `reproduction/REPRODUCTION.md`.

## Verification
`verification/check_transfer.py` (output `verification/check_transfer.out`): V1 builds B~ explicitly from its
definition and checks tr B~^L against a direct bitmask perfect-matching count of the 3D torus T(a)×T(b)×T(L) for 9
cases; V2 checks the certified intervals contain the spectral radius from the exact integer characteristic polynomial
(arb root isolation) for the 4 tori with ≤ 9 sites; V3 compares 12 published Table-4 values; negative controls N1
(simple-edge T(2) convention, rejected), N2 (interval shifted by 1e-6, rejected), N3 (perturbed entry, rejected).
Caveat: checker and search code written by the same agent in one session (different algorithms and languages).

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (reproduction only).

## Caveats and open questions
V2 covers only tiny tori; the large intervals rest on the directed-rounding argument and on agreement with the
published values. gcc honours rounding modes only with -frounding-math (used); the build line is in
`work/A1_fp_transfer/README.md`.

## Provenance
PS-L047 deep-dive agent, run claude/jolly-faraday-hmxakl wave 2, 2026-10-03. Reproduce:
`cd work/A1_fp_transfer && gcc -O2 -frounding-math -fopenmp -o torus_rho torus_rho.c -lm && ./torus_rho 6 4 && python3 fp_bound.py`.
Disclosure status: private.

## Promotion
Not promoted.

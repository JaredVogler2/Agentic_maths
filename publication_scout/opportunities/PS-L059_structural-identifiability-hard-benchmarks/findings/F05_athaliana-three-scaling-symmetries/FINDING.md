# F05 A. thaliana (Locke 2005) benchmark model: 16 of 28 parameters non-identifiable via three exact scaling symmetries; the other 12 locally identifiable (generic unknown ICs)

Opportunity: PS-L059 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Model: `SIAN/Arabidopsis.mpl` = `StrikeGoldd/z_create_Arabidopsis.m` equations (7 states, outputs x1, x4, input u1,
28 parameters incl. the symbolic Hill exponent a and p2), generic unknown initial conditions.
(i) Exact: the scalings (x2, x3, g2, p1, m2, k2, m3, k3) -> L*(...); (x5, x6, g1, p2, m5, k5, m6, k6) -> L*(...);
(x7, p3, m7, k7) -> L*(...), q1 -> q1/L leave the outputs invariant, so g1, g2, k2, k3, k5, k6, k7, m2, m3, m5, m6, m7,
p1, p2, p3, q1 (16) are non-identifiable (locally and globally).
(ii) Probabilistic: a, k1, k4, m1, m4, n1, n2, q2, r1, r2, r3, r4 (12) are locally identifiable: rational lift
w = x6^a, G = g1^a analysed by our mod-p test (3 runs) and SI.jl local (agree), transferred to the original model by
the chain rule with ln g1, ln x6(0) treated as independent generic values (Jacobian rank 32 of 35 unknowns = exactly the
3 symmetry directions).
Settings in the benchmark (corrected after red-team I3): STRIKE-GOLDD (`z_create_Arabidopsis.m`) and StrikePy
(`Arabidopsis.py`) DO list p2 among 28 unknown parameters (an earlier version of this finding wrongly said p2 was left out).
STRIKE-GOLDD uses known zero initial conditions; all three diagonal scalings map 0 to 0, so the three symmetries and the
16-parameter non-identifiability also hold in that setting. S1 Table 1 lists 29 parameters for A. thaliana (unexplained).
The SIAN input has a syntax error (missing comma after y1(t); confirmed by the red team) and a non-integer exponent, which
may contribute to the 2023 "no clear majority" status (not demonstrated).

## Evidence
`verification/nfkb1_jakstat2_symmetries.py` part (c) (exact, positive symbols); `work/A2_modp_local/arabidopsis_original_chainrule.py`
(+ `.out`); `work/A2_modp_local/Arabidopsis_transformed.json`; `work/A1_SIjl_global/Arabidopsis_transformed.txt`.

## Verification
Symmetries: exact sympy; the red team re-checked the 16-parameter non-identifiability by hand against the equations.
Local identifiability: two implementations on the lifted model (the red team did not re-do the chain-rule transfer); the chain-rule step is our own
code only (single implementation) and relies on a stated genericity assumption about transcendental quantities.

## Novelty
Not found in S3/S4/S5. S1 lists A. thaliana as no-majority without per-parameter results. Novelty class: stronger
verification of a known claim / possibly new resolution (S7 unread).

## Caveats and open questions
Global identifiability of the 12 not settled: SI.jl global on the lift (sufficient conditions only) timed out at 20 min
wall (10.6 GB resident) on 2026-10-03. Local identifiability of the 12 in the known-zero-IC setting not analysed (the symmetries survive there).
The local result for the original model also assumes that local identifiability of the lift transfers via the chain rule
(Jacobian rank 32/35 with ln g1, ln x6(0) generic), which is single-implementation.

## Provenance
PS-L059 deep-dive agent, 2026-10-03. Disclosure: private.

## Promotion
Not promoted.

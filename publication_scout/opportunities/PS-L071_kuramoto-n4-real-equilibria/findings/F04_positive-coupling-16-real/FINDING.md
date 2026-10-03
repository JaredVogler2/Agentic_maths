# F04 Kuramoto proper (all couplings positive) on K4: certified instance with 16 real equilibria

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
For the rational parameters in `certificate_params.json`, all six couplings positive,

    b12 = 3411489/1000000, b13 = 919651/250000, b14 = 1899123/1000000,
    b23 = 599661/100000,   b24 = 4131489/1000000, b34 = 4265493/1000000,
    P1 = 67621/500000, P2 = -3039/10000, P3 = 275133/1000000  (P4 = -(P1+P2+P3)),

the Kuramoto equilibrium equations omega_i = P_i = sum_{k != i} b_ik sin(theta_i - theta_k) have exactly **16**
distinct real equilibria modulo global phase, out of 20 complex solutions (all simple). Computationally certified.
For comparison, with uniform coupling the n = 4 maximum is 10 (Harris–Hauenstein–Szanto, arXiv:2002.04707, Thm 4.1).

Remark (elementary, used to interpret searches): replacing theta_j by theta_j + pi for j in a set S flips the sign of
exactly the couplings b_jk with one endpoint in S and leaves every P_i unchanged, so it is a bijection of equilibria.
Hence "positive couplings" is the same problem as "balanced sign pattern"; the published 16 (MNMH Table I) and F02's
18 use frustrated sign patterns and do not transfer to positive couplings.

## Evidence
Method A (exact Groebner + Sturm, work/runs/posP_s1_cert.out): D = 20, squarefree, 16 real. Method B (Krawczyk in
angle variables): 16 certified disjoint boxes. Method C (arb isolation, third separating form): 4 rigorously
non-real roots of 20. Output: `independent_checks.out`. Screening: work/runs/posP_s1.jsonl.

## Verification
As in F02 (three methods; B independent of the Groebner basis; same agent, correlated evidence).

## Novelty
No source read states a maximum (or record) for heterogeneous positive coupling at n = 4; openness of this variant
is `OPENNESS_UNCONFIRMED` (not checked: Lindberg thesis, Xin et al. ACC 2016 full text, Mehta et al. Chaos 2015
heterogeneous examples, Bronski/Ferguson/DeVille papers on Kuramoto equilibria counts). Novelty class: unknown
pending audit (could be a rediscovery).

## Caveats and open questions
Whether 18 or 20 real is possible with positive couplings is open in our search (round-1 best 16, P != 0; P = 0 best 14).

## Provenance
work/search.py posP seed 1, 2026-10-03, research agent. Reproduce:
`python3 verification/krawczyk_angles.py findings/F04_positive-coupling-16-real/certificate_params.json`.
Disclosure status: private.

## Promotion
Not promoted.

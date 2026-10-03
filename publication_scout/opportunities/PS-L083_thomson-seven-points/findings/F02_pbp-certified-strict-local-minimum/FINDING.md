# F02 The PBP is a certified nondegenerate strict local minimum of the Coulomb energy (mod SO(3))

Opportunity: PS-L083 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Computationally certified (ball arithmetic, python-flint arb, 200 bits):
1. E_1(PBP) = 1/2 + (10 sqrt2 + sqrt(50 - 10 sqrt5) + sqrt(50 + 10 sqrt5))/2 = 14.452977414221342935...; the arb
   enclosures of E_1 for the tetrahedron (3 sqrt6/2), TBP (1/2 + sqrt3 + 3 sqrt2), octahedron (3/2 + 6 sqrt2) and PBP
   contain these closed forms and agree with the published table values 3.674234614, 6.474691495, 9.985281374,
   14.452977414.
2. The PBP is a critical point (tangential gradient balls contain 0; exactly 0 by symmetry) and its Riemannian Hessian
   is positive definite on the orthogonal complement of the three rotation fields (14 x 14 H + R R^T certified PD;
   independently the 11 x 11 Hessian in a gauge slice certified PD with lambda_min >= 0.009198). Hence the PBP is a
   strict local minimum modulo O(3). The smallest nonzero eigenvalue is 0.0091979475 (twice; a k = 2 ring mode),
   versus 0.25 for the TBP and 0.60-0.69 for the octahedron and tetrahedron.
3. Riesz s-energies (observation): the gauge Hessian at the PBP is certified PD for s = 1/4, 1/2, 3/4, 5/4, 3/2, 7/4,
   19/10, 199/100, singular (a zero pivot) at s = 0 (log) and s = 2, and certified indefinite for s = 201/100, 5/2,
   3, 4, 6. Float eigenvalues fit lambda(s) = s(2 - s) g(s) with g increasing (0.0023 at s = 1/4, 0.0092 at s = 1,
   0.0163 at s = 1.9). So the PBP is a saddle, not a minimiser, for the tested s > 2.
4. Local uniqueness box (work/A2): in the 11-dim gauge chart, E is certified strictly convex on [-r, r]^11 with
   r = 1.22e-5, so the PBP is the unique critical point there.

## Evidence
`verification/energy_check.py` (41 checks, 0 failures, ~1 s; output `verification/energy_check_output.txt`);
`work/A2_local_convexity/convexity_radius.py` and its JSON result.

## Verification
- Independent float cross-check `verification/crosscheck_fd.py` (mpmath 40 digits, central-difference Hessian in
  spherical coordinates after a generic rotation; no shared code): three zero modes and smallest nonzero eigenvalue
  0.009197947542; cube negative eigenvalue -0.360 (2/2 pass).
- Positive controls (tetrahedron, TBP, octahedron certify PD); negative controls (cube certified indefinite; PBP
  under s = 0 and s = 2 not certified).
- Correlated-verification caveat: both checks were written by the same agent in the same model family.

## Novelty
Items 1-2 are standard and are contained in S4 (an "exact second-order local minimality theorem" in Lean) and S6.
Item 3: S6's README records that the second derivative along the k = 2 ring mode vanishes at s = 0 and s = 2; whether
the s > 2 instability is in the classical literature (e.g. Melnyk-Knop-Smith 1977) was not checked
(UNVERIFIED_FROM_MEMORY that it is known). Novelty class (§10): rediscovery / stronger verification of known facts.

## Caveats and open questions
Local statements only; they say nothing about global minimality. The convexity box is tiny because naive interval
jets overestimate.

## Provenance
Probe run claude/jolly-faraday-ajtslt, 2026-10-03. Reproduce: `python3 verification/energy_check.py && python3
verification/crosscheck_fd.py`.

## Promotion
Not promoted. The Riesz-s range question ("for which s is the PBP the global N = 7 minimiser?") could become a lead
only after its own novelty gate; S4/S6's tooling makes it a crowded target.

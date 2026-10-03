# F01 Ball-arithmetic certificates for the five N = 5 identical-vortex relative equilibria and their Morse indices (pentagon and centred square are the only stable ones, given Wang's classification)

Opportunity: PS-L044 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Normalisation: sum_{j!=i} 1/(z_i - z_j) = 2 conj(z_i) (so sum z_i = 0, sum|z_i|^2 = 5). For each of the five shapes
of Wang (arXiv:2610.00358, Thm 5.4 / Cor 7.3) -- regular pentagon, centred square, collinear (Hermite zeros / sqrt 2),
E-, E+ -- a box of radius 1e-30 (200-bit arb) is certified by a Krawczyk test to contain a unique zero of the
rotation-gauged system, which is therefore a nondegenerate relative equilibrium modulo rotation. Certified invariants
Delta = prod_{i<j}|z_i-z_j|^2 agree with Wang's exact values (3125, 5^10/2^12, 84375/1024, 2347.8381675273957390...,
801.55958483122071202...) and are pairwise disjoint. Certified Morse index of H (Kirchhoff) on {I = 5} modulo rotation:
pentagon 0, centred square 0, E- 1, E+ 2, collinear 3. Computationally certified (existence, nondegeneracy, index).

Consequence (deduction, not separately checked): combined with Wang's completeness (exact proof) and Roberts 2013
(positive circulations: linear stability <=> nondegenerate minimum of H on the I-level set; linear => nonlinear
stability modulo rotation), the regular pentagon and the centred square are the only Lyapunov-stable (mod rotation)
relative equilibria of five identical vortices, i.e. Kim's Remark 1.5 holds in that sense. Instability of E-, E+,
collinear additionally uses "index >= 1 => linearly unstable" (Roberts 2018, index = number of real eigenvalue pairs:
UNVERIFIED_FROM_MEMORY; the float linearisation shows max Re eigenvalue 1.20, 4.13, 7.75 respectively, uncertified).
Counts: 5 classes up to rotation+relabelling; also 5 up to rotation+relabelling+reflection (every class has a
reflection-symmetric representative). No refutation of Kim's conjecture: no stable non-Mayer configuration, and both
Mayer configurations are certified nondegenerate minima. Kim never defines "stable"; the match is exact for the
Lyapunov-mod-rotation reading and for his N = 4 "minimiser of W on Z" reading (index 0 = local minimiser of W on Z;
the pentagon is the global one, Delta = 3125 maximal).

## Evidence
`verification/re_check.py` (sha256 6f1dfd56...6d1c), `verification/selftest_output.txt`,
`work/A1_ball_crosscheck/certify_n5.py` (sha256 89db0006...ce9), `work/A1_ball_crosscheck/certify_n5_output.txt`. Method: Krawczyk on
G(x, mu) = (grad U + mu Jx, y_g - c) with U = sum log r_ij - |x|^2 (mu = 0 forced); index via the bordered matrix
[[Hess U, C^T],[C, 0]], C = (translations, x, Jx), inertia certified by exact congruence with a float eigenvector
matrix + Gershgorin, index = #pos - 4.

## Verification
Self-test (7 objects): N = 3 equilateral (index 0) and collinear (index 1), N = 4 square (0) and collinear (2) pass;
two perturbed non-equilibria fail Krawczyk as required. N = 4 triangle+centre fails Krawczyk because it is degenerate
(float shape Hessian eigenvalues -4, -4, 0, 0): the verifier cannot certify degenerate equilibria. Independent route:
Wang's exact sympy script (re-run by the openness agent). All checks by one model family (correlated evidence).

## Novelty
Openness agent's search (deep_dive.md §2, 2026-10-03). The classification is published (Wang 2026; Faugere-Svartz
2012); pentagon (Kurakin-Yudovich) and centred square (Cabral-Schmidt) stability are published (seen via Kim's
citations only). Stability of E-, E+ and collinear likely appears in numerical catalogues (Campbell-Ziff; UNVERIFIED).
Novelty class: stronger or certified verification of a known claim (Kim's Remark 1.5 expectation), at corollary level.

## Caveats and open questions
- Completeness is not certified here; it rests on Wang's exact proof.
- Roberts 2013/2018 statements were seen at abstract level / from memory only.
- The degenerate N = 4 centred triangle shows the verifier's limit; irrelevant for N = 5 (all five nondegenerate).

## Provenance
Agent session, run claude/jolly-faraday-ajtslt, 2026-10-03 (AI-core). Reproduce: `cd work/A1_ball_crosscheck &&
python3 certify_n5.py` (about 4 s). Disclosure: private.

## Promotion
Not promoted (a corollary-level closing note; not a minimum publishable unit).

# A3: discriminant-aware / global search for 20 real equilibria (PS-L071)

Date: 2026-10-03. Research agent, attack A3. Everything here is screening + exact certification of single instances.

## Headline (certified, see "Certificate")
An instance with **all six couplings positive** and **20 real equilibria out of 20 complex** (the Baillieul-Byrnes
bound C(6,3) = 20 is attained):

    b12 = 202981/50000, b13 = 81819/20000, b14 = 16307/4000,
    b23 = 102587/25000, b24 = 81327/20000, b34 = 102439/25000,
    P1 = -7/50000, P2 = -49/25000, P3 = 213/100000      (P4 = -(P1+P2+P3); node 4 reference)

(`certificate_params.json`). Couplings are all close to 4.08 (near-uniform) and the injections / natural frequencies
are tiny but non-zero. By the gauge remark of F04 (theta_j -> theta_j + pi on S = {1,2} flips b13, b14, b23, b24 and
leaves P unchanged) the same count holds for the signed pattern actually found by the search (b12, b34 > 0, the other
four negative), see `cert/cand20_signed_den1000000.*`.

Structural reading (observation, not proved): at exactly uniform coupling with P = 0 the K4 equilibrium set is
positive-dimensional (curves of configurations whose unit vectors cancel in pairs); a small non-uniform perturbation of
b plus a smaller perturbation of P breaks these curves into isolated real points. In the certificate the 20 real
solutions cluster near those curves (many angles near 0 or pi; Jacobian sigma_min down to 3e-5,
`cert/certificate_numeric_angles.txt`), so the 20-region is thin: rounding the same point to denominator 10^6 or 10^5
gives 20, to 10^4 gives 16 (exact); integer couplings at mean 1000 gave 18 (exact).
The near-uniform positive region was reached independently twice: CMA-ES seeded from F02 (signed space, gauge-equivalent
to positive) and CMA-ES from random starts in the positive space (seed 22, first 20 after 19 s).

## Certificate (instance in certificate_params.json, all checks on the exact rationals)
* Method A, `verification/exact_count.py`: Groebner basis over Q, D = 20, chi squarefree, Sturm: 20 real roots, two
  separating forms agree -> `cert/certificate.exact_count.out`.
* Method B (independent of the Groebner basis), `verification/krawczyk_angles.py`: Krawczyk proves 20 disjoint boxes
  each containing a unique real root (30-digit interval arithmetic), + method C arb isolation: 0 non-real roots ->
  `cert/certificate.krawczyk.out`. Lower bound 20 from B alone; upper bound 20 from D = 20 (and the BB bound).
* Method D (independent CAS), `msolve_check.py` (msolve F4 + real root isolation): 20 real boxes, ideal degree 20 ->
  `cert/certificate.msolve_summary.out` (+ raw msolve output). Control: the same script on F02 gives 18 / degree 20.
* Also certified (A + B + C on the 10^6 rounding; A on the signed gauge): `cert/cand20_*`.
All checks run by the same agent in one session (correlated provenance); B and D are independent of sympy's Groebner.

## Further certified 20-real instances (independent search runs; not near-uniform-only, not balanced-only)
Exact counts (method A, 2 separating forms) and, where listed, Krawczyk (B, 20 boxes) + arb (C, 0 non-real):
* `cert/cand20_pos_den1000000` (same point as the headline, denominator 10^6): A 20, B 20, C 0 non-real; signed gauge A 20.
* `cert/second20_posP_s22_den1000000` (positive space, random-start CMA seed 22, first 20 at t = 18.8 s): A 20.
* `cert/third20_posP_s22_maxcv_den1000000` (positive; coupling spread cv 0.115: b13 = 3.30, b24 = 4.89; |P| up to 0.03):
  A 20, B 20, C 0 non-real.
* `cert/fourth20_signedP_s12_frustrated_den1000000` (signed space, random-start CMA seed 12; FRUSTRATED sign pattern
  b12, b13, b14 > 0 > b23, b24, b34, so not gauge-equivalent to positive coupling; P up to 0.04): A 20, B 20, C 0.
Rounding sensitivity (exact, method A): third instance 20 / 14 / 12 at denominators 10^6 / 10^3 / 10^2; fourth
20 / 18 / 12. All found 20-regions are thin.
Total objects certified with 20 real: 6 parameter files (headline at 10^5, 10^6 positive, 10^6 signed gauge, second,
third, fourth); Krawczyk on 4 of them (80 boxes), msolve on the headline (20 boxes).

## Novelty (not settled; human check required)
Sources read in this session: none new in full. Web search snippets (2026-10-03, not full text): the survey
"Numerical Nonlinear Algebra" (arXiv:2302.08585) is summarised by the search engine as saying, for a complete network of
four oscillators, that it remains unknown whether all 20 complex equilibria can be real (UNVERIFIED: snippet only, wording
not re-read). Earlier openness statements: Lindberg et al. arXiv:2010.03069 and Coss et al. arXiv:1705.06568 (quoted in
STATUS.md). No source found stating 20 real for n = 4. Before any claim: read arXiv:2302.08585 Sec. on Kuramoto, check
2023-2026 literature (Lindberg thesis, Breiding et al. arXiv:2601.04383 routing functions, Kuramoto equilibria counting
papers), MathSciNet.

## Search strategies and exact budgets
Solver: `ktrack.c` / `kt.py` (C parameter homotopy, all 20 paths, RK4 predictor + Newton corrector; full solve from
the stored start system ~235 evals/s/core; re-tracking from a nearby solved point ~950 evals/s/core). Agreement with
work/homotopy.py on 38/38 random instances (`test_kt.py`). An evaluation is "screened" when all 20 paths finished,
residual < 1e-9 and endpoints pairwise distinct; failures are counted separately.
Objective J = sum over non-real solutions of max_i |Im theta_i| / 2 (per conjugate pair), J = 0 iff 20 real; J is
continuous across folds (a conjugate pair reaches the real torus exactly at a real double root). CMA-ES (`a3.py cma`)
uses (-#real, J) lexicographically; Sobol (`a3.py sobol`) uses full solves; random walk (`a3.py walk`).

Exact counts per run: `budget_table.md` (generated from runs/**/*.summary.json by `tally.py`). Totals: signed free-P
space 501 112 screened evaluations (incl. 83 965 in the F02 probe), positive free-P space 385 249; grand total 886 361.
The first launch (runs/aborted_first_launch) was stopped by hand after ~3 min per run to fix record logging; its counts
are those of the last summary dump (t = 180 s), evaluations after that dump are not counted.
Screening outcome by strategy: Sobol (broad, full solves; 20 599 signed / 17 924 positive) best 12 / 14: uniform
sampling essentially never sees >= 16, consistent with Lindberg et al.'s low frequencies. CMA-ES on (#real, J): 20 found
in all three CMA runs that ran > 160 s (2 signed, 1 positive), screened 20-counts 26 / 574 / 1474. The 10^6 kill-rule
budget was not completed because a certified 20 was found (the rule only applies to a null result).

## Strategy (b) finding: why F02's 18 does not extend to P != 0
`probe_F02.py`: at the F02 point the single non-real pair has Re theta = (pi, 0, pi) exactly (forced: with one
non-real pair at P = 0 the symmetry theta -> -theta must map s to conj(s)), so at P = 0 it can only become real through a
pitchfork at the trivial point (pi, 0, pi), whose Jacobian is far from singular (sigma_min = 2.0). The 18 itself sits at
a near-degenerate configuration: the trivial point (pi, pi, 0) has sigma_min 3.6e-5 with a +- pair born from it at
distance 0.02, and two mirror pairs are near a fold (sigma_min 1.5e-3). A P-perturbation of size 1e-3 drops the count
to 14 in 196/200 random directions; an elitist (1+1) descent keeping >= 18 made no progress (83 965 evaluations).
So F02's 18 is a P = 0 (symmetric, pitchfork-protected) phenomenon, and the route to 20 was elsewhere (near-uniform).

## Files
ktrack.c, kt.py (solver), a3.py (driver), probe_F02.py, nice_point.py, msolve_check.py, tally.py, test_kt.py,
runA*.sh/runB*.sh (run scripts), runs/ (summaries and >= 18-real records; the first launch was stopped early and is kept
in runs/aborted_first_launch; its positive-space 16-real records were dropped for size, all >= 18 kept), cert/.

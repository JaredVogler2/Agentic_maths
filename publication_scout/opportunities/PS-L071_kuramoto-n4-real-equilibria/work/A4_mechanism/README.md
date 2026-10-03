# A4: mechanism behind the near-uniform 20-real K4 instances, an explicit integer family, and a K5 probe (PS-L071)

Date: 2026-10-03. Role: theorist/generalizer. Time box: 35 min. Nothing here was git-committed.

## Bottom line
* **CERTIFIED (exact, several methods)**: an explicit one-parameter **integer family** of positive couplings with 20 real
  equilibria out of 20 complex:

      b_ik = N^3 + N*beta_ik,  beta = (b12,b13,b14,b23,b24,b34) = (-7, 7, -8, 7, -7, 8),  P = (P1,P2,P3) = (6, 9, -27)
      (P4 = 12, node 4 reference; equivalently b = 1 + s^2 beta, P = s^3 pi with s = 1/N, scaled by N^3)

  Method A (`verification/exact_count.py`: Groebner basis over Q, squarefree charpoly, Sturm; two separating forms)
  gives D = 20 and **20 real for every N in {18,...,30} ∪ {40, 50, 60, 80, 100, 300, 1000, 10000}**.
  It gives 18 for N = 15, 16, 17, 16 for N = 10 and 12 for N = 5 (`family.out`, `family_scan.out`).
  The smallest member **N = 20** (b12 = 7860, b13 = 8140, b14 = 7840, b23 = 8140, b24 = 7860, b34 = 8160,
  P = (6, 9, -27)) is also certified by:
  * method B/C, `verification/krawczyk_angles.py`: Krawczyk proves 20 disjoint boxes, and arb certifies 0 non-real
    roots (`cert/family_N20.krawczyk.out`);
  * method D, msolve: 20 real boxes, ideal degree 20 (`cert/family_N20.msolve*.out`).

  It has not been proved for all N >= 18. See "Open" below.
* **DERIVED (formal blow-up / Lyapunov-Schmidt, leading order; not a written rigorous proof)**: a reduced finite
  problem that predicts the count. Its predictions match the exact counts on every check in this README, apart from
  the documented degenerate (e = 0) rounding.
* **OBSERVED (numerical, K5)**: near-uniform recipe on K5 reached **38 real** out of the BB bound 70. That is 16 trivial
  plus 22 nontrivial, at P = 0. This is **below** the LZBL K5 record, so it is not interesting as a record.

## 1. Mechanism (K4)
Equilibria are the critical points of V = -sum_{i<k} b_ik cos(th_i - th_k) - sum_i P_i th_i, since
F_i = dV/dth_i. Take uniform b = 1 and P = 0. Then V0 = 2 - |sum u_i|^2 / 2 with u_i = e^{i th_i}, and its critical
set is:
* **5 isolated nondegenerate points**: all u_i = ±e with sum != 0, i.e. sign patterns 4:0 and 3:1. They stay real
  under any small perturbation.
* **The balanced set M = {sum u_i = 0}**. This is three circles C_{12|34}, C_{13|24}, C_{14|23} (u_i = -u_j in pairs),
  meeting pairwise at the three 2:2 trivial points A = (0,pi,pi), B = (pi,0,pi), C = (pi,pi,0). This matches
  Lindberg's Lemma 2.4.7 family, read in `literature/src/thesis.txt`.

**Exact identity** (`localmodel.py`, symbolic residual 0): on the 2-dimensional kernel plane at each crossing,
th = X + x k1 + y k2, we have V0 = 2 - 8 sin^2(x/2) sin^2(y/2) = 2 - x^2 y^2 / 2 + O(6). The transverse direction is
nondegenerate (Hessian -s s^T, rank 1).

**Scaling.** Take b = 1 + s^2 beta, P = s^3 pi, and x, y = O(s). Then all three terms below are O(s^4), and the
slaved transverse coordinate contributes only O(s^6). The reduced function at crossing X is

    f_X(x,y) = -x^2 y^2 / 2 + Q_X(x,y; beta) + l_X(x,y; pi).

With m1 = beta12+beta34, m2 = beta13+beta24, m3 = beta14+beta23 (the perfect-matching sums), the three crossings are:

| crossing | Q_X | l_X |
|---|---|---|
| A | (m3-m2)/2 x^2 + (beta14-beta23) xy + (m3-m1)/2 y^2 | -(pi1+pi2) x - (pi1+pi3) y |
| B | (m2-m3)/2 x^2 + (beta24-beta13) xy + (m2-m1)/2 y^2 | -(pi1+pi2) x - (pi2+pi3) y |
| C | (m1-m3)/2 x^2 + (beta34-beta12) xy + (m1-m2)/2 y^2 | -(pi1+pi3) x - (pi2+pi3) y |

Each local system grad f_X = 0 is a pair of cubics. It has **5** finite solutions generically: its x-resultant has
degree 5, and grad_y f is linear in y. On the circles away from the crossings the reduced equation is
c sin(phi) = O(s), so those solutions also sit near the crossings and are already counted. Total complex count:
5 + 3*5 = 20, which is the BB bound.

**Count formula (leading order, generic (beta, pi)):**

    #real = 5 + n_A + n_B + n_C,   n_X = #real solutions of grad f_X = 0  (in {1, 3, 5}).

So **20 real <=> each of the three cubic-pair systems has all 5 solutions real.** This is the requested reduced
finite problem in (beta, pi). It has 7 effective parameters after removing uniform scaling and the homogeneity
(beta, pi) -> (lambda beta, lambda^{3/2} pi).

**Consequences derived from the model:**
* **Why 20 needs P ~ s^3.** If P = 0 or P << s^3, n_X = 5 requires Q_X positive definite. The x^2 coefficients
  at A and B are opposite, and the same holds for the other pairs. So at most one crossing gives 5, and the
  near-uniform maximum is 5 + 5 + 1 + 1 = 12.
* **If P ~ s^2** (same order as the coupling perturbation), the local model is -x^2 y^2 / 2 + l, which has 1 real
  and 2 complex solutions per crossing. The 6 circle points are then real at most, so the maximum is 14.
* **Exact check** (`pscaling.out`, N = 100, family beta and pi):

  | regime | P | exact count | model bound |
  |---|---|---|---|
  | P ~ s^2 | pi*N | 8 | <= 14 |
  | P ~ s^3 | pi | 20 | 20 |
  | P ~ s^4 | pi/N | 12 | <= 12 |
  | P = 0 | 0 | 12 | <= 12 |

  This explains why the A3 certificates have relative coupling spread ~ 5e-3 and |P|/b ~ 5e-4 ~ (5e-3)^{3/2}.
* **The A3 headline certificate maps to the model** with beta = b/mean - 1 and pi = P/mean. The model predicts
  (n_A, n_B, n_C) = (5, 5, 5), i.e. 20 (`check_cert.py`). Its denominator-10^4 rounding is predicted 18; the exact
  count is 16, so finite-s corrections matter there. Instances far from uniform (third20, cv 0.115) are outside the
  model's range, as expected.
* **The 20-region in the model is thin.**
  * 200 000 random Gaussian (beta, pi) give a predicted-total histogram of {10: 82218, 12: 100556, 14: 16831,
    16: 386, 18: 9} and no 20 (`model_search.py`).
  * A (1+1)-ES reaches 20 in 5 of 8 restarts (`model_climb.py`).
  * All 20-points found have the **matching sums nearly equal** (|m_i - m_j| about 0.1-0.2 of the within-matching
    differences d_X = beta14-beta23, ...). In the family, m = (1, 0, -1) and d = (-15, -14, 15). So beta is close to
    "antisymmetric across each perfect matching" (beta_ik ≈ -beta_jl). This connects to A2's observation that the
    P = 0 conic depends on b only through the matching products.
  * Rounding pitfall found and fixed: an integer rounding with m1 = m2 makes e_B = e_C = 0, which is degenerate. The
    resultant then has a spurious root, and an earlier version of the counter wrongly predicted 20 where the exact
    count was 18 for all N (`family_k30.out`, beta = (-5,2,-1,5,-4,3), pi = (-1,-13,14)). The counter now rejects
    roots of 2e - x^2 and degenerate cases.

**Rigour status.** The identity V0 = 2 - 8 sin^2 sin^2 on the kernel plane and the local-model formulas are exact
(sympy). Two steps are argued but not written as a theorem:
* the O(s^6) size of the transverse/higher-order corrections;
* the implicit-function persistence of the 15 local solutions, for generic (beta, pi) with nondegenerate local
  solutions.

## 2. K5 probe (numerical screening, NOT certified)
* **Structure (derived, not checked in detail):** for odd n, uniform K5 at P = 0 has 16 isolated collinear critical
  points (all u_i = ±e, the sum is never 0). It also has the balanced set M = {sum u_i = 0}, which is a smooth closed
  surface (equilateral-pentagon space; that it has genus 4 is UNVERIFIED_FROM_MEMORY).
* **Consequence.** M is Morse-Bott, so with b = 1 + eps beta and P = eps pi the count is 16 plus the number of zeros
  of the closed 1-form d(V1|_M) restricted to M. The complex count is 70 = 16 + 54. There is no crossing-point
  blow-up as in K4.
* **Solver.** `k5.py` is a vectorised many-start damped Newton on the real torus, with deduplication at 1e-6. It
  gives a **lower estimate only**: there is no completeness check against the 70 complex solutions, and no
  monodromy was done in the time box.
* **Search.** `k5_climb.py` ran a (1+1)-ES for 540 s, about 1100 evaluations per run, 3000 starts each, at
  eps = 0.01:
  * P = eps*pi: best **30** (`k5_climb_P.jsonl`);
  * P = 0: best **38** = 16 + 22 (`k5_climb_P0.jsonl`, parameters stored).
* **Comparison.** LZBL (`literature/src/lzbl.txt`, Table XIII, zero injections) reports K5 nontrivial counts up to
  ">= 24" (3e-3 %), i.e. at least 40 total. **Our near-uniform probe did not beat the published K5 record.**
  Near-uniform is not obviously the right recipe for odd n, because there is no crossing-point blow-up.

## Open / next
* **All N >= 18 for the family.** Show that the 1-parameter discriminant (in N) of the family has no real root in
  [18, inf). This is an exact univariate computation that was not attempted here.
* **Written proof of the asymptotic count formula.**
* **Semi-algebraic description** of the all-5-real region of the cubic-pair system.
* **K5:** a monodromy/parameter-homotopy completeness check, and a search over the 1-form zero count on pentagon
  space.

## Files
* `localmodel.py`: exact identity, local models, exact local counter.
* `search_local.py`: integer search and `counts()`.
* `check_cert.py`: model applied to the A3 certificates.
* `round_family.py`, `nice_points.py`: rounding.
* `model_search.py`, `model_climb.py`: float screening of the model.
* `family.py`: exact certification of the family. Outputs: `family.out`, `family_scan.out`, `family_k30.out`
  (degenerate counterexample).
* `pscaling.py` / `pscaling.out`.
* `cert/family_N20.*` (exact_count, krawczyk, msolve) and `cert/family_N1000.json`.
* `k5.py`, `k5_climb.py`, `k5_climb_P*.jsonl/.out`.

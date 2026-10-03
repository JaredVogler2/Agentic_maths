# A2: exact analysis of the P = 0 case (PS-L071), 2026-10-03

**Bottom line:** I did **not** prove an 18 cap and did **not** find 20. What I did get:

* **(PROVED, elementary)** A new exact reduction of the 12 non-trivial P = 0 solutions to the intersection of a
  **conic and a cubic in a plane** (6 points, so a sextic). It comes with an **exact real-admissibility test**: a
  Heron-form sign condition.
* **(CHECKED)** The reduction agrees with `verification/exact_count.py` on 22/22 rational instances, including
  MNMH Table I (16) and F02 (18).
* **(OBSERVED, not proved)** A sharp-looking signed-count inequality, N_c - N_h <= 4. It would imply the 18 cap at
  P = 0, and a 16 cap at P = 0 for positive couplings.

## 1. Reduction (proved; the derivation is elementary and each identity is checked symbolically)

Write u_i = (cos t_i, sin t_i) and p_ik := det(u_i, u_k) = sin(t_k - t_i). Then p is the Pluecker vector of the
2-plane K = span(x, y) in R^4, where x = (cos t_i), y = (sin t_i). The P = 0 equations
sum_k b_ik sin(t_i - t_k) = 0 become the following conditions on a point p of P^5:

* **(L)** sum_k b_ik p_ik = 0 for i = 1..4. These have rank 3, so they cut out a plane. Equivalently, f_ik := b_ik p_ik
  is a **circulation on K4**. Coordinates: f12 = a, f13 = b, f23 = c, f14 = -(a+b), f24 = a-c, f34 = b+c.
* **(G)** The Klein quadric p12 p34 - p13 p24 + p14 p23 = 0. In the plane this is the conic
  ab(A-B) + ac(A-C) + bc(B-C) = 0, with A = 1/(b12 b34), B = 1/(b13 b24), C = 1/(b14 b23).
  * The conic depends on b only through the three perfect-matching products.
  * It always passes through the 4 triangle-cycle points, so it lies in a fixed pencil.
  * It is therefore always a real circle, parametrised rationally by m (projection from a face point).
* **(U)** The unit cubic p12 p13 p23 - p12 p14 p24 + p13 p14 p34 - p23 p24 p34 = 0. This says the rows n_i of a basis
  of K lie on one central conic n^T S n = 1, i.e. x_i^2 + y_i^2 = 1 can be arranged. Derived in `derive.py`: it is a
  4x4 Veronese/Vandermonde determinant. Restricted to the conic it gives the sextic R6(m).
* **(Admissibility)** det S has the sign of the Heron form H(p12, p13, p23) = (p12+p13+p23)(-p12+p13+p23)(..)(..)
  (`derive.py`).
  * **H > 0:** S is positive definite (S(n_1) = 1 > 0 and det S > 0), so the point gives a real pair (t, -t).
  * **H < 0:** S is indefinite. The point gives a real "hyperbolic" pair, u_i = eps_i (cosh f_i, sinh f_i), which is
    not a real point of the torus.
  * **Non-real p:** gives non-real solutions.

The 8 trivial solutions have rank-1 Gram matrix, so p = 0 and they never appear in the plane. Complex count: 6 points
times 2 (t, -t) plus 8 trivial = 20 (Baillieul–Byrnes), as expected.

**Count formula** (generic: R6 squarefree of degree 6, p12 p13 p23 != 0 at the roots):

    #real equilibria = 8 + 2 N_c,   N_c = #{real roots of R6 with H > 0},  N_h = #{real roots with H < 0}.

So 20 real at P = 0 holds if and only if R6 has 6 real roots, all with H > 0.

`identities.py` (`identities.out`) checks the following with sympy, identically in the angles: for circular
configurations and for 3 hyperbolic sign patterns, G and U vanish, and H = +4 (p12 p13 p23)^2 (circular) or
H = -4 (p12 p13 p23)^2 (hyperbolic). 12 identities in total.

This differs from MNMH, who used the sextic in Vq^2. They state that they could not compute its coefficients
symbolically (MNMH arXiv:1603.05908, Sec. III, read 2026-10-03). Here the sextic is fully explicit in b (`reduce.py`).

## 2. Exact verification

* `reduce.py`: an exact R6 over Q. Real roots are isolated rigorously with arb (python-flint), and an independent
  sympy Sturm count is asserted equal. sign(H) is certified by ball evaluation.
* `crosscheck.py` (`crosscheck.out`): on 22 instances, the formula 8 + 2 N_c equals the exact Groebner+Sturm count
  of `verification/exact_count.py`. The instances are MNMH Table I, F02, and 20 random rationals.
  **22/22 AGREE.**
* `reduce_examples.out`:
  * MNMH Table I: R6 has 4 real roots, all admissible, giving 16.
  * F02: R6 has **6 real roots, 5 admissible, 1 hyperbolic**, giving 18. In F02's instance all 6 p-points are real,
    and one of them is hyperbolic: the missing pair is a real Lorentzian solution, not a complex-conjugate pair.

## 3. Observations (float screening, NOT certificates)

Sign classes: by switching (t_j -> t_j + pi) and b -> -b, only 2 classes exist:

* **Class 0/4 negative triangles** contains positive couplings, up to switching and global sign.
* **Class 2 negative triangles** contains MNMH and F02.

Results:

* `sample.py 3 300000` (`sample_s3.out`): 300 000 Gaussian b. Max N_c = 4 in every class.
  * Class 2: the max of N_c - N_h is **4**.
  * Classes 0/4: the max of N_c - N_h is **2** (pattern (4,2)).
* `climb.py 11 3000 60` (`climb_s11.jsonl`): 60 restarts and 180 000 evaluations, maximising (N_c, N_c - N_h)
  lexicographically.
  * Endpoints: (class 2, N_c = 4, diff 4) x 59 and (class 2, N_c = 5, diff 4) x 1.
  * N_c - N_h never exceeded 4. N_c = 6 never occurred.
* `indices.py` (`indices.out`): Morse indices of the trivial, circular and hyperbolic points, for exploration only.
  * Its kernel residual is large for a few near-degenerate samples, so the table is indicative only.
  * Type (circular or hyperbolic) is not determined by the signature of B - Lambda (scratch test).

**Conjecture C (observed).** For every b with 20 simple complex solutions at P = 0:

* N_c - N_h <= 4.
* N_c - N_h <= 2 when the number of negative triangles is 0 or 4.

Consequences if Conjecture C holds:

* **P = 0 cap of 18**, since N_c = 6 would force N_h = 0 and a difference of 6.
* **Positive couplings at P = 0 cap at 16.** N_c = 4 requires N_h = 2 (observed 21 + 23 times). Earlier homotopy
  search found only 14 here, so 16 should be reachable; it has not been certified.

## 4. Proof routes for Conjecture C (not completed)

N_c - N_h = sum over real roots r of sign H(r). This is the **signature of the Hermite form** Tr(H v^2) on
Q(b)[m]/(R6) (Sylvester–Hermite). Two routes:

* **Route (a), obstruction certificate.** Exhibit v(m; b) with Tr(H v^2) <= 0 identically in b. Then the form is not
  positive definite, so N_c < 6. This is an exactly checkable certificate.
  * Tried quickly: v in {1, p_e, products of p's}, with H or the degree-0 normalised form D. None works (scratch test).
* **Route (b), low-degree factor.** Find K(m) of degree <= 4 with sign K(r) = sign(H(r) R6'(r)) at the roots.
  * Euler–Jacobi (sum over all roots of K/R6' = 0 for deg K <= 4) would forbid 6 real roots all with H > 0.
  * The arc/Cauchy-index count gives |N_c - N_h| <= #sign changes of K on the circle, which matches the observed
    bound 4.
  * Tried: products of the linear factors of the p_e(m). No fixed product works.

Other leads:

* Use the hyperbolic real points directly. They are critical points of W_eps = sum b_ik eps_i eps_k cosh(f_i - f_k)
  on R^3, whose degree at infinity is combinatorial in sign(b eps eps). A Morse/degree identity could force N_h > 0
  when all 6 points are real.
* The conic lies in a fixed pencil (1 parameter). Combined with the scaling and switching symmetries, the problem is
  a 1-parameter conic family meeting a cubic. That makes a CAD or discriminant decomposition plausible.

## Files

`derive.py`/`.out`, `identities.py`/`.out`, `reduce.py` (+ `reduce_examples.out`), `crosscheck.py`/`.out`,
`sample.py` (+ `sample_s3.out`), `climb.py` (+ `climb_s11.jsonl`), `indices.py`/`.out`.

Everything ran on 1–2 cores, in about 45 minutes of wall-clock time. No citations were added beyond MNMH
(re-read 2026-10-03 from academicweb.nd.edu/~jhauenst/preprints/mnmh4bus.pdf).

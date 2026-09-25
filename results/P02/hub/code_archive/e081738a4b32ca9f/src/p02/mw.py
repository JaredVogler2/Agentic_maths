#!/usr/bin/env python3
"""Mordell-Weil data and certified coset enumeration on the curve of a rational Diophantine triple.

This module is the elliptic-curve half of the P02 extension engine (``src/p02/extend.py``).
It depends on PARI/GP 2.15 through ``cypari2`` and on ``gmpy2``.  All decisions about
squares are exact integer tests; floating point is only used for height bounds, and there
only with explicit safety margins (see "Numerics" below).

1. The curve and the 2-descent criterion (re-derived here)
-----------------------------------------------------------
Let {a, b, c} be distinct nonzero rationals, and let D be the lcm of the denominators of
ab, ac and bc.  Put

    e1 = -D^2 bc,  e2 = -D^2 ac,  e3 = -D^2 ab          (integers, pairwise distinct)
    E_abc :  Y^2 = (X - e1)(X - e2)(X - e3) = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab),
    k = D^2 abc,   X = k x,   Y = D k y,   P = (0, D^3 abc) = (0, D k).

Then X - e1 = D^2 bc (ax + 1), X - e2 = D^2 ac (bx + 1), X - e3 = D^2 ab (cx + 1), so the
points of E_abc other than O are exactly the (X, Y) = (kx, Dky) with
y^2 = (ax + 1)(bx + 1)(cx + 1).  The model is integral because D^2 bc = D (D bc) etc.

Claim.  For T in E_abc(Q), T != O, with x = X(T)/k:

    T  in  P + 2E(Q)   <=>   ax + 1, bx + 1, cx + 1 are all squares of rationals
                             (0 = 0^2 included).

Proof.  Full 2-descent: the map
    phi(T) = (X - e1, X - e2, X - e3)  in  (Q*/Q*^2)^3,      phi(O) = (1, 1, 1),
with the usual convention at the 2-torsion point T = (e_i, 0): its i-th entry is replaced
by (e_i - e_j)(e_i - e_l), the product of the other two, is a group homomorphism
E(Q) -> (Q*/Q*^2)^3 with kernel exactly 2E(Q) (Silverman, AEC X.1.4).  Hence
T in P + 2E(Q)  <=>  phi(T) = phi(P).  phi(P) = (D^2 bc, D^2 ac, D^2 ab) = (bc, ac, ab).
 * If T is not 2-torsion, all three factors are nonzero, and
   phi(T) = (bc (ax+1), ac (bx+1), ab (cx+1)), which equals (bc, ac, ab) iff ax+1, bx+1,
   cx+1 are nonzero squares.  A zero factor makes T 2-torsion, so this is the claim.
 * If T = (e1, 0), i.e. x = -1/a, then ax + 1 = 0 = 0^2, bx + 1 = (a-b)/a and
   cx + 1 = (a-c)/a.  Here e1 - e2 = D^2 c(a-b) and e1 - e3 = D^2 b(a-c), so
   phi(T) = (bc (a-b)(a-c), c (a-b), b (a-c)).  Comparing with (bc, ac, ab): entries 2 and 3
   agree iff (a-b)/a and (a-c)/a are squares, and then entry 1 agrees automatically,
   since bc(a-b)(a-c) / (bc) = a^2 ((a-b)/a)((a-c)/a).  The same holds for e2 and e3.
 * T = O has no x; O lies in P + 2E(Q) iff P in 2E(Q) iff ab, ac, bc are all squares.
   It never gives an extension, and the enumerator skips it.
So the claim holds for every T != O, including the 2-torsion points, provided 0 counts as
a square (the frozen P02 convention, flagged ZERO_SQUARE; see research/P02_FROZEN_STATEMENT.md).
The tests check both directions numerically on several curves (tests/p02/test_extend.py).

Consequence.  The x != 0 with {a, b, c, x} a Diophantine quadruple (0 allowed as a square)
are exactly the x(T) = X(T)/k, T in (P + 2E(Q)) \\ {O}.  x(T) = x(-T), and x = 0 iff
T = +-P.

2. Parametrising the coset
--------------------------
Assume (A1) the rank is certified: independent points G_1..G_r were found and some proven
upper bound for the rank equals r (this module then sets ``rank_certified``; section 2a),
and (A2) G_1..G_r together with E(Q)_tors generate E(Q), i.e.
E(Q) = (+)_i Z G_i (+) E(Q)_tors.  Write P = sum p_i G_i + t_P with p in Z^r and t_P torsion
(computed and verified exactly by :meth:`TripleMW.coords`).  Then
2E(Q) = { sum 2 m_i G_i + 2s : m in Z^r, s in E_tors }, and

    P + 2E(Q) = { T(v, t) = sum v_i G_i + t :  v in Z^r,  v = p (mod 2),
                                               t in t_P + 2 E(Q)_tors }.

In the notation P + 2 sum n_i G_i + 2s this is v = p + 2n.  The torsion translates
t_P + 2E_tors form a set with |2 E_tors| elements: 1 for Z/2 x Z/2, 2 for Z/2 x Z/4,
3 for Z/2 x Z/6 and 4 for Z/2 x Z/8.  The set is closed under T -> -T (v -> -v), so the
enumerator only visits v that are lexicographically positive in the enumeration order
(the first nonzero of v_r, v_{r-1}, ..., v_1 is > 0), plus v = 0 with every t.

Without (A1)/(A2) the same formula describes the sub-coset P + 2<G, E_tors> of the
subgroup that was found, and everything below is a statement about that sub-coset only.

2a. Finding the generators (rank certification)
-----------------------------------------------
``ellrank(E, effort)`` returns [r, R, s, L]: r <= rank <= R and a list L of independent
points.  The effort is raised (up to ``max_effort``, passing the points found) until
#L = R.  If #L < R after that, the known coset points P and T_y (y in ``extra_x``, e.g. the
other elements of the tuple) are added when numerically independent.  If there are still
too few, and ``isogeny_search`` is on, ``ellisomat(E)`` lists the curves E' isogenous to E,
and ``ellrank(E', effort)`` is run on each (efforts ``effort``..``max_effort``, cheapest
first):
  * rank E'(Q) = rank E(Q) (isogenous curves have the same rank), so every upper bound R'
    is also an upper bound for rank E(Q), and ``rank_upper`` is the minimum over the
    class (the 2-Selmer bounds of isogenous curves can differ).  Before its bound is used,
    each E' must pass a sanity check of ellisomat's output: a_p(E') = a_p(E) at the first
    30 odd primes of good reduction (``_same_ap``; isogenous curves have equal a_p).  A
    curve that fails is not used and is reported in ``isogeny_info``;
  * a point Q in E'(Q) is mapped to E by an isogeny psi: E' -> C (``ellisomat(E')``,
    ``ellisogenyapply``) followed by the isomorphism C -> E, which is computed here
    exactly in short Weierstrass form (x, y) -> (x/u^2, y/u^3) with A_C = u^4 A_E,
    B_C = u^6 B_E.  The image is checked to lie on E (exact).  psi has finite kernel,
    so Q of infinite order gives psi(Q) of infinite order; ellsaturation (below) removes
    any index introduced by psi at primes < Bsat.
The rank is certified (A1) exactly when the number of independent points equals the
minimum upper bound.  PARI's ellrank upper bounds (2-descent) are trusted.  ``setrand``
is called with ``rand_seed`` before every ellrank call, so the whole construction is
deterministic for a fixed PARI version and input.

3. Heights and coverage
-----------------------
PARI normalisation: hhat(T) = ellheight(E, T), roughly log max(|num X|, |den X|) + O(1),
with bilinear form <S, T> = ellheight(E, S, T) and <T, T> = hhat(T).  Torsion does not
change heights, so hhat(T(v, t)) = v^T H v with H = (<G_i, G_j>), the height pairing
matrix, which is positive definite.

Exact inequality used for a box |v_i| <= L_i:
    |v_i| = |<H^{-1} e_i, v>_H| <= sqrt((H^{-1})_ii) * sqrt(v^T H v)       (Cauchy-Schwarz),
so hhat(T) < (L_i+1)^2 / (H^{-1})_ii for every i implies |v_i| < L_i + 1 for every i, i.e.
T is in the box.  Since (H^{-1})_ii <= 1/lambda_min(H), the (weaker) eigenvalue form
    hhat(T) < lambda_min(H) (min_i L_i + 1)^2   =>   |v|_inf <= |v|_2 < min_i L_i + 1
also holds.  Both radii are available (``box_radius``: the sharp one and the eigenvalue
one).  An ellipsoid region {v : v^T H v <= B} is also supported; it is enumerated with the
Fincke-Pohst decomposition v^T H v = sum_i R_ii (v_i + sum_{j>i} R_ij v_j)^2 (computed here
at 256 bits), and covers every coset point of height <= B directly.  It visits fewer
points than a box.  The smallest box containing the ellipsoid has L_i = sqrt(B (H^{-1})_ii),
and the volume ratio ellipsoid / box is exactly

    V_r / (2^r sqrt(det H * prod_i (H^{-1})_ii))  <=  V_r / 2^r,     V_r = pi^{r/2}/Gamma(r/2+1),

with equality iff H is diagonal (Hadamard: det H^{-1} <= prod_i (H^{-1})_ii).  The upper
bound V_r / 2^r is 0.31 for r = 4, 0.16 for r = 5 and 0.08 for r = 6; on the seed curves of
the benchmark (uniform boxes |v_i| <= L against the ellipsoid of the same certified radius)
the measured ratios are about 0.16, 0.05 and 0.02 (EXTEND_README.md, Performance).

Lattice statement vs coverage claim.  "Every point of P + 2<G, E_tors> with hhat <= rho is
visited" (the *lattice* or *region* radius rho) is always true of the enumeration.  It is a
coverage claim for the whole coset P + 2E(Q) only under (A1) and (A2) (and (A3) below):
if the rank is not certified, E(Q) may contain points of infinite order outside
<G, E_tors>, at any height, and nothing beyond the torsion points is covered.  So
``box_radius`` returns (0, 0) for an uncertified rank unless ``lattice_only`` is set, and
extend.py reports a coverage radius only for certified, complete runs.  For r = 0 the
sub-coset is finite and is visited completely: the lattice radius is +inf, and it is a
coverage claim only when rank 0 is certified.

Coverage statement (certified runs): every T in P + 2E(Q), T != O, with hhat(T) <= radius
is visited up to sign.  Assumptions: (A1), (A2), and (A3), that PARI's heights are
accurate to the working precision (256 bits).  The margins below absorb any error far
above that level.  (A2) is only partly certified: ``ellsaturation(E, V, Bsat)`` guarantees
that the index [E(Q) : <G, E_tors>] has no prime factor < Bsat, and Bsat is recorded.
An index divisible only by primes >= Bsat is not excluded (no index bound is computed
here).

4. Independent 2-saturation check (phi-rank)
--------------------------------------------
phi (section 1) is injective on E(Q)/2E(Q), and E_tors = Z/2 x Z/2m has E_tors/2E_tors of
F_2-dimension 2 (E_abc has full rational 2-torsion).  For the subgroup
Lambda = <G_1..G_r, E_tors> this gives

    dim_F2 phi(Lambda) = dim Lambda/(Lambda cap 2E(Q)) = r + 2   <=>   Lambda is 2-saturated
                                                                        (2Q in Lambda => Q in Lambda).

``phi_rank`` computes dim phi(Lambda) exactly: a set of vectors of (Q*/Q*^2)^3 is dependent
iff some nonempty subset product is a square in all three entries, which is tested with
integer square tests on the incrementally built subset products (no factorisation).  This
re-proves ellsaturation's claim at p = 2, the most likely index, with different code; the
constructor raises AssertionError if the two disagree.  With (A1) it proves
Lambda + 2E(Q) = E(Q), i.e. the index [E(Q) : Lambda] is odd.

Numerics.  H, H^{-1}, lambda_min and the Fincke-Pohst form are computed at 256 bits
and then rounded to Python floats.  Radii are multiplied by (1 - 1e-9).  Ellipsoid
bounds are enlarged by a relative 1e-9 plus an absolute 1e-9, so the enumerated set
contains the true region.

Usage (smoke test; prints the MW data of the curve of {1, 3, 8}):
    python3 -m src.p02.mw 1 3 8
    python3 -m src.p02.mw 521/92 -2100/11983 11799/2084     # rank 1, generator via the isogeny class
"""
from __future__ import annotations

import math
import numbers
import sys
from fractions import Fraction
from math import gcd, lcm
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

import gmpy2

HEIGHT_BITS = 256          # PARI precision (bits) used for all height computations
RADIUS_SAFETY = 1e-9       # relative shrink of reported radii / enlargement of ellipsoids


def new_pari(max_stack: int = 2 * 10 ** 9):
    """A cypari2.Pari() whose stack may grow on demand up to ``max_stack`` bytes."""
    import cypari2

    pari = cypari2.Pari()
    try:
        pari.default("parisizemax", str(max_stack))
    except Exception:  # pragma: no cover - already set / not supported
        pass
    return pari


_PARI = None


def default_pari():
    """Module-level shared PARI instance (created on first use)."""
    global _PARI
    if _PARI is None:
        _PARI = new_pari()
    return _PARI


def gen_to_fraction(g) -> Fraction:
    """Exact PARI t_INT / t_FRAC -> Fraction (binary conversion, no str limits)."""
    return Fraction(int(g.numerator()), int(g.denominator()))


def fraction_to_gen(pari, q):
    q = Fraction(q)
    return pari(q.numerator) / pari(q.denominator)


def is_rational_square(q: Fraction) -> bool:
    """Exact: reduced n/d (d > 0) is a square iff n >= 0 and n, d are perfect squares."""
    q = Fraction(q)
    return q.numerator >= 0 and gmpy2.is_square(q.numerator) and gmpy2.is_square(q.denominator)


def json_float(v):
    """Float for JSON: None stays None, +-inf becomes the string "inf"/"-inf" (strict JSON)."""
    if v is None:
        return None
    v = float(v)
    if math.isinf(v):
        return "inf" if v > 0 else "-inf"
    if math.isnan(v):
        return "nan"
    return v


def triple_model(a, b, c) -> Tuple[List[int], int, Fraction]:
    """(ainvs, D, k) of the integral monic model Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab).

    ainvs = [0, a2, 0, a4, a6] (Python ints), D = lcm of denominators of ab, ac, bc,
    k = D^2 abc (so X = k x, Y = D k y, and P = (0, D k)).
    """
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    if 0 in (a, b, c) or len({a, b, c}) != 3:
        raise ValueError("need three distinct nonzero rationals")
    D = lcm((a * b).denominator, (a * c).denominator, (b * c).denominator)
    e = [D * D * b * c, D * D * a * c, D * D * a * b]
    assert all(v.denominator == 1 for v in e)
    e = [int(v) for v in e]
    a2 = e[0] + e[1] + e[2]
    a4 = e[0] * e[1] + e[0] * e[2] + e[1] * e[2]
    a6 = e[0] * e[1] * e[2]
    return [0, a2, 0, a4, a6], D, D * D * a * b * c


# ---------------------------------------------------------------------------- isogeny helpers
def _short_form(ell) -> Optional[Tuple[Fraction, Fraction, Fraction]]:
    """(a2, A, B) for a curve y^2 = x^3 + a2 x^2 + a4 x + a6 (a1 = a3 = 0), with
    y^2 = x_s^3 + A x_s + B for x_s = x + a2/3; None if a1 or a3 is nonzero."""
    a1, a2, a3, a4, a6 = (gen_to_fraction(ell[i]) for i in range(5))
    if a1 != 0 or a3 != 0:
        return None
    A = a4 - a2 * a2 / 3
    B = a6 - a2 * a4 / 3 + 2 * a2 ** 3 / 27
    return a2, A, B


def _rational_sqrt(q: Fraction) -> Optional[Fraction]:
    q = Fraction(q)
    if q <= 0 or not (gmpy2.is_square(q.numerator) and gmpy2.is_square(q.denominator)):
        return None
    return Fraction(int(gmpy2.isqrt(q.numerator)), int(gmpy2.isqrt(q.denominator)))


def _isomorphism_scale(target, other) -> Optional[Fraction]:
    """u in Q* with A_other = u^4 A_target and B_other = u^6 B_target (short forms), or None.

    Only j != 0, 1728 is handled (A, B nonzero); ellisomat assumes no CM anyway.
    """
    _, A1, B1 = target
    _, A2, B2 = other
    if 0 in (A1, B1, A2, B2):
        return None
    u2 = (B2 / B1) / (A2 / A1)
    if u2 <= 0 or u2 * u2 != A2 / A1 or u2 ** 3 != B2 / B1:
        return None
    return _rational_sqrt(u2)


def _sq_mul(a: int, b: int) -> int:
    """a*b divided by gcd(a, b)^2: the same class in Q*/Q*^2, smaller integers."""
    g = gcd(a, b)
    return (a // g) * (b // g)


def _is_square_class_trivial(v: Sequence[int]) -> bool:
    return all(c > 0 and gmpy2.is_square(c) for c in v)


class TripleMW:
    """Mordell-Weil data of E_abc (module docstring, section 1) and coset enumeration.

    Attributes (all deterministic for fixed input, parameters and PARI version):
      a, b, c, D, k, ainvs, E (PARI ell), P (PARI point (0, D k))
      rank_lower, rank_upper  bounds on rank E(Q): max / min over ellrank on E and, if the
                    isogeny search ran, on the curves isogenous to E (section 2a)
      rank_certified  r == rank_upper (A1);  rank_effort, sha_info (ellrank's s on E)
      points_added  names of points added to ellrank's own points on E (P, extra_x,
                    "isogenous curve i (degree d)")
      isogeny_info  None, or a dict describing the isogeny-class search
      gens          LLL-reduced saturated generators (PARI points); r = len(gens)
      saturation_bound  Bsat: index [E(Q) : <gens, tors>] has no prime factor < Bsat
      phi_rank      dim_F2 phi(<gens, tors>) (section 4); always r + 2 (else AssertionError)
      torsion_structure, torsion (list of PARI points, torsion[0] = O), torsion_gens
      H (float matrix), Hinv_diag, lambda_min, regulator
      p_coords, tP_index    P = sum p_i G_i + torsion[tP_index]
      coset_torsion        indices of t_P + 2 E_tors (sorted, deduplicated)
      rand_seed, effort, max_effort, extra_x, isogeny_search   (the parameters)
    """

    def __init__(self, a, b, c, pari=None, saturation_bound: int = 1000, effort: int = 0,
                 max_effort: int = 3, extra_x: Sequence = (), rand_seed: int = 1,
                 isogeny_search: bool = True):
        self.pari = pari = pari if pari is not None else default_pari()
        self.a, self.b, self.c = Fraction(a), Fraction(b), Fraction(c)
        self.ainvs, self.D, self.k = triple_model(self.a, self.b, self.c)
        self.E = E = pari.ellinit(self.ainvs)
        self.P = pari([0, self.D * self.k])
        if not pari.ellisoncurve(E, self.P):
            raise AssertionError("P = (0, D^3 abc) not on the curve")
        self.rand_seed, self.effort, self.max_effort = int(rand_seed), int(effort), int(max_effort)
        self.extra_x = [Fraction(x) for x in extra_x]
        self.isogeny_search = bool(isogeny_search)
        D2 = self.D * self.D
        self._roots = [int(-D2 * self.b * self.c), int(-D2 * self.a * self.c),
                       int(-D2 * self.a * self.b)]            # e1, e2, e3

        # --- rank (2-descent) ---------------------------------------------------------
        # ellrank returns [r, R, s, L]: r <= rank <= R, and L independent points.  r may
        # exceed #L (PARI can deduce r from parity/Sha information without finding all
        # points), so we raise the effort, passing the points found, until #L = R.
        # PARI's ellrank is randomised; reset the generator so that the output (points,
        # hence the metadata) does not depend on earlier calls in this process.
        pari.setrand(self.rand_seed)
        eff = self.effort
        rk = pari.ellrank(E, eff)
        while len(rk[3]) < int(rk[1]) and eff < self.max_effort:
            eff += 1
            rk = pari.ellrank(E, eff, rk[3])
        self.rank_lower, self.rank_upper = int(rk[0]), int(rk[1])
        self.sha_info = int(rk[2])
        self.rank_effort = eff
        pts = list(rk[3])
        # If ellrank found fewer points than its upper bound, try the known points of the
        # coset: P itself and the points of ``extra_x`` (e.g. the other tuple elements).
        self.points_added: List[str] = []
        if len(pts) < self.rank_upper:
            cands = [("P", self.P)]
            for x in self.extra_x:
                Tx = self.point_from_x(x)
                if Tx is not None:
                    cands.append((str(x), Tx))
            for name, Q in cands:
                if len(pts) >= self.rank_upper:
                    break
                if self._independent(pts + [Q]):
                    pts.append(Q)
                    self.points_added.append(name)
        # Still too few: the isogeny class (module docstring, section 2a).
        self.isogeny_info: Optional[dict] = None
        if len(pts) < self.rank_upper and self.isogeny_search:
            pts = self._isogeny_class_search(pts)
        self.r = r = len(pts)
        if self.rank_lower > self.rank_upper or r > self.rank_upper:
            raise AssertionError("inconsistent rank data: bounds [%d, %d], %d independent points"
                                 % (self.rank_lower, self.rank_upper, r))
        # certified: r independent points and an upper bound r, so rank = r
        self.rank_certified = r == self.rank_upper

        # --- torsion --------------------------------------------------------------------
        tors = pari.elltors(E)
        self.torsion_structure = [int(v) for v in tors[1]]
        self.torsion_gens = list(tors[2])
        self.torsion = self._all_torsion(tors)
        self._tkey = {self._key(T): i for i, T in enumerate(self.torsion)}
        if len(self._tkey) != int(tors[0]):
            raise AssertionError("torsion enumeration failed")

        # --- saturation + LLL -------------------------------------------------------------
        self.saturation_bound = int(saturation_bound)
        gens = list(pari.ellsaturation(E, pts, self.saturation_bound)) if r else []
        if r:
            H0 = pari.ellheightmatrix(E, gens, precision=HEIGHT_BITS)
            U = pari.qflllgram(H0)
            gens = [self._lincomb(gens, [int(U[i, j]) for i in range(r)]) for j in range(r)]
        self.gens = gens

        # --- independent 2-saturation check (section 4) ----------------------------------
        self.phi_rank = self.phi_rank_of(self.gens)
        self.phi_rank_expected = r + sum(1 for n in self.torsion_structure if n % 2 == 0)
        if self.phi_rank != self.phi_rank_expected:
            raise AssertionError("2-saturation check failed: dim phi(<G, tors>) = %d, expected %d"
                                 % (self.phi_rank, self.phi_rank_expected))

        # --- heights ---------------------------------------------------------------------
        if r:
            Hp = pari.ellheightmatrix(E, gens, precision=HEIGHT_BITS)
            self._Hpari = Hp
            self.H = [[float(Hp[i, j]) for j in range(r)] for i in range(r)]
            Hinv = Hp ** -1
            self.Hinv_diag = [float(Hinv[i, i]) for i in range(r)]
            eig = pari.qfjacobi(Hp, precision=HEIGHT_BITS)[0]
            self.lambda_min = float(min(eig[i] for i in range(r)))
            self.regulator = float(pari.matdet(Hp))
            self._gauss = self._fincke_pohst_form(Hp, r)
            if not (self.lambda_min > 0 and all(self._gauss[i][i] > 0 for i in range(r))):
                raise AssertionError("height matrix not positive definite")
        else:
            self._Hpari = None
            self.H, self.Hinv_diag, self.lambda_min, self.regulator = [], [], float("inf"), 1.0
            self._gauss = []

        # --- P in coordinates, coset torsion ------------------------------------------
        self.p_coords, self.tP_index = self.coords(self.P)
        tP = self.torsion[self.tP_index]
        cos = set()
        for s in self.torsion:
            t = pari.elladd(E, tP, pari.ellmul(E, s, 2))
            cos.add(self._tkey[self._key(t)])
        self.coset_torsion = sorted(cos)
        self._mult_cache: Dict[Tuple[int, int], object] = {}

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _key(T) -> str:
        return str(T)

    @staticmethod
    def _fincke_pohst_form(Hp, r: int) -> List[List[float]]:
        """Upper-triangular square completion of v^T H v (Fincke-Pohst), at PARI precision.

        Returns R with v^T H v = sum_i R[i][i] (v_i + sum_{j>i} R[i][j] v_j)^2.  (PARI's
        qfgaussred pivots and is not of this shape, so it is not used.)  The identity is
        re-checked in the tests.
        """
        Q = [[Hp[i, j] for j in range(r)] for i in range(r)]
        for i in range(r):
            for j in range(i + 1, r):
                Q[j][i] = Q[i][j]
                Q[i][j] = Q[i][j] / Q[i][i]
            for k in range(i + 1, r):
                for l in range(k, r):
                    Q[k][l] = Q[k][l] - Q[k][i] * Q[i][l]
        return [[float(Q[i][j]) if j >= i else 0.0 for j in range(r)] for i in range(r)]

    def _independent(self, pts) -> bool:
        """Numerical independence test: det(height matrix) / prod(diagonal) > 1e-40 (256 bits).

        Dependent points give a determinant at the 1e-70 level; this is only used to add
        candidate points when ellrank found too few, and saturation plus the exact coords
        check validate the final basis.
        """
        H = self.pari.ellheightmatrix(self.E, pts, precision=HEIGHT_BITS)
        n = len(pts)
        diag = 1.0
        for i in range(n):
            diag *= float(H[i, i])
        return diag > 1e-20 and float(self.pari.matdet(H)) > 1e-40 * diag

    def _isogeny_class_search(self, pts: list) -> list:
        """Rank bounds and points from the curves isogenous to E (module docstring, 2a).

        Mutates rank_lower / rank_upper / points_added, fills isogeny_info, returns the
        enlarged list of independent points on E.
        """
        pari, E = self.pari, self.E
        info: dict = {"status": "ok", "class_size": None, "curves": []}
        self.isogeny_info = info
        try:
            iso = pari.ellisomat(E)
            L, M = iso[0], iso[1]
        except Exception as ex:  # e.g. CM (ellisomat assumes no CM), PARI errors
            info["status"] = "ellisomat failed: %s" % str(ex)[:200]
            return pts
        info["class_size"] = len(L)
        target = _short_form(E)
        curves = [{"index": i, "degree": int(M[0, i]), "E": pari.ellinit(L[i][0]), "rk": None,
                   "effort": None, "back": None, "added": 0, "ap_check": None}
                  for i in range(1, len(L))]
        # Sanity check of ellisomat's output before any upper bound of E' is used: isogenous
        # curves have the same a_p at every prime of good reduction.  A curve that fails is
        # not used at all (neither its bound nor its points) and is reported.
        for cv in curves:
            cv["ap_check"] = self._same_ap(cv["E"])
        bad = [cv["index"] for cv in curves if not cv["ap_check"]]
        if bad:
            info["status"] = "ok, except a_p mismatch (curves not used): %s" % bad
        usable = [cv for cv in curves if cv["ap_check"]]
        for eff in range(self.effort, self.max_effort + 1):
            for cv in usable:
                if len(pts) >= self.rank_upper:
                    break
                prev = cv["rk"]
                if prev is not None and len(prev[3]) >= int(prev[1]):
                    continue                          # all of this curve's points found
                pari.setrand(self.rand_seed)
                rk = pari.ellrank(cv["E"], eff) if prev is None else pari.ellrank(cv["E"], eff, prev[3])
                cv["rk"], cv["effort"] = rk, eff
                self.rank_upper = min(self.rank_upper, int(rk[1]))
                self.rank_lower = max(self.rank_lower, int(rk[0]))
                for Q in rk[3]:
                    if len(pts) >= self.rank_upper:
                        break
                    T = self._from_isogenous(cv, Q, target)
                    if T is not None and self._independent(pts + [T]):
                        pts.append(T)
                        cv["added"] += 1
                        self.points_added.append("isogenous curve %d (degree %d)"
                                                 % (cv["index"], cv["degree"]))
            if len(pts) >= self.rank_upper:
                break
        info["curves"] = [{"index": cv["index"], "degree": cv["degree"],
                           "ellrank": None if cv["rk"] is None else [int(cv["rk"][0]), int(cv["rk"][1])],
                           "points_found": 0 if cv["rk"] is None else len(cv["rk"][3]),
                           "effort": cv["effort"], "points_added": cv["added"],
                           "ap_check": cv["ap_check"]} for cv in curves]
        return pts

    def _same_ap(self, E2, nprimes: int = 30) -> bool:
        """a_p(E2) == a_p(E) for the first ``nprimes`` odd primes of good reduction of both.

        Isogenous curves over Q have equal a_p at every prime of good reduction, so a
        mismatch proves E2 is not isogenous to E.  (Agreement at finitely many primes is a
        sanity check of ellisomat's output, not a proof of isogeny; PARI is trusted, as for
        ellrank.)
        """
        pari = self.pari
        disc = abs(int(self.E[11])) * abs(int(E2[11]))
        p, n = 2, 0
        while n < nprimes:
            p = int(pari.nextprime(p + 1))
            if disc % p == 0:
                continue
            if int(pari.ellap(self.E, p)) != int(pari.ellap(E2, p)):
                return False
            n += 1
        return True

    def _from_isogenous(self, cv: dict, Q, target) -> Optional[object]:
        """Image on E of a point Q of the isogenous curve cv["E"], or None (exact, verified)."""
        pari, E = self.pari, self.E
        if cv["back"] is None:
            back = []
            try:
                for ent in pari.ellisomat(cv["E"])[0]:
                    sf = _short_form(pari.ellinit(ent[0]))
                    if sf is None:
                        continue
                    u = _isomorphism_scale(target, sf)
                    if u is not None:
                        back.append((ent[1], sf[0], u))
            except Exception:
                back = []
            cv["back"] = back
        for f, a2C, u in cv["back"]:
            try:
                R = pari.ellisogenyapply(f, Q)
            except Exception:
                continue
            if len(R) == 1:
                continue
            xs = gen_to_fraction(R[0]) + a2C / 3            # short model of C
            ys = gen_to_fraction(R[1])
            X = xs / (u * u) - target[0] / 3                   # short model of E, then E
            Y = ys / (u * u * u)
            T = pari([fraction_to_gen(pari, X), fraction_to_gen(pari, Y)])
            if pari.ellisoncurve(E, T):
                return T
        return None

    def _all_torsion(self, tors) -> list:
        pari, E = self.pari, self.E
        cyc = [int(v) for v in tors[1]]
        gens = list(tors[2])
        pts = [pari([0])]
        if not cyc:
            return pts
        pts = []
        if len(cyc) == 1:
            for i in range(cyc[0]):
                pts.append(pari.ellmul(E, gens[0], i))
        else:
            for i in range(cyc[0]):
                A = pari.ellmul(E, gens[0], i)
                for j in range(cyc[1]):
                    pts.append(pari.elladd(E, A, pari.ellmul(E, gens[1], j)))
        # O first, then the rest in PARI order
        pts.sort(key=lambda T: 0 if len(T) == 1 else 1)
        return pts

    def _lincomb(self, pts, coeffs):
        pari, E = self.pari, self.E
        R = pari([0])
        for P_, n in zip(pts, coeffs):
            if n:
                R = pari.elladd(E, R, pari.ellmul(E, P_, n))
        return R

    def mult(self, i: int, m: int):
        """m * G_i (cached)."""
        key = (i, m)
        v = self._mult_cache.get(key)
        if v is None:
            v = self.pari.ellmul(self.E, self.gens[i], m)
            self._mult_cache[key] = v
        return v

    def point_of(self, v: Sequence[int], t_index: int = 0):
        """sum v_i G_i + torsion[t_index] (exact)."""
        R = self._lincomb(self.gens, v)
        return self.pari.elladd(self.E, R, self.torsion[t_index])

    # ------------------------------------------------------------------ 2-descent map
    def phi(self, T) -> Tuple[int, int, int]:
        """phi(T) (module docstring, section 1) as three nonzero integers, each in the same
        class of Q*/Q*^2 as the corresponding entry (n/d is represented by n*d)."""
        if len(T) == 1:
            return (1, 1, 1)
        X = gen_to_fraction(T[0])
        e = self._roots
        out = []
        for i in range(3):
            d = X - e[i]
            if d == 0:                                # T = (e_i, 0): product of the other two
                j, l = [m for m in range(3) if m != i]
                d = Fraction((e[i] - e[j]) * (e[i] - e[l]))
            out.append(d.numerator * d.denominator)
        return tuple(out)

    def phi_rank_of(self, points: Sequence) -> int:
        """dim_F2 of the span of phi(points) and phi(torsion generators) (section 4).

        A new vector is independent of the current ones iff no product of it with a subset
        product of the current basis is a square in all three entries; the list of all
        subset products (2^rank entries) is kept, reduced by gcd^2 (exact, no factoring).
        """
        vecs = [self.phi(T) for T in points] + [self.phi(T) for T in self.torsion_gens]
        products: List[Tuple[int, int, int]] = [(1, 1, 1)]
        rank = 0
        for v in vecs:
            if any(_is_square_class_trivial([_sq_mul(p[i], v[i]) for i in range(3)])
                   for p in products):
                continue
            products = products + [tuple(_sq_mul(p[i], v[i]) for i in range(3)) for p in products]
            rank += 1
        return rank

    # ------------------------------------------------------------------ x <-> points
    def point_from_x(self, x, sign: int = 1):
        """The point (k x, +-D k y) with y^2 = (ax+1)(bx+1)(cx+1), or None if y is irrational."""
        x = Fraction(x)
        f = (self.a * x + 1) * (self.b * x + 1) * (self.c * x + 1)
        if f < 0 or not (gmpy2.is_square(f.numerator) and gmpy2.is_square(f.denominator)):
            return None
        y = Fraction(int(gmpy2.isqrt(f.numerator)), int(gmpy2.isqrt(f.denominator)))
        X, Y = self.k * x, self.D * self.k * y * (1 if sign >= 0 else -1)
        T = self.pari([fraction_to_gen(self.pari, X), fraction_to_gen(self.pari, Y)])
        if not self.pari.ellisoncurve(self.E, T):
            raise AssertionError("point_from_x: (kx, Dky) not on the curve")
        return T

    def x_of(self, T) -> Optional[Fraction]:
        """x = X(T)/k, or None for T = O."""
        if len(T) == 1:
            return None
        return gen_to_fraction(T[0]) / self.k

    def in_coset_by_squares(self, x) -> bool:
        """Right-hand side of the 2-descent claim: ax+1, bx+1, cx+1 all rational squares."""
        x = Fraction(x)
        return all(is_rational_square(y * x + 1) for y in (self.a, self.b, self.c))

    # ------------------------------------------------------------------ heights / coords
    def height(self, T) -> float:
        if len(T) == 1:
            return 0.0
        return float(self.pari.ellheight(self.E, T, precision=HEIGHT_BITS))

    def quad(self, v: Sequence[int]) -> float:
        """v^T H v (float)."""
        r = self.r
        return sum(self.H[i][j] * v[i] * v[j] for i in range(r) for j in range(r))

    def coords(self, T) -> Tuple[List[int], int]:
        """(v, t_index) with T = sum v_i G_i + torsion[t_index], verified exactly.

        v is found by solving H v = (<T, G_j>)_j at 256 bits and rounding; the
        decomposition is then checked by exact point arithmetic.  Raises ValueError if T
        is not in <G> + E_tors (e.g. if the generators are not saturated at some prime).
        """
        pari, E, r = self.pari, self.E, self.r
        if r:
            w = pari.matrix(r, 1, [pari.ellheight(E, T, g, precision=HEIGHT_BITS) for g in self.gens])
            sol = pari.matsolve(self._Hpari, w)
            v = []
            for i in range(r):
                z = float(sol[i, 0])
                n = int(round(z))
                if abs(z - n) > 1e-6:
                    raise ValueError("point is not in the lattice spanned by the generators "
                                     "(coordinate %r)" % z)
                v.append(n)
        else:
            v = []
        rest = pari.ellsub(E, T, self._lincomb(self.gens, v))
        idx = self._tkey.get(self._key(rest))
        if idx is None:
            raise ValueError("T - sum v_i G_i is not torsion")
        return v, idx

    # ------------------------------------------------------------------ coverage
    def _box_bounds(self, L) -> List[int]:
        Ls = [int(L)] * self.r if isinstance(L, numbers.Integral) else [int(v) for v in L]
        if len(Ls) != self.r:
            raise ValueError("box needs %d bounds" % self.r)
        return Ls

    def box_radius(self, L, lattice_only: bool = False) -> Tuple[float, float]:
        """(sharp, eigenvalue) height radii of the box |v_i| <= L_i (L an integer or a list).

        Lattice statement (always true; module docstring, section 3): every point of the
        enumerated sub-coset P + 2<G, E_tors> with hhat <= sharp has |v_i| <= L_i for all i,
        and likewise for hhat <= eigenvalue radius.  sharp = min_i (L_i+1)^2 / (H^{-1})_ii,
        eigenvalue = lambda_min (min_i L_i + 1)^2, both times (1 - 1e-9).  For r = 0 the
        sub-coset is finite and inside every box: (inf, inf).

        These are coverage radii for the whole coset P + 2E(Q) only when the rank is
        certified (A1) (and under (A2), (A3)).  With ``lattice_only=False`` (the default) an
        uncertified rank therefore gives (0.0, 0.0): points of infinite order outside
        <G, E_tors> may have any height, and only the torsion points of the coset
        (hhat = 0) are known to be visited.  ``lattice_only=True`` returns the lattice radii
        regardless.
        """
        if not (self.rank_certified or lattice_only):
            return 0.0, 0.0
        if self.r == 0:
            return float("inf"), float("inf")
        Ls = self._box_bounds(L)
        sharp = min((Li + 1) ** 2 / h for Li, h in zip(Ls, self.Hinv_diag))
        eig = self.lambda_min * (min(Ls) + 1) ** 2
        s = 1 - RADIUS_SAFETY
        return sharp * s, eig * s

    def box_for_radius(self, B: float) -> List[int]:
        """Smallest per-coordinate box L_i with every coset point of height <= B inside.

        L_i = floor(sqrt(B (H^{-1})_ii (1 + 1e-9))); then (L_i + 1)^2 / (H^{-1})_ii > B.
        """
        return [int(math.floor(math.sqrt(B * h * (1 + RADIUS_SAFETY)))) for h in self.Hinv_diag]

    # ------------------------------------------------------------------ enumeration
    def enumerate_coset(self, region: str, bound, counter: Optional[dict] = None
                        ) -> Iterator[Tuple[object, Tuple[int, ...], int]]:
        """Yield (T, v, t_index) for the coset points T = sum v_i G_i + t in a region.

        region = "box": bound is L (an integer) or a list L_i; visits |v_i| <= L_i.
        region = "ellipsoid": bound is B; visits a superset of {v : v^T H v <= B}.
        Only v = p (mod 2), t in coset_torsion; only lexicographically positive v in the
        order (v_r, ..., v_1), plus v = 0 (every t).  T = O is yielded as well; callers
        skip it.  counter["points"] (if given) is incremented per yielded point.
        Points are built incrementally: one elladd per point in the innermost loop.
        """
        pari, E, r = self.pari, self.E, self.r
        p = self.p_coords
        tors = [self.torsion[i] for i in self.coset_torsion]
        tidx = list(self.coset_torsion)
        O = pari([0])
        if counter is None:
            counter = {}
        counter.setdefault("points", 0)

        if region == "box":
            Ls = self._box_bounds(bound)
        elif region == "ellipsoid":
            B = float(bound) * (1 + RADIUS_SAFETY) + RADIUS_SAFETY
            R = self._gauss
        else:
            raise ValueError(region)

        v = [0] * r
        step = [self.mult(i, 2) for i in range(r)]

        def parity_range(lo_f: float, hi_f: float, par: int, nonneg: bool) -> Tuple[int, int]:
            lo = math.ceil(lo_f)
            hi = math.floor(hi_f)
            if nonneg and lo < 0:
                lo = 0
            if (lo - par) % 2:
                lo += 1
            if (hi - par) % 2:
                hi -= 1
            return lo, hi

        def interval(j: int, rem: float, sign_free: bool) -> Tuple[int, int, float]:
            """Range of v_j (with parity p_j); for the ellipsoid also the centre c_j."""
            if region == "box":
                lo, hi = parity_range(-Ls[j], Ls[j], p[j] % 2, sign_free)
                return lo, hi, 0.0
            cj = sum(R[j][i] * v[i] for i in range(j + 1, r))
            if rem < 0:
                return 1, 0, cj
            w = math.sqrt(rem / R[j][j]) * (1 + RADIUS_SAFETY) + RADIUS_SAFETY
            lo, hi = parity_range(-cj - w, -cj + w, p[j] % 2, sign_free)
            return lo, hi, cj

        def emit(T0):
            for T_, ti in zip(tors, tidx):
                T = T0 if len(T_) == 1 else pari.elladd(E, T0, T_)
                counter["points"] += 1
                yield T, tuple(v), ti

        if r == 0:
            yield from emit(O)
            return

        # recursive descent j = r-1 (outermost) ... 0 (innermost)
        def rec(j: int, base, rem: float, sign_free: bool):
            lo, hi, cj = interval(j, rem, sign_free)
            if lo > hi:
                return
            if j == 0:
                T = pari.elladd(E, base, self.mult(0, lo)) if lo else base
                for val in range(lo, hi + 1, 2):
                    # sign_free forces lo >= 0; val == 0 with sign_free is v = 0 (all t)
                    v[0] = val
                    yield from emit(T)
                    if val + 2 <= hi:
                        T = pari.elladd(E, T, step[0])
                v[0] = 0
                return
            T = pari.elladd(E, base, self.mult(j, lo)) if lo else base
            for val in range(lo, hi + 1, 2):
                v[j] = val
                if region == "ellipsoid":
                    rem2 = rem - R[j][j] * (val + cj) ** 2
                else:
                    rem2 = 0.0
                yield from rec(j - 1, T, rem2, sign_free and val == 0)
                if val + 2 <= hi:
                    T = pari.elladd(E, T, step[j])
            v[j] = 0

        rem0 = B if region == "ellipsoid" else 0.0
        yield from rec(r - 1, O, rem0, True)

    # ------------------------------------------------------------------ metadata
    def metadata(self) -> dict:
        """JSON-safe description of the curve and the MW data (strict JSON: no inf/nan)."""
        def pt(T):
            return None if len(T) == 1 else [str(T[0]), str(T[1])]
        return {
            "triple": [str(self.a), str(self.b), str(self.c)],
            "model": "Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab), X = D^2 abc x",
            "ainvs": [str(v) for v in self.ainvs],
            "D": self.D, "k": str(self.k),
            "P": pt(self.P),
            "rank_lower": self.rank_lower, "rank_upper": self.rank_upper,
            "rank_certified": self.rank_certified, "rank_effort": self.rank_effort,
            "independent_points_found": self.r, "points_added_to_ellrank": self.points_added,
            "ellrank_s": self.sha_info,
            "rand_seed": self.rand_seed, "effort": self.effort, "max_effort": self.max_effort,
            "extra_x": [str(x) for x in self.extra_x],
            "isogeny_search": self.isogeny_search,
            "isogeny_info": self.isogeny_info,
            "generators": [pt(g) for g in self.gens],
            "generator_heights": [self.H[i][i] for i in range(self.r)],
            "height_matrix": self.H,
            "lambda_min": json_float(self.lambda_min),
            "Hinv_diag": self.Hinv_diag,
            "regulator": self.regulator,
            "torsion_structure": self.torsion_structure,
            "torsion_points": [pt(T) for T in self.torsion],
            "saturation_bound": self.saturation_bound,
            "saturation_meaning": "index [E(Q):<G,E_tors>] has no prime factor < saturation_bound",
            "phi_rank": self.phi_rank, "phi_rank_expected": self.phi_rank_expected,
            "phi_rank_meaning": "dim_F2 phi(<G,E_tors>) = r + 2: <G,E_tors> is 2-saturated "
                                "(independent of ellsaturation); with a certified rank the "
                                "index [E(Q):<G,E_tors>] is odd",
            "P_coords": self.p_coords, "P_torsion_index": self.tP_index,
            "coset_torsion_indices": self.coset_torsion,
            "pari_version": str(self.pari("version()")),
        }


def main(argv: Sequence[str]) -> int:
    xs = [Fraction(s) for s in argv[:3]] if len(argv) >= 3 else [Fraction(1), Fraction(3), Fraction(8)]
    mw = TripleMW(*xs)
    md = mw.metadata()
    for key in ("triple", "ainvs", "rank_lower", "rank_upper", "rank_certified", "points_added_to_ellrank",
                "torsion_structure", "generators", "generator_heights", "lambda_min", "regulator",
                "phi_rank", "P_coords", "P_torsion_index", "coset_torsion_indices", "saturation_bound"):
        print("%-24s %s" % (key, md[key]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

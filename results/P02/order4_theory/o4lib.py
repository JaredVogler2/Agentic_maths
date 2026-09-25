#!/usr/bin/env python3
"""Exact helpers for research/P02_ORDER4.md (order-4 R-cycles).  Fractions only, except
where PARI is used for curves (ranks, torsion, a_p); PARI is imported lazily.

Notation (see the note).  A triple T = {a, b, c}; E_T : y^2 = (ax+1)(bx+1)(cx+1) (the
"E_abc model"), S = (0, 1), R = (1/abc, rst/abc), T_v = (-1/v, 0).  An *order-4 label*
of T is an element A of T with 2R = T_A, i.e. (1+BC)^2 = BC(A-B)(A-C), equivalently
1/(1+AB) + 1/(1+AC) = 1/(1+BC).

The mu-family: beta = (1+mu^2)/(1-mu^2), gamma = (1+mu^2)/(2mu); for w, y with
y^2 = (1-w^2)(beta^2-w^2)(gamma^2-w^2) the triple is
    A = y/(w(1-w^2)),  B = y/(w(beta^2-w^2)),  C = y/(w(gamma^2-w^2)).
The Gamma-family: X1^2 + X2^2 = H^2 and X1^2 - X1 X2 + X2^2 = n^2 give
    T(X1, X2) = { H(X1-X2)/(X1 X2),  X1^2/(H X2),  -X2^2/(H X1) }   (A = the first).
"""
from __future__ import annotations

from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt
from typing import List, Optional, Sequence, Tuple

Pt = Optional[Tuple[Fr, Fr]]


# ----------------------------------------------------------------------------- basics
def fr(v) -> Fr:
    return v if isinstance(v, Fr) else Fr(str(v)) if not isinstance(v, int) else Fr(v)


def sqrt_q(q) -> Optional[Fr]:
    """The nonnegative rational square root of q, or None."""
    q = Fr(q)
    if q < 0:
        return None
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fr(rn, rd)
    return None


def is_sq(q) -> bool:
    return sqrt_q(q) is not None


def canon(T: Sequence[Fr]) -> Tuple[Fr, ...]:
    """Canonical form up to overall sign: sorted, and the sign chosen so that the tuple of
    sorted values is lexicographically larger (same convention spirit as corpus.key_of; we
    only use it for deduplication inside this directory)."""
    s1 = tuple(sorted(Fr(x) for x in T))
    s2 = tuple(sorted(-Fr(x) for x in T))
    return max(s1, s2)


def fmt(q: Fr) -> str:
    q = Fr(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)


def height(q: Fr) -> int:
    q = Fr(q)
    return max(abs(q.numerator), q.denominator)


# ----------------------------------------------------------------------------- E_abc
class Curve:
    """E_abc : y^2 = (ax+1)(bx+1)(cx+1) with exact chord-tangent arithmetic."""

    def __init__(self, a, b, c):
        self.a, self.b, self.c = Fr(a), Fr(b), Fr(c)
        a, b, c = self.a, self.b, self.c
        self.A3, self.A2, self.A1 = a * b * c, a * b + a * c + b * c, a + b + c

    def h(self, x):
        a, b, c = self.a, self.b, self.c
        return (a * x + 1) * (b * x + 1) * (c * x + 1)

    def on(self, P: Pt) -> bool:
        return P is None or P[1] * P[1] == self.h(P[0])

    def neg(self, P: Pt) -> Pt:
        return None if P is None else (P[0], -P[1])

    def add(self, P: Pt, Q: Pt) -> Pt:
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2:
            if y1 + y2 == 0:
                return None
            lam = (3 * self.A3 * x1 * x1 + 2 * self.A2 * x1 + self.A1) / (2 * y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = (lam * lam - self.A2) / self.A3 - x1 - x2
        return (x3, -(y1 + lam * (x3 - x1)))

    def mul(self, P: Pt, n: int) -> Pt:
        if n < 0:
            return self.mul(self.neg(P), -n)
        R, Q = None, P
        while n:
            if n & 1:
                R = self.add(R, Q)
            Q = self.add(Q, Q)
            n >>= 1
        return R

    def S(self) -> Pt:
        return (Fr(0), Fr(1))

    def R(self) -> Pt:
        a, b, c = self.a, self.b, self.c
        r, s, t = sqrt_q(a * b + 1), sqrt_q(a * c + 1), sqrt_q(b * c + 1)
        if None in (r, s, t):
            raise ValueError("not a Diophantine triple")
        return (1 / (a * b * c), r * s * t / (a * b * c))

    def order(self, P: Pt, nmax: int = 16) -> Optional[int]:
        Q = P
        for n in range(1, nmax + 1):
            if Q is None:
                return n
            Q = self.add(Q, P)
        return None

    def in_coset(self, x) -> bool:
        """x != 0 extends T (ax+1, bx+1, cx+1 squares, 0 allowed), i.e. x = x(P), P in S + 2E(Q)."""
        a, b, c = self.a, self.b, self.c
        return all(is_sq(v * x + 1) for v in (a, b, c))

    def point_from_x(self, x) -> Pt:
        y = sqrt_q(self.h(x))
        return None if y is None else (Fr(x), y)


def is_triple(T) -> bool:
    return all(is_sq(u * v + 1) for u, v in combinations(T, 2)) and len(set(T)) == 3 and 0 not in T


def order4_labels(T) -> List[Tuple[Fr, Fr, Fr]]:
    """All (A, B, C) labellings with 2R = T_A."""
    a, b, c = (Fr(x) for x in T)
    out = []
    for A, B, C in ((a, b, c), (b, a, c), (c, a, b)):
        if (1 + B * C) ** 2 == B * C * (A - B) * (A - C):
            out.append((A, B, C))
    return out


# ----------------------------------------------------------------------------- mu-family
def beta_gamma(mu) -> Tuple[Fr, Fr]:
    mu = Fr(mu)
    return (1 + mu * mu) / (1 - mu * mu), (1 + mu * mu) / (2 * mu)


def D_mu(mu, w) -> Fr:
    be, ga = beta_gamma(mu)
    v = Fr(w) ** 2
    return (1 - v) * (be * be - v) * (ga * ga - v)


def triple_from_mu(mu, w, y) -> Tuple[Fr, Fr, Fr]:
    be, ga = beta_gamma(mu)
    w, y = Fr(w), Fr(y)
    v = w * w
    assert y * y == D_mu(mu, w)
    return (y / (w * (1 - v)), y / (w * (be * be - v)), y / (w * (ga * ga - v)))


def mu_data(A, B, C) -> dict:
    """(mu, w, y) with triple_from_mu(mu, w, y) = (A, B, C), for an order-4 labelling."""
    A, B, C = Fr(A), Fr(B), Fr(C)
    assert (1 + B * C) ** 2 == B * C * (A - B) * (A - C)
    t = sqrt_q(1 + B * C)
    w = 1 / t
    be, ga = sqrt_q(1 + A * C) * w, sqrt_q(1 + A * B) * w
    mu = (1 / ga) / (1 + 1 / be)
    y = A * B * C * w ** 3
    assert triple_from_mu(mu, w, y) == (A, B, C)
    return {"mu": mu, "w": w, "y": y, "beta": be, "gamma": ga}


def mu_orbit(mu) -> List[Fr]:
    """The 8 values of mu giving the same {beta^2, gamma^2} (up to swapping B, C)."""
    mu = Fr(mu)
    out = set()
    for m in (mu, (1 - mu) / (1 + mu) if mu != -1 else None):
        if m is None or m == 0:
            continue
        for z in (m, -m, 1 / m, -1 / m):
            out.add(z)
    return sorted(out)


# ----------------------------------------------------------------------------- Gamma-family
def triple_X1X2(X1, X2) -> Optional[Tuple[Fr, Fr, Fr]]:
    X1, X2 = Fr(X1), Fr(X2)
    H = sqrt_q(X1 * X1 + X2 * X2)
    if H is None or X1 == 0 or X2 == 0 or X1 == X2:
        return None
    return (H * (X1 - X2) / (X1 * X2), X1 * X1 / (H * X2), -X2 * X2 / (H * X1))


def gamma_point_to_mus(X, Y) -> List[Fr]:
    """Points (X, Y) of E_Gamma : Y^2 = X^3 + 2X^2 - 8X give mu on z^2 = mu^4+2mu^3+2mu^2-2mu+1
    via T = -X/2, W = Y/2, mu = (1 + T +- W)/(1 - 2T)."""
    X, Y = Fr(X), Fr(Y)
    T, W = -X / 2, Y / 2
    if 1 - 2 * T == 0:
        return []
    return [(1 + T + W) / (1 - 2 * T), (1 + T - W) / (1 - 2 * T)]


def gamma_add(P, Q):
    """Group law on E_Gamma : Y^2 = X^3 + 2X^2 - 8X."""
    if P is None:
        return Q
    if Q is None:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2:
        if y1 + y2 == 0:
            return None
        lam = (3 * x1 * x1 + 4 * x1 - 8) / (2 * y1)
    else:
        lam = (y2 - y1) / (x2 - x1)
    x3 = lam * lam - 2 - x1 - x2
    return (x3, -(y1 + lam * (x3 - x1)))


def gamma_family(kmax: int = 4) -> List[dict]:
    """Triples of the Gamma-family from k*G + t, G = (-2, 4), t in E_Gamma[2], |k| <= kmax."""
    G = (Fr(-2), Fr(4))
    tors = [None, (Fr(-4), Fr(0)), (Fr(0), Fr(0)), (Fr(2), Fr(0))]
    out, seen = [], set()
    for k in range(-kmax, kmax + 1):
        base = None
        for _ in range(abs(k)):
            base = gamma_add(base, G if k > 0 else (G[0], -G[1]))
        for ti, t in enumerate(tors):
            P = gamma_add(base, t)
            if P is None:
                continue
            for mu in gamma_point_to_mus(*P):
                if mu in (0, 1, -1):
                    continue
                X1, X2 = 1 - mu * mu, 2 * mu
                T = triple_X1X2(X1, X2)
                if T is None or not is_triple(T) or len(set(T)) < 3:
                    continue
                key = canon(T)
                if key in seen:
                    continue
                seen.add(key)
                out.append({"k": k, "t": ti, "mu": mu, "triple": T, "key": key})
    return out


# ----------------------------------------------------------------------------- 4-cycles and diagonals
def cycle(T_labelled, P: Pt) -> Optional[List[Fr]]:
    """d_i = x(P + iR), i = 0..3, on E_T (E_abc model) for an order-4 labelled triple."""
    A, B, C = T_labelled
    E = Curve(A, B, C)
    R = E.R()
    out, Q = [], P
    for _ in range(4):
        if Q is None:
            return None
        out.append(Q[0])
        Q = E.add(Q, R)
    assert Q == P, "orbit did not close after 4 steps"
    return out


def diag_f(T_labelled, x) -> Fr:
    """f(x) = x phi(x) + 1 = d0 d2 + 1 (closed form) for the order-4 label A."""
    A, B, C = (Fr(v) for v in T_labelled)
    x = Fr(x)
    kappa = A * B * C + A - B - C
    return (B * C + kappa * x - B * C * x * x) / (B * C * (A * x + 1))


def uline(T_labelled) -> dict:
    """u-line data: Delta(u) = a2 u^2 + a1 u + a0 coefficients, u_L, u_R, u_R', and the
    Moebius involution rho(u) = uR + k/(u - uR)."""
    A, B, C = (Fr(v) for v in T_labelled)
    kappa = A * B * C + A - B - C
    P = A * B * C
    d2 = P * P
    d1 = -2 * (P * kappa + 2 * B * B * C * C)
    d0 = kappa * kappa + 4 * B * B * C * C
    uR = 1 + 1 / (P * P)
    uRp = -d1 / d2 - uR
    uL = 1 + 1 / (B * C)
    return {"Delta": (d2, d1, d0), "uR": uR, "uRp": uRp, "uL": uL, "k": (uR - uRp) * (uR - uL), "kappa": kappa}


def all_pairs_missing(elems: Sequence[Fr]) -> List[Tuple[int, int]]:
    return [(i, j) for i, j in combinations(range(len(elems)), 2) if not is_sq(elems[i] * elems[j] + 1)]


# ----------------------------------------------------------------------------- PARI curves
_PARI = None


def pari():
    global _PARI
    if _PARI is None:
        import cypari2
        _PARI = cypari2.Pari()
        _PARI.allocatemem(2 * 10 ** 9)
        _PARI.default("parisizemax", 4 * 10 ** 9)
    return _PARI


def pq(v) -> str:
    return fmt(Fr(v))


def ell_from_cubic(c3, c2, c1, c0):
    """PARI ellinit of z^2 = c3 u^3 + c2 u^2 + c1 u + c0 (c3 != 0): X = c3 u, Y = c3 z."""
    c3, c2, c1, c0 = (Fr(v) for v in (c3, c2, c1, c0))
    ai = [0, c2, 0, c1 * c3, c0 * c3 * c3]
    return pari().ellinit([pq(v) for v in ai])


def curves_of(T_labelled) -> dict:
    """PARI curves: E_T (monic), F_Z (z^2 = u Delta(u)), F_Y (z^2 = -u L(u) Delta(u)),
    E' (eta^2 = -L(u) Delta(u)), F1 (W^2 = bc(ax+1)N(x)), F2 (Z^2 = bc(bx+1)(cx+1)N(x)),
    and the septuple curve G_T (w0^2 = u, w1^2 = rho(u)).  Weierstrass models (non-minimal)."""
    p = pari()
    A, B, C = (Fr(v) for v in T_labelled)
    ud = uline(T_labelled)
    d2, d1, d0 = ud["Delta"]
    ET = p.ellinit([0, pq(A * B + A * C + B * C), 0, pq(A * B * A * C + A * B * B * C + A * C * B * C),
                    pq(A * B * A * C * B * C)])
    FZ = ell_from_cubic(d2, d1, d0, 0)
    # -L(u) Delta(u), L = BC(u-1) - 1 = BC u - (BC+1):  -L = -BC u + (BC+1)
    l1, l0 = -B * C, B * C + 1
    Ep = ell_from_cubic(l1 * d2, l1 * d1 + l0 * d2, l1 * d0 + l0 * d1, l0 * d0)
    # F_Y: z^2 = u (-L) Delta: quartic with root u = 0; u = 1/U: (z U^2)^2 = (l1 + l0 U)(d2 + d1 U + d0 U^2)
    FY = ell_from_cubic(l0 * d0, l0 * d1 + l1 * d0, l0 * d2 + l1 * d1, l1 * d2)
    kap = ud["kappa"]
    # F1: W^2 = BC (A x + 1)(BC + kappa x - BC x^2)
    F1 = ell_from_cubic(B * C * A * (-B * C), B * C * (A * kap - B * C), B * C * (A * B * C + kap), B * C * B * C)
    # F2: Z^2 = BC (Bx+1)(Cx+1)(BC + kappa x - BC x^2): quartic with root x = -1/B; use ellfromeqn
    x = p("x")
    quart = (p(pq(B * C)) * (p(pq(B)) * x + 1) * (p(pq(C)) * x + 1) *
             (p(pq(B * C)) + p(pq(kap)) * x - p(pq(B * C)) * x ** 2))
    F2 = p.ellinit(p.ellfromeqn(p("y^2") - quart))
    # G_T: Z^2 = (w0^2 - uR)(uR w0^2 - uR^2 + k)
    uR, k = ud["uR"], ud["k"]
    quartG = (x ** 2 - p(pq(uR))) * (p(pq(uR)) * x ** 2 - p(pq(uR * uR - k)))
    GT = p.ellinit(p.ellfromeqn(p("y^2") - quartG))
    return {"E_T": ET, "F_Z": FZ, "F_Y": FY, "E'": Ep, "F1": F1, "F2": F2, "G_T": GT}


# ----------------------------------------------------------------------------- quartics
def quartic_weierstrass(qc: Sequence[Fr], w_star: Fr, Z_star: Fr):
    """Connell's birational map (Handbook of elliptic curves, Prop. 1.2.1; re-verified with sympy in
    symbolic_proofs.py, check Q1) for Z^2 = Q(w) = qc[4] w^4 + ... + qc[0] with a rational point
    (w*, Z*), Z* != 0.  Put u = w - w*: v^2 = a u^4 + b u^3 + c u^2 + d u + q^2 (q = Z*).  Returns
    (ainvs, to_quartic) with ainvs = [a1, a2, a3, a4, a6] = [d/q, c - d^2/(4q^2), 2qb, -4q^2 a, a2 a4]
    and to_quartic(x, y) = (w, Z) or None (point at infinity of the quartic / base point O)."""
    import sympy as sp
    W = sp.Symbol("W")
    Qe = sum(sp.Rational(Fr(cf).numerator, Fr(cf).denominator) * W ** i for i, cf in enumerate(qc))
    sh = sp.Poly(sp.expand(Qe.subs(W, W + sp.Rational(w_star.numerator, w_star.denominator))), W).all_coeffs()[::-1]
    sh = [Fr(int(sp.numer(v)), int(sp.denom(v))) for v in sh] + [Fr(0)] * 5
    q = Fr(Z_star)
    assert sh[0] == q * q, "not a point"
    a, b, c, d = sh[4], sh[3], sh[2], sh[1]
    a1, a2, a3, a4 = d / q, c - d * d / (4 * q * q), 2 * q * b, -4 * q * q * a
    a6 = a2 * a4

    def to_quartic(x, y):
        x, y = Fr(x), Fr(y)
        if y == 0:
            return None
        u = (2 * q * (x + c) - d * d / (2 * q)) / y
        v = -q + u * (u * x - d) / (2 * q)
        return (w_star + u, v)

    return [a1, a2, a3, a4, a6], to_quartic

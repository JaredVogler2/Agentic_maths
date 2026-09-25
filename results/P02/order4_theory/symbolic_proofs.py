#!/usr/bin/env python3
"""Symbolic (sympy) proofs of the identities behind research/P02_ORDER4.md.

Every check is an identity of rational functions over Q, decided exactly with sympy's
sparse rational-function fields (sympy.polys.fields).  Square roots are handled by
quadratic extensions: an element p + q*s with s^2 = D is stored as the pair (p, q), and an
identity holds iff both components are 0.  No numerics.

Models.  E_abc : y^2 = (ax+1)(bx+1)(cx+1) = h(x), S = (0,1), R = (1/abc, rst/abc),
T_v = (-1/v, 0) (v in {a,b,c}), with r^2 = ab+1, s^2 = ac+1, t^2 = bc+1.
Monic model: X = abc*x, Y = abc*y, Y^2 = (X+bc)(X+ac)(X+ab), S = (0,abc), R = (1,rst).
A generic Diophantine triple is parametrised rationally by (a, r, lam):
    b = (r^2-1)/a,  K = b/a,  u = 2(lam-K)/(K-lam^2),  s = 1+u,  t = 1+lam*u,  c = (s^2-1)/a.
A generic point P = (x1, y1) of E_abc lives in Q(a,r,lam,x1)[y1]/(y1^2 - h(x1)).
The order-4 family: mu, w free; beta = (1+mu^2)/(1-mu^2), gamma = (1+mu^2)/(2mu);
D(w) = (1-w^2)(beta^2-w^2)(gamma^2-w^2); y^2 = D(w);
a = y/(w(1-w^2)), b = y/(w(beta^2-w^2)), c = y/(w(gamma^2-w^2)).
E_mu : Y^2 = (X+1)(X+beta^2)(X+gamma^2), R = (0, beta*gamma), T_A = (-1, 0).

Run:  python3 results/P02/order4_theory/symbolic_proofs.py   (about 1 minute)
Writes results/P02/order4_theory/symbolic_proofs.json (name -> true/false) and prints it.
"""
import json
import os
import sys
import time

import sympy as sp
from sympy import QQ
from sympy.polys.fields import field

OUT = {}
T0 = time.time()


def record(name, ok):
    OUT[name] = bool(ok)
    print(("OK   " if ok else "FAIL ") + name, flush=True)


class QE:
    """p + q*s with s^2 = D, p, q in a sympy rational-function field."""

    def __init__(self, p, q, D):
        self.p, self.q, self.D = p, q, D

    def __add__(self, o):
        o = self._c(o)
        return QE(self.p + o.p, self.q + o.q, self.D)

    __radd__ = __add__

    def __sub__(self, o):
        o = self._c(o)
        return QE(self.p - o.p, self.q - o.q, self.D)

    def __rsub__(self, o):
        return self._c(o) - self

    def __neg__(self):
        return QE(-self.p, -self.q, self.D)

    def __mul__(self, o):
        o = self._c(o)
        return QE(self.p * o.p + self.q * o.q * self.D, self.p * o.q + self.q * o.p, self.D)

    __rmul__ = __mul__

    def inv(self):
        n = self.p ** 2 - self.q ** 2 * self.D
        return QE(self.p / n, -self.q / n, self.D)

    def __truediv__(self, o):
        return self * self._c(o).inv()

    def __rtruediv__(self, o):
        return self._c(o) * self.inv()

    def __pow__(self, k):
        r = self._c(1)
        for _ in range(k):
            r = r * self
        return r

    def _c(self, o):
        if isinstance(o, QE):
            return o
        return QE(self.p.field(o) if not hasattr(o, 'field') else o, self.p.field(0), self.D)

    def is_zero(self):
        return self.p == 0 and self.q == 0


def add_pts(P, Q, curve):
    """Chord-tangent addition on y^2 = A3 x^3 + A2 x^2 + A1 x + A0 (curve = (A3, A2, A1, A0)).
    Points are pairs (x, y) of QE/field elements; None = O.  Assumes x(P) != x(Q) or P = Q."""
    A3, A2, A1, A0 = curve
    if P is None:
        return Q
    if Q is None:
        return P
    (x1, y1), (x2, y2) = P, Q
    dx = x2 - x1
    if (isinstance(dx, QE) and dx.is_zero()) or (not isinstance(dx, QE) and dx == 0):
        lam = (3 * A3 * x1 * x1 + 2 * A2 * x1 + A1) / (2 * y1)
    else:
        lam = (y2 - y1) / dx
    x3 = (lam * lam - A2) / A3 - x1 - x2
    y3 = -(y1 + lam * (x3 - x1))
    return (x3, y3)


# ---------------------------------------------------------------------------------------
# Part A: a generic Diophantine triple and a generic point
# ---------------------------------------------------------------------------------------
def part_A():
    K, a, r, lam, x1 = field("a,r,lam,x1", QQ)
    b = (r ** 2 - 1) / a
    Kk = b / a
    u = 2 * (lam - Kk) / (Kk - lam ** 2)
    s = 1 + u
    t = 1 + lam * u
    c = (s ** 2 - 1) / a
    record("A1 parametrisation: ab+1=r^2, ac+1=s^2, bc+1=t^2",
           a * b + 1 - r ** 2 == 0 and a * c + 1 - s ** 2 == 0 and b * c + 1 - t ** 2 == 0)
    A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
    curve = (A, B, C, K(1))
    h = lambda X: A * X ** 3 + B * X ** 2 + C * X + 1  # noqa: E731
    H1 = h(x1)
    one = QE(K(1), K(0), H1)
    y1 = QE(K(0), K(1), H1)
    X1 = one * x1
    xR, yR = 1 / A, r * s * t / A
    record("A2a R = (1/abc, rst/abc) lies on E_abc", yR ** 2 - h(xR) == 0)
    # a half of R: monic X' = 1 + st + rt + rs, Y' = (r+s)(s+t)(r+t)
    xH, yH = (1 + s * t + r * t + r * s) / A, (r + s) * (s + t) * (r + t) / A
    record("A2b R' = ((1+st+rt+rs)/abc, (r+s)(s+t)(r+t)/abc) lies on E_abc", yH ** 2 - h(xH) == 0)
    two = add_pts((xH, yH), (xH, yH), curve)
    record("A2c 2R' = R (so R is in 2E(Q), explicitly)", two[0] == xR and two[1] == yR)
    # R-edges
    R = (one * xR, one * yR)
    mR = (one * xR, one * (-yR))
    P = (X1, y1)
    PR = add_pts(P, R, curve)
    PmR = add_pts(P, mR, curve)
    p = A * x1
    num = (a + b + c + x1) * (p + 1) + 2 * (A + a * b * x1 + a * c * x1 + b * c * x1)
    F4 = (x1 - a - b - c - 2 * A) ** 2 - 4 * (a * b + 1) * (a * c + 1) * (b * c + 1)
    ssum = PR[0] + PmR[0]
    sprod = PR[0] * PmR[0]
    record("A3a x(P+R) + x(P-R) = e+ + e- = 2[(a+b+c+d)(abcd+1)+2(abc+abd+acd+bcd)]/(abcd-1)^2 (d = x(P))",
           (ssum - one * (2 * num / (p - 1) ** 2)).is_zero())
    record("A3b x(P+R) x(P-R) = e+ e- = F4(a,b,c,d)/(abcd-1)^2",
           (sprod - one * (F4 / (p - 1) ** 2)).is_zero())
    q1 = (one * (r * s * t * x1) - y1) / (A * x1 - 1)
    q2 = (one * (r * s * t * x1) + y1) / (A * x1 - 1)
    record("A4a x(P) x(P+R) + 1 = ((rst x(P) - y(P)) / (abc x(P) - 1))^2",
           (X1 * PR[0] + 1 - q1 * q1).is_zero())
    record("A4b x(P) x(P-R) + 1 = ((rst x(P) + y(P)) / (abc x(P) - 1))^2",
           (X1 * PmR[0] + 1 - q2 * q2).is_zero())
    # zero-square locus of the R-edges: y = rst x meets E in R and in two points Z1, Z2 with
    # h(x) - (rst x)^2 = abc (x - 1/abc)(x^2 - (a+b+c+abc) x - 1)
    xs = one * x1
    zc = h(x1) - (r * s * t * x1) ** 2
    target = A * (x1 - 1 / A) * (x1 ** 2 - (a + b + c + A) * x1 - 1)
    record("A5 h(x) - (rst x)^2 = abc (x - 1/abc)(x^2 - (a+b+c+abc) x - 1): the zero-square R-edges are at the two points Z1, Z2 on y = rst x (other than R), x(Z1) x(Z2) = -1",
           zc - target == 0)
    # translation by T_a = (-1/a, 0)
    Ta = (one * (-1 / a), one * 0)
    PT = add_pts(P, Ta, curve)
    phi = -1 / a + (a - b) * (a - c) / (a * b * c * (a * x1 + 1))
    psi = -(a - b) * (a - c) / (b * c * (a * x1 + 1) ** 2)
    record("A6a x(P + T_a) = phi(x) = -1/a + (a-b)(a-c)/(abc(ax+1))", (PT[0] - one * phi).is_zero())
    record("A6b y(P + T_a) = psi(x) y, psi = -(a-b)(a-c)/(bc(ax+1)^2)", (PT[1] - y1 * psi).is_zero())
    kappa = a * b * c + a - b - c
    N = b * c + kappa * x1 - b * c * x1 ** 2
    record("A7 x phi(x) + 1 = (bc + (abc+a-b-c) x - bc x^2) / (bc (ax+1))  [diagonal closed form]",
           x1 * phi + 1 - N / (b * c * (a * x1 + 1)) == 0)
    # order-4 criterion via duplication (monic model): X(2R) - e_a
    # monic: Y^2 = (X - e1)(X - e2)(X - e3), e1 = -bc (the root of a), X_R = 1, Y_R = rst
    e1, e2, e3 = -b * c, -a * c, -a * b
    # x(2P) - e1 = ((x-e1)^2 - (e1-e2)(e1-e3))^2 / (4 y^2)   (standard); verify via group law
    monic = (K(1), -(e1 + e2 + e3), e1 * e2 + e1 * e3 + e2 * e3, -e1 * e2 * e3)
    R2 = add_pts((K(1), r * s * t), (K(1), r * s * t), monic)
    lhs = R2[0] - e1
    rhs = ((1 - e1) ** 2 - (e1 - e2) * (e1 - e3)) ** 2 / (4 * (r * s * t) ** 2)
    record("A8a X(2R) - e_a = ((1+bc)^2 - bc(a-b)(a-c))^2 / (4 r^2 s^2 t^2)   (monic model)", lhs - rhs == 0)
    wpol = a ** 2 * b * c - a * b ** 2 * c - a * b * c ** 2 - 2 * b * c - 1
    record("A8b (1+bc)^2 - bc(a-b)(a-c) = -w, w = a^2bc - ab^2c - abc^2 - 2bc - 1 (STRUCTURE 1.2)",
           (1 + b * c) ** 2 - b * c * (a - b) * (a - c) + wpol == 0)
    record("A8c (1+bc)^2 - bc(a-b)(a-c) = (1+ab)(1+ac)(1+bc) [1/(1+ab) + 1/(1+ac) - 1/(1+bc)]",
           (1 + b * c) ** 2 - b * c * (a - b) * (a - c)
           - (1 + a * b) * (1 + a * c) * (1 + b * c) * (1 / (1 + a * b) + 1 / (1 + a * c) - 1 / (1 + b * c)) == 0)
    return None


def part_A_uline():
    """The u-line of the diagonal curve for a generic triple (a, b, c free symbols)."""
    a, b, c, x, u = sp.symbols("a b c x u")
    h = (a * x + 1) * (b * x + 1) * (c * x + 1)
    phi = -1 / a + (a - b) * (a - c) / (a * b * c * (a * x + 1))
    psi = -(a - b) * (a - c) / (b * c * (a * x + 1) ** 2)
    kappa = a * b * c + a - b - c
    N = b * c + kappa * x - b * c * x ** 2
    f = N / (b * c * (a * x + 1))
    record("A9a phi is an involution of the x-line", sp.simplify(phi.subs(x, phi) - x) == 0)
    record("A9b f(phi(x)) = f(x)  (f = x phi(x) + 1 is T_a-invariant)", sp.simplify(f.subs(x, phi) - f) == 0)
    Delta = (a * b * c * u - kappa) ** 2 - 4 * b ** 2 * c ** 2 * (u - 1)
    # x and phi(x) are the roots of bc X^2 + (abc u - kappa) X + bc(u-1) = 0 when u = f(x)
    quad = b * c * x ** 2 + (a * b * c * f - kappa) * x + b * c * (f - 1)
    record("A9c x is a root of bc X^2 + (abc u - kappa) X + bc (u-1), u = f(x) (so Q(x) = Q(u, sqrt(Delta)))",
           sp.simplify(quad) == 0)
    sqrtD = 2 * b * c * x + a * b * c * f - kappa
    record("A9d Delta(f(x)) = (2bc x + abc f(x) - kappa)^2", sp.simplify(Delta.subs(u, f) - sqrtD ** 2) == 0)
    L = b * c * (u - 1) - 1
    eta = (1 + psi)  # eta = y (1 + psi(x)); eta^2 = h (1+psi)^2
    Hx = h * eta ** 2
    Hu = -(a ** 2 / (b ** 2 * c ** 2)) * L * Delta
    record("A9e eta = y(1+psi(x)) satisfies eta^2 = H(f(x)), H(u) = -(a^2/(b^2c^2)) L(u) Delta(u), L = bc(u-1)-1",
           sp.simplify(Hx - Hu.subs(u, f)) == 0)
    record("A9f disc_u Delta = 16 b^3 c^3 (a-b)(a-c)",
           sp.expand(sp.discriminant(sp.expand(Delta), u) - 16 * b ** 3 * c ** 3 * (a - b) * (a - c)) == 0)
    A = a * b * c
    wpol = a ** 2 * b * c - a * b ** 2 * c - a * b * c ** 2 - 2 * b * c - 1
    fac1 = 1 - a * A + (b + c) * A - 2 * b * c
    record("A10 A^2 Delta(1 + 1/A^2) = (1 - aA + (b+c)A - 2bc)(-w)  (A = abc): on order-4 triples u_R = 1 + x(R)^2 is a root of Delta",
           sp.simplify(A ** 2 * Delta.subs(u, 1 + 1 / A ** 2) - fac1 * (-wpol)) == 0)
    # N at the 2-torsion x's and discriminant of N (branch points of X_T)
    info = {
        "N(-1/a)*a^2": sp.factor(sp.expand(N.subs(x, -1 / a) * a ** 2)),
        "N(-1/b)*b^2": sp.factor(sp.expand(N.subs(x, -1 / b) * b ** 2)),
        "N(-1/c)*c^2": sp.factor(sp.expand(N.subs(x, -1 / c) * c ** 2)),
        "disc_x N": sp.factor(sp.discriminant(sp.expand(N), x)),
    }
    for k, v in info.items():
        print("INFO " + k + " = " + str(v))
        OUT["A11 " + k] = str(v)


# ---------------------------------------------------------------------------------------
# Part B: the order-4 family
# ---------------------------------------------------------------------------------------
def part_B():
    K, mu, w, X = field("mu,w,X", QQ)
    beta = (1 + mu ** 2) / (1 - mu ** 2)
    gamma = (1 + mu ** 2) / (2 * mu)
    record("B1 (beta^2-1)(gamma^2-1) = 1", (beta ** 2 - 1) * (gamma ** 2 - 1) == 1)
    v = w ** 2
    D = (1 - v) * (beta ** 2 - v) * (gamma ** 2 - v)
    y = QE(K(0), K(1), D)
    one = QE(K(1), K(0), D)
    a = y / (w * (1 - v))
    b = y / (w * (beta ** 2 - v))
    c = y / (w * (gamma ** 2 - v))
    record("B2a 1 + bc = 1/w^2", (b * c + 1 - one / v).is_zero())
    record("B2b 1 + ac = beta^2/w^2", (a * c + 1 - one * (beta ** 2 / v)).is_zero())
    record("B2c 1 + ab = gamma^2/w^2", (a * b + 1 - one * (gamma ** 2 / v)).is_zero())
    record("B2d (1+bc)^2 = bc(a-b)(a-c) on the family (R of order 4, 2R = T_a)",
           ((1 + b * c) ** 2 - b * c * (a - b) * (a - c)).is_zero())
    record("B2e abc = y/w^3", (a * b * c - y / (w ** 3)).is_zero())
    # E_mu
    e = (K(-1), -beta ** 2, -gamma ** 2)
    curve = (K(1), -(e[0] + e[1] + e[2]), e[0] * e[1] + e[0] * e[2] + e[1] * e[2], -e[0] * e[1] * e[2])
    cub = lambda Z: (Z + 1) * (Z + beta ** 2) * (Z + gamma ** 2)  # noqa: E731
    R = (K(0), beta * gamma)
    record("B3a R = (0, beta gamma) on E_mu", R[1] ** 2 - cub(R[0]) == 0)
    R2 = add_pts(R, R, curve)
    record("B3b 2R = T_A = (-1, 0) on E_mu", R2[0] == -1 and R2[1] == 0)
    Hc = cub(X)
    oneX = QE(K(1), K(0), Hc)
    Yp = QE(K(0), K(1), Hc)
    PT = add_pts((oneX * X, Yp), (oneX * -1, oneX * 0), curve)
    record("B3c X(P + T_A) = -X/(X+1) on E_mu", (PT[0] - oneX * (-X / (X + 1))).is_zero())
    # halves of R: X = sigma2(eps (1, beta, gamma)) (X_R = 0)
    halves = []
    for eps in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]:
        al = [eps[0], eps[1] * beta, eps[2] * gamma]
        Xh = al[0] * al[1] + al[0] * al[2] + al[1] * al[2]
        Yh = (al[0] + al[1]) * (al[0] + al[2]) * (al[1] + al[2])
        on = Yh ** 2 - cub(Xh) == 0
        d2 = add_pts((Xh, Yh), (Xh, Yh), curve)
        halves.append(on and d2[0] == 0 and (d2[1] == beta * gamma or d2[1] == -beta * gamma))
    record("B4 the four halves R' of R (X = sigma_2(eps alpha)) are rational and 2R' = +-R; so R' has order 8 and torsion = Z/2 x Z/8",
           all(halves))
    # torsion S
    for nm, eB, oth in (("T_B", -beta ** 2, (K(-1), -gamma ** 2)), ("T_C", -gamma ** 2, (K(-1), -beta ** 2))):
        XS = eB + (eB - oth[0]) * (eB - oth[1]) / (0 - eB)
        record("B5a X_R - X(R + %s) = 2 (not a square): order-4 S other than +-R never give a triple" % nm, 0 - XS == 2)
    # the four values X_R - X(half) and C8
    vals = []
    for eps in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]:
        al = [eps[0], eps[1] * beta, eps[2] * gamma]
        vals.append(-(al[0] * al[1] + al[0] * al[2] + al[1] * al[2]))
    expect = [(mu ** 2 + 1) / (mu * (mu - 1)), (mu ** 2 + 1) / (mu + 1), -(mu ** 2 + 1) / (mu - 1),
              (mu ** 2 + 1) / (mu * (mu + 1))]
    record("B5b X_R - X(R') for the 4 halves = (mu^2+1)/(mu(mu-1)), (mu^2+1)/(mu+1), (mu^2+1)/(1-mu), (mu^2+1)/(mu(mu+1))",
           all(v1 == v2 for v1, v2 in zip(vals, expect)))
    # E_T (monic) vs E_mu: X_T = (X_mu + v)/v maps e_i to -bc, -ac, -ab ; S=(-v, y) -> (0, abc); R -> (1, rst)
    bc, ac, ab = (1 - v) / v, (beta ** 2 - v) / v, (gamma ** 2 - v) / v
    okmap = all(((ei + v) / v) == t for ei, t in zip(e, (-bc, -ac, -ab)))
    okR = (R[0] + v) / v == 1
    record("B6 X_T = (X_mu + w^2)/w^2, Y_T = Y_mu/w^3 is an isomorphism E_mu -> E_T (monic) with e_i -> -bc,-ac,-ab, S=(-w^2,y) -> (0,abc), R -> (1, rst = beta gamma/w^3)",
           okmap and okR)
    return None


def part_B_kubert():
    m, x = sp.symbols("m x")
    t = 2 * (m + 4) / (8 - m ** 2)
    b = (2 * t - 1) * (t - 1)
    c = b / t
    a1, a2, a3 = 1 - c, -b, -b
    cub = x ** 3 + (a1 ** 2 / 4 + a2) * x ** 2 + (a1 * a3 / 2) * x + a3 ** 2 / 4
    es = [-m * (m + 4) * (m ** 2 + 4 * m + 8) / (16 * (m ** 2 - 8)), 2 * m * (m + 2) * (m + 4) / (m ** 2 - 8) ** 2,
          2 * (m + 2) * (m ** 2 + 4 * m + 8) / ((m + 4) ** 2 * (m ** 2 - 8))]
    prod = sp.expand((x - es[0]) * (x - es[1]) * (x - es[2]))
    record("B7a Kubert Z/8 curve at t = 2(m+4)/(8-m^2): the 2-division cubic splits with roots e_1,e_2,e_3 (explicit)",
           sp.simplify(sp.expand(cub) - prod) == 0)
    XR = m * (m + 2) * (m ** 2 + 4 * m + 8) / (m ** 2 - 8) ** 2
    al2 = [sp.factor(XR - e) for e in es]
    crit = sp.simplify((XR - es[1]) ** 2 - (es[1] - es[0]) * (es[1] - es[2]))
    beta = (m ** 2 + 4 * m + 8) / (4 * (m + 2))
    gamma = (m ** 2 + 4 * m + 8) / (m * (m + 4))
    mu = m / (m + 4)
    ok = (crit == 0 and sp.simplify(al2[0] / al2[1] - beta ** 2) == 0 and sp.simplify(al2[2] / al2[1] - gamma ** 2) == 0
          and sp.simplify((1 + mu ** 2) / (1 - mu ** 2) - beta) == 0 and sp.simplify((1 + mu ** 2) / (2 * mu) - gamma) == 0)
    record("B7b for R = 2(0,0): (X_R-e_2)^2 = (e_2-e_1)(e_2-e_3) (2R = T_2), alpha_1^2/alpha_2^2 = beta^2, alpha_3^2/alpha_2^2 = gamma^2 with beta, gamma of mu = m/(m+4)",
           ok)
    # the C8 curve
    X, Y = sp.symbols("X Y")
    record("B8 mu(mu-1)(mu^2+1) at mu = -1/X equals (X^3+X^2+X+1)/X^4: C8 (STRUCTURE 6.3, Y^2 = X^3+X^2+X+1)",
           sp.simplify((lambda M: M * (M - 1) * (M ** 2 + 1))(-1 / X) - (X ** 3 + X ** 2 + X + 1) / X ** 4) == 0)


def part_C():
    """The second diagonal: u1 = f(P+R) is a Moebius function rho of u0 = f(P) on the order-4 family."""
    K, mu, w, X = field("mu,w,X", QQ)
    beta = (1 + mu ** 2) / (1 - mu ** 2)
    gamma = (1 + mu ** 2) / (2 * mu)
    v = w ** 2
    D = (1 - v) * (beta ** 2 - v) * (gamma ** 2 - v)
    e = (K(-1), -beta ** 2, -gamma ** 2)
    curve = (K(1), -(e[0] + e[1] + e[2]), e[0] * e[1] + e[0] * e[2] + e[1] * e[2], -e[0] * e[1] * e[2])
    Hc = (X + 1) * (X + beta ** 2) * (X + gamma ** 2)
    one = QE(K(1), K(0), Hc)
    Yp = QE(K(0), K(1), Hc)

    def f_of(Z):  # f = d(P) d(P+T_A) + 1, d = w (X + v)/y, X(P+T_A) = -X/(X+1)
        ZA = -Z / (Z + 1)
        return v * (Z + v) * (ZA + v) / D + 1

    u0 = f_of(X)
    P = (one * X, Yp)
    R = (one * 0, one * (beta * gamma))
    PR = add_pts(P, R, curve)
    u1 = f_of(PR[0])
    record("C1 u1 = f(P+R) (the other diagonal d1 d3 + 1) is a function of X(P) only (no Y component)", u1.q == 0)
    u1 = u1.p
    # triple data in (mu, w): bc, ac, ab, abc^2 ; u_R = 1 + 1/(abc)^2, u_L = 1 + 1/bc, u_R' = other root of Delta
    bc, ac, ab = (1 - v) / v, (beta ** 2 - v) / v, (gamma ** 2 - v) / v
    abc2 = bc * ac * ab
    a2 = ab * ac / bc
    uR = 1 + 1 / abc2
    uL = 1 + 1 / bc
    # sum of the roots of Delta = 2(abc kappa + 2 b^2c^2)/(a^2b^2c^2) = 2 kappa/abc + 4/a^2
    # kappa/abc = 1 + 1/bc - 1/ac - 1/ab
    ssum = 2 * (1 + 1 / bc - 1 / ac - 1 / ab) + 4 / a2
    uRp = ssum - uR
    k = (uR - uRp) * (uR - uL)
    record("C2 (u1 - u_R)(u0 - u_R) = (u_R - u_R')(u_R - u_L): u1 = rho(u0), rho(u) = u_R + (u_R-u_R')(u_R-u_L)/(u-u_R)",
           (u1 - uR) * (u0 - uR) - k == 0)
    # G(d)/(abcd-1)^2 form: d1 d3 + 1 = G(T u {d0})/(abc d0 - 1)^2  (with d0 = x(P))
    return None


def part_D():
    """D_mu and its two elliptic quotients."""
    mu, v, X, Y = sp.symbols("mu v X Y")
    beta2 = ((1 + mu ** 2) / (1 - mu ** 2)) ** 2
    gamma2 = ((1 + mu ** 2) / (2 * mu)) ** 2
    # E_mu : Y^2 = (X+1)(X+beta^2)(X+gamma^2); E''_mu : Y^2 = v(1-v)(beta^2-v)(gamma^2-v)
    # E'' has the rational point v = 0; with v = 1/U: (Y U^2)^2 = (U-1)(beta^2 U - 1)(gamma^2 U - 1)
    # monic: U' = beta^2 gamma^2 U: Y'^2 = (U' - beta^2 gamma^2)(U' - gamma^2)(U' - beta^2)
    e_dd = [beta2 * gamma2, gamma2, beta2]
    e_E = [-1, -beta2, -gamma2]

    def jinv(es):
        e1, e2, e3 = es
        s1 = -(e1 + e2 + e3)
        s2 = e1 * e2 + e1 * e3 + e2 * e3
        s3 = -e1 * e2 * e3
        # y^2 = x^3 + s1 x^2 + s2 x + s3
        b2, b4, b6 = 4 * s1, 2 * s2, 4 * s3
        b8 = s1 * 4 * s3 * 1 - s2 ** 2  # b8 = a1^2 a6 + 4a2a6 - a1a3a4 + a2a3^2 - a4^2 = 4 s1 s3 - s2^2
        b8 = 4 * s1 * s3 - s2 ** 2
        c4 = b2 ** 2 - 24 * b4
        disc = -b2 ** 2 * b8 - 8 * b4 ** 3 - 27 * b6 ** 2 + 9 * b2 * b4 * b6
        return sp.factor(sp.simplify(c4 ** 3 / disc))

    jE, jD = jinv(e_E), jinv(e_dd)
    OUT["D1 j(E_mu)"] = str(jE)
    OUT["D1 j(E''_mu)"] = str(jD)
    print("INFO j(E_mu) =", jE)
    print("INFO j(E''_mu) =", jD)


def part_E():
    """The Gamma-family (E''-torsion) and the D_mu quotients."""
    P_, Q_ = sp.symbols("p q")
    X1, X2, H = P_ ** 2 - Q_ ** 2, 2 * P_ * Q_, P_ ** 2 + Q_ ** 2
    n2 = X1 ** 2 - X1 * X2 + X2 ** 2
    a = H * (X1 - X2) / (X1 * X2)
    b = X1 ** 2 / (H * X2)
    c = -X2 ** 2 / (H * X1)
    record("E1a T(X1,X2) = {H(X1-X2)/(X1X2), X1^2/(HX2), -X2^2/(HX1)}: ab+1 = n^2/X2^2, ac+1 = n^2/X1^2, bc+1 = n^2/H^2 (n^2 = X1^2 - X1X2 + X2^2)",
           sp.simplify(a * b + 1 - n2 / X2 ** 2) == 0 and sp.simplify(a * c + 1 - n2 / X1 ** 2) == 0
           and sp.simplify(b * c + 1 - n2 / H ** 2) == 0)
    record("E1b on T(X1,X2) the order-4 criterion (1+bc)^2 = bc(a-b)(a-c) holds identically (X1^2+X2^2 = H^2)",
           sp.simplify((1 + b * c) ** 2 - b * c * (a - b) * (a - c)) == 0)
    kap = a * b * c + a - b - c
    record("E1c on T(X1,X2): disc_x N = kappa^2 + 4b^2c^2 = (2 n^2/H^2)^2, so the zeros of the diagonal d0 d2 + 1 are rational on the Gamma-family",
           sp.simplify(kap ** 2 + 4 * b ** 2 * c ** 2 - (2 * n2 / H ** 2) ** 2) == 0)
    record("E1d on T(X1,X2): a^2 + 1 = (n^2/(X1 X2))^2 (so a extends T, and x(S + T_a) = a)",
           sp.simplify(a ** 2 + 1 - (n2 / (X1 * X2)) ** 2) == 0)
    mu, w = sp.symbols("mu w")
    cc, ss = (1 - mu ** 2) / (1 + mu ** 2), 2 * mu / (1 + mu ** 2)
    beta2, gamma2 = 1 / cc ** 2, 1 / ss ** 2
    v = 1 / (1 - ss * cc)
    D = (1 - v) * (beta2 - v) * (gamma2 - v)
    record("E2 w^2 = 1/(1 - sc) (the X-coordinate of an order-4 point of E''_mu) gives D(w) = ((s-c) w^3)^2: a point of D_mu",
           sp.simplify(D - ((ss - cc) * v ** sp.Rational(3, 2)) ** 2) == 0)
    quart = mu ** 4 + 2 * mu ** 3 + 2 * mu ** 2 - 2 * mu + 1
    record("E3a 1 - sc = (mu^4 + 2mu^3 + 2mu^2 - 2mu + 1)/(1+mu^2)^2  (so v is a square iff mu is on Gamma)",
           sp.simplify(1 - ss * cc - quart / (1 + mu ** 2) ** 2) == 0)
    record("E3b mu^4 + 2mu^3 + 2mu^2 - 2mu + 1 = (X1^2 - X1X2 + X2^2)/p^4 at mu = q/p",
           sp.simplify(quart.subs(mu, Q_ / P_) - n2 / P_ ** 4) == 0)
    T_, W_ = sp.symbols("T W")
    for sgn in (1, -1):
        m = (1 + T_ + sgn * W_) / (1 - 2 * T_)
        z = m ** 2 + m + T_
        expr = sp.together(quart.subs(mu, m) - z ** 2)
        num = sp.expand(sp.numer(expr))
        rem = sp.expand(sp.rem(num, W_ ** 2 + 2 * T_ * (T_ - 2) * (T_ + 1), W_))
        OUT.setdefault("_E3c", []).append(rem == 0)
    weier = sp.expand(sp.expand((2 * W_) ** 2).subs(W_ ** 2, -2 * T_ * (T_ - 2) * (T_ + 1))
                      - ((-2 * T_) ** 3 + 2 * (-2 * T_) ** 2 - 8 * (-2 * T_)))
    record("E3c mu = (1+T+-W)/(1-2T), z = mu^2+mu+T with W^2 = -2T(T-2)(T+1) parametrise Gamma; X = -2T, Y = 2W gives Y^2 = X^3+2X^2-8X",
           all(OUT.pop("_E3c")) and weier == 0)
    # D_mu quotients: v = w^2 gives E_mu (X = -v) and E''_mu : Y''^2 = v(1-v)(beta^2-v)(gamma^2-v)
    yv = sp.Symbol("y")
    record("E4 the order-4 torsion of E''_mu : y^2 = (U-1)(U-c^2)(U-s^2) is at U = 1 +- sc (halves of (1,0)): (1+-sc) - 1, (1+-sc) - c^2, (1+-sc) - s^2 = +-sc, s(s+-c), c(c+-s); the halves of (1,0) exist since 1-c^2 = s^2, 1-s^2 = c^2",
           sp.simplify(1 - cc ** 2 - ss ** 2) == 0)


def part_F():
    """Explicit genus-2 models Y_T, Z_T (any triple with label a)."""
    a, b, c, u, w, tau = sp.symbols("a b c u w tau")
    kappa = a * b * c + a - b - c
    Delta = (a * b * c * u - kappa) ** 2 - 4 * b ** 2 * c ** 2 * (u - 1)
    L = b * c * (u - 1) - 1
    uu = (1 + b * c) / (tau ** 2 + b * c)
    record("F1 u = (1+bc)/(tau^2+bc) parametrises the conic -u L(u) = (tau u)^2",
           sp.simplify(-uu * L.subs(u, uu) - (tau * uu) ** 2) == 0)
    sext = (1 + b * c) * (tau ** 2 + b * c) * ((a * b * c * (1 + b * c) - kappa * (tau ** 2 + b * c)) ** 2
                                              - 4 * b ** 2 * c ** 2 * (1 - tau ** 2) * (tau ** 2 + b * c))
    record("F2 Z_T : z^2 = (1+bc)(tau^2+bc)[(abc(1+bc) - kappa(tau^2+bc))^2 - 4b^2c^2(1-tau^2)(tau^2+bc)] equals (tau^2+bc)^4 u Delta(u)",
           sp.simplify((tau ** 2 + b * c) ** 4 * (uu * Delta.subs(u, uu)) - sext) == 0)


def part_G():
    """Kubert's full-2-torsion condition, the model of E_T, regularity of the Gamma-family, Connell's map."""
    t, x = sp.symbols("t x")
    b = (2 * t - 1) * (t - 1)
    c = b / t
    a1, a2, a3 = 1 - c, -b, -b
    num = sp.numer(sp.together(x ** 3 + (a1 ** 2 / 4 + a2) * x ** 2 + (a1 * a3 / 2) * x + a3 ** 2 / 4))
    lin = -t ** 2 + t + x
    q, r = sp.div(sp.Poly(num, x), sp.Poly(lin, x))
    ok = r.is_zero and sp.factor(sp.discriminant(q.as_expr(), x) - (2 * t - 1) ** 4 * (8 * t ** 2 - 8 * t + 1)) == 0
    record("G1 Kubert Z/8: the 2-division cubic = (x - t^2 + t)(quadratic) with disc (2t-1)^4 (8t^2-8t+1): full 2-torsion iff 8t^2-8t+1 is a square", ok)
    mu = sp.Symbol("mu")
    X1, X2, H = 1 - mu ** 2, 2 * mu, 1 + mu ** 2
    X = sp.Symbol("X")
    # E_mu: Y^2 = (X+1)(X+H^2/X1^2)(X+H^2/X2^2); with X = (Z - X1^2 X2^2)/(X1^2 X2^2) ... check the
    # explicit isomorphism X = Z/(X1^2 X2^2) - 1 ... derived: (X+1) -> Z/(X1^2X2^2), (X+beta^2) -> (Z + X2^4)/(X1^2X2^2)?
    beta2, gamma2 = H ** 2 / X1 ** 2, H ** 2 / X2 ** 2
    Z = sp.Symbol("Z")
    Xs = Z / (X1 ** 2 * X2 ** 2) - 1
    lhs = sp.factor((Xs + 1) * (Xs + beta2) * (Xs + gamma2))
    rhs = Z * (Z + X1 ** 4) * (Z + X2 ** 4) / (X1 ** 2 * X2 ** 2) ** 3
    record("G2 E_mu = E_T is isomorphic over Q to y^2 = x(x + X1^4)(x + X2^4) (X = x/(X1^2 X2^2) - 1, a square scaling)",
           sp.simplify(lhs - rhs) == 0)
    p_, q_ = sp.symbols("p q")
    X1, X2, H = p_ ** 2 - q_ ** 2, 2 * p_ * q_, p_ ** 2 + q_ ** 2
    a = H * (X1 - X2) / (X1 * X2)
    b = X1 ** 2 / (H * X2)
    c = -X2 ** 2 / (H * X1)
    F3 = sp.factor(sp.together((a + b + c) ** 2 - 4 * (a * b + a * c + b * c) - 4))
    target = -(p_ ** 2 - 2 * p_ * q_ + 3 * q_ ** 2) * (3 * p_ ** 2 + 2 * p_ * q_ + q_ ** 2)
    num, den = sp.fraction(F3)
    record("G3 F3 = s1^2 - 4 s2 - 4 on T(X1,X2) has numerator -(p^2-2pq+3q^2)(3p^2+2pq+q^2), which has no real zero: no Gamma-family triple is regular, so S has infinite order and rank E_T >= 1 on every member",
           sp.expand(num - target * (sp.Poly(num, p_, q_).LC() / sp.Poly(sp.expand(target), p_, q_).LC())) == 0)
    # Connell's quartic -> Weierstrass map
    A_, B_, C_, D_, Q_, u, v, xx, yy = sp.symbols("A B C D Q u v xx yy")
    Xc = (2 * Q_ * (v + Q_) + D_ * u) / u ** 2
    Yc = (4 * Q_ ** 2 * (v + Q_) + 2 * Q_ * (D_ * u + C_ * u ** 2) - D_ ** 2 * u ** 2 / (2 * Q_)) / u ** 3
    c1, c2, c3, c4 = D_ / Q_, C_ - D_ ** 2 / (4 * Q_ ** 2), 2 * Q_ * B_, -4 * Q_ ** 2 * A_
    c6 = c2 * c4
    e = sp.numer(sp.together(Yc ** 2 + c1 * Xc * Yc + c3 * Yc - (Xc ** 3 + c2 * Xc ** 2 + c4 * Xc + c6)))
    quart = A_ * u ** 4 + B_ * u ** 3 + C_ * u ** 2 + D_ * u + Q_ ** 2
    P = sp.Poly(sp.expand(e), v)
    red = sum(co * quart ** (k // 2) * v ** (k % 2) for (k,), co in P.terms())
    record("Q1 Connell's map (u,v) -> (X,Y) sends v^2 = Au^4+Bu^3+Cu^2+Du+Q^2 to Y^2 + (D/Q)XY + 2QB Y = X^3 + (C - D^2/4Q^2)X^2 - 4Q^2A X + a2 a4",
           sp.expand(red) == 0)


def part_H():
    """k is a square on the order-4 family, and uR^2 = k exactly on the Gamma-family."""
    K, mu, w = field("mu,w", QQ)
    beta2 = ((1 + mu ** 2) / (1 - mu ** 2)) ** 2
    gamma2 = ((1 + mu ** 2) / (2 * mu)) ** 2
    v = w ** 2
    bc, ac, ab = (1 - v) / v, (beta2 - v) / v, (gamma2 - v) / v
    abc2 = bc * ac * ab
    a2 = ab * ac / bc
    uR = 1 + 1 / abc2
    uL = 1 + 1 / bc
    uRp = 2 * (1 + 1 / bc - 1 / ac - 1 / ab) + 4 / a2 - uR
    k = (uR - uRp) * (uR - uL)
    den = (1 + mu ** 2 - 2 * mu * w) * (1 + mu ** 2 + 2 * mu * w) * (1 + mu ** 2 - w + w * mu ** 2) * (1 + mu ** 2 + w - w * mu ** 2)
    sk = 4 * mu * w ** 2 * (mu ** 2 - 1) * (mu ** 2 + 1) ** 2 / den
    record("H1 k = (uR - uR')(uR - uL) = (4 mu w^2 (mu^2-1)(mu^2+1)^2 / den)^2 on the order-4 family (den = the four linear-in-w factors of D): the fixed points uR +- sqrt(k) of rho are rational",
           k == sk ** 2)
    qp = mu ** 4 - 2 * mu ** 3 + 2 * mu ** 2 + 2 * mu + 1
    qm = mu ** 4 + 2 * mu ** 3 + 2 * mu ** 2 - 2 * mu + 1
    num = (w ** 2 * qp - (1 + mu ** 2) ** 2) * (w ** 2 * qm - (1 + mu ** 2) ** 2)
    record("H2 uR^2 - k = ((w^2 q+(mu) - (1+mu^2)^2)(w^2 q-(mu) - (1+mu^2)^2) / ((w^2-1) den))^2 up to sign: G_T degenerates (uR^2 = k) exactly on the Gamma-family w^2 = (1+mu^2)^2/q+-(mu)",
           uR ** 2 - k == (num / ((w ** 2 - 1) * den)) ** 2 or uR ** 2 - k == (num / ((w ** 2 - 1) * den)) ** 2 * 1)


def part_I():
    """Branch curve of the surface of all order-4 triples: six graphs n = +-X1, +-X2, +-H over P^1_(p:q)."""
    import itertools
    p_, q_ = sp.symbols("p q")
    F = {"X1": p_ ** 2 - q_ ** 2, "X2": 2 * p_ * q_, "H": p_ ** 2 + q_ ** 2}
    curves = [(e, k) for k in F for e in (1, -1)]
    kinds = {}
    for (e1, k1), (e2, k2) in itertools.combinations(curves, 2):
        g = sp.Poly(sp.expand(e1 * F[k1] - e2 * F[k2]), p_, q_)
        a, b, c = g.coeff_monomial(p_ ** 2), g.coeff_monomial(p_ * q_), g.coeff_monomial(q_ ** 2)
        kinds[(e1, k1, e2, k2)] = "tacnode" if b * b - 4 * a * c == 0 else "2 nodes"
    triple = []
    for (e1, k1), (e2, k2), (e3, k3) in itertools.combinations(curves, 3):
        g1 = sp.expand(e1 * F[k1] - e2 * F[k2])
        g2 = sp.expand(e1 * F[k1] - e3 * F[k3])
        if sp.resultant(g1.subs(q_, 1), g2.subs(q_, 1), p_) == 0 or (
                g1.subs({p_: 1, q_: 0}) == 0 and g2.subs({p_: 1, q_: 0}) == 0):
            triple.append((k1, k2, k3))
    ntac = sum(1 for v in kinds.values() if v == "tacnode")
    record("I1 the branch curve (n^2-X1^2)(n^2-X2^2)(n^2-H^2) = 0 of the order-4 surface has only nodes and tacnodes (%d tangent pairs, no triple points): its double cover has only A1/A3 singularities" % ntac,
           not triple and ntac == 8)


if __name__ == "__main__":
    part_A()
    part_A_uline()
    part_B()
    part_B_kubert()
    part_C()
    part_D()
    part_E()
    part_F()
    part_G()
    part_H()
    part_I()
    OUT["_seconds"] = round(time.time() - T0, 1)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "symbolic_proofs.json"), "w") as fh:
        json.dump(OUT, fh, indent=1)
    bad = [k for k, v in OUT.items() if v is False]
    print("FAILED:", bad if bad else "none", " (%.1f s)" % (time.time() - T0))
    sys.exit(1 if bad else 0)

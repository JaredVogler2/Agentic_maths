#!/usr/bin/env python3
"""PS-L083 verifier: exact / ball-arithmetic Riesz energy of point configurations on S^2 and a certified
strict-local-minimum check (Hessian modulo SO(3) positive definite) for the pentagonal bipyramid (PBP), N = 7.

Definitions (from the problem statement): for x_1..x_N on the unit sphere,
    E_s(x) = sum_{i<j} |x_i - x_j|^{-s}  (s > 0; s = 1 is Coulomb/Thomson),
    E_0(x) = sum_{i<j} -log |x_i - x_j|  (logarithmic).

What this script proves (each item prints PASS/FAIL; the script exits non-zero on any FAIL or on zero checks):
 1. Closed forms (sympy, exact) and arb enclosures of E_1 for the tetrahedron (N=4), triangular bipyramid (N=5),
    octahedron (N=6), pentagonal bipyramid (N=7); comparison with the published table values (Wikipedia
    "Thomson problem", read 2026-10-03; these are 9-decimal roundings).
 2. Criticality: the tangential gradient of every point contains 0 (ball arithmetic). By symmetry it is exactly 0.
 3. Strict local minimality modulo rotations, two independent ways:
    (a) full Riemannian Hessian H (2N x 2N, tangent chart x = (p + a e1 + b e2)/sqrt(1+a^2+b^2), exact second-order
        jets in arb). The three rotation fields R satisfy H R = 0 (balls contain 0; exact by invariance at a critical
        point). H + R R^T is certified positive definite by an interval LDL^T with all pivots > 0. Since H R = 0 and H
        is symmetric, v^T (H + R R^T) v = b^T H b + |R^T a|^2 for v = a + b, a in span R, b orthogonal to span R, so
        H + R R^T > 0 iff H > 0 on the orthogonal complement of the rotation directions.
    (b) gauge-fixed chart (point 0 fixed, point 1 restricted to one tangent direction): (2N-3) x (2N-3) Hessian,
        interval LDL^T all pivots > 0; minimal eigenvalue enclosed by bisection on shifted LDL^T.
 4. Controls: positive (tetrahedron, TBP, octahedron) must certify; negative: the cube (N=8, a known Coulomb saddle)
    must be certified indefinite (a pivot certainly < 0); for the PBP under the logarithmic (s=0) and s=2 kernels
    the checker must NOT certify (a flat k=2 ring mode, recorded in the public thomson-n7-log README, makes the
    gauge Hessian singular; here we check that a pivot ball contains 0 or is negative).

Run: python3 energy_check.py      (about 10-30 s, one core)
"""
import sys
import sympy as sp
from flint import arb, arb_mat, ctx

ctx.prec = 200
CHECKS = {"pass": 0, "fail": 0}


def report(ok, msg):
    CHECKS["pass" if ok else "fail"] += 1
    print(("PASS " if ok else "FAIL ") + msg)


# ----------------------------------------------------------------------------------------------- second-order jets
class Jet:
    """f, grad, hess (dense, lists of arb) in n variables."""
    __slots__ = ("v", "g", "h", "n")

    def __init__(self, v, g, h):
        self.v, self.g, self.h = v, g, h
        self.n = len(g)

    @staticmethod
    def const(c, n):
        z = arb(0)
        return Jet(arb(c), [z] * n, [[z] * n for _ in range(n)])

    @staticmethod
    def var(val, k, n):
        z = arb(0)
        g = [z] * n
        g[k] = arb(1)
        return Jet(arb(val), g, [[z] * n for _ in range(n)])

    def __add__(self, o):
        if not isinstance(o, Jet):
            return Jet(self.v + o, self.g, self.h)
        n = self.n
        return Jet(self.v + o.v, [self.g[i] + o.g[i] for i in range(n)],
                   [[self.h[i][j] + o.h[i][j] for j in range(n)] for i in range(n)])

    __radd__ = __add__

    def __neg__(self):
        n = self.n
        return Jet(-self.v, [-x for x in self.g], [[-self.h[i][j] for j in range(n)] for i in range(n)])

    def __sub__(self, o):
        return self + (-o if isinstance(o, Jet) else -arb(o))

    def scale(self, c):
        n = self.n
        return Jet(self.v * c, [x * c for x in self.g], [[self.h[i][j] * c for j in range(n)] for i in range(n)])

    def __mul__(self, o):
        if not isinstance(o, Jet):
            return self.scale(arb(o))
        n = self.n
        a, b = self, o
        return Jet(a.v * b.v, [a.g[i] * b.v + a.v * b.g[i] for i in range(n)],
                   [[a.h[i][j] * b.v + b.h[i][j] * a.v + a.g[i] * b.g[j] + a.g[j] * b.g[i] for j in range(n)]
                    for i in range(n)])

    __rmul__ = __mul__

    def apply(self, f0, f1, f2):
        """compose with scalar function phi: values phi(v), phi'(v), phi''(v)."""
        n = self.n
        return Jet(f0, [f1 * x for x in self.g],
                   [[f1 * self.h[i][j] + f2 * self.g[i] * self.g[j] for j in range(n)] for i in range(n)])


def jpow(J, p):  # J.v must be > 0
    p = arb(p)
    v = J.v
    return J.apply(v ** p, p * v ** (p - 1), p * (p - 1) * v ** (p - 2))


def jlog(J):
    v = J.v
    return J.apply(v.log(), 1 / v, -1 / (v * v))


def kernel_of_r2(J, s):
    """pair energy as a function of squared distance r2: s>0 -> r2^(-s/2); s=0 -> -log(r2)/2."""
    if s == 0:
        return jlog(J).scale(arb(-1) / 2)
    return jpow(J, -arb(s) / 2)


# ------------------------------------------------------------------------------------------------- geometry helpers
def normalize(v):
    n = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt()
    return [c / n for c in v]


def cross(u, v):
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


def tangent_basis(p):
    """orthonormal e1, e2 tangent at p (arb). e1 = 'north' direction where possible."""
    z = [arb(0), arb(0), arb(1)]
    if abs(float(p[2].mid())) > 0.9:
        z = [arb(1), arb(0), arb(0)]
    e2 = normalize(cross(z, p))     # 'east'
    e1 = cross(p, e2)               # unit since p, e2 orthonormal
    return e1, e2


def energy_ball(P, s=1):
    E = arb(0)
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            r2 = sum((P[i][k] - P[j][k]) * (P[i][k] - P[j][k]) for k in range(3))
            E += (-r2.log() / 2) if s == 0 else r2 ** (-arb(s) / 2)
    return E


def energy_jet(P, s, active):
    """Energy as jet in tangent-chart variables. active: list of (point index, basis index 0/1) giving variables."""
    n = len(active)
    N = len(P)
    bases = [tangent_basis(p) for p in P]
    X = []
    for i in range(N):
        a = Jet.const(0, n)
        b = Jet.const(0, n)
        for k, (pi, bi) in enumerate(active):
            if pi == i:
                if bi == 0:
                    a = Jet.var(0, k, n)
                else:
                    b = Jet.var(0, k, n)
        e1, e2 = bases[i]
        w = jpow(a * a + b * b + 1, arb(-1) / 2)
        X.append([(a * e1[c] + b * e2[c] + P[i][c]) * w for c in range(3)])
    E = Jet.const(0, n)
    for i in range(N):
        for j in range(i + 1, N):
            d = [X[i][c] - X[j][c] for c in range(3)]
            r2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
            E = E + kernel_of_r2(r2, s)
    return E


def ldl_pivots(M):
    """interval LDL^T without pivoting; returns list of pivots (arb balls) or partial list on failure."""
    n = len(M)
    A = [[arb(M[i][j]) for j in range(n)] for i in range(n)]
    piv = []
    for k in range(n):
        d = A[k][k]
        piv.append(d)
        if not (d > 0):
            return piv, False
        for i in range(k + 1, n):
            lik = A[i][k] / d
            for j in range(k + 1, i + 1):
                A[i][j] = A[i][j] - lik * A[j][k]
                A[j][i] = A[i][j]
    return piv, True


def min_eig_lower(M, hi_guess):
    """largest t (by bisection on floats; certificate is the shifted interval LDL^T) with M - t I certified PD."""
    lo, hi = 0.0, hi_guess
    n = len(M)
    for _ in range(40):
        mid = (lo + hi) / 2
        S = [[M[i][j] - (arb(mid) if i == j else arb(0)) for j in range(n)] for i in range(n)]
        if ldl_pivots(S)[1]:
            lo = mid
        else:
            hi = mid
    return lo


# --------------------------------------------------------------------------------------------------- configurations
def pbp():
    P = [[arb(0), arb(0), arb(1)], [arb(0), arb(0), arb(-1)]]
    for k in range(5):
        t = arb(2 * k) / 5
        P.append([arb.cos_pi(t), arb.sin_pi(t), arb(0)])
    return P


def tbp():
    P = [[arb(0), arb(0), arb(1)], [arb(0), arb(0), arb(-1)]]
    for k in range(3):
        t = arb(2 * k) / 3
        P.append([arb.cos_pi(t), arb.sin_pi(t), arb(0)])
    return P


def octa():
    P = []
    for c in range(3):
        for sgn in (1, -1):
            v = [arb(0)] * 3
            v[c] = arb(sgn)
            P.append(v)
    return P


def tetra():
    r = arb(3).sqrt()
    return [[a / r, b / r, c / r] for (a, b, c) in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]]


def cube():
    r = arb(3).sqrt()
    return [[arb(a) / r, arb(b) / r, arb(c) / r] for a in (1, -1) for b in (1, -1) for c in (1, -1)]


# ------------------------------------------------------------------------------------------------------- the checks
def closed_forms():
    q = sp.sqrt
    cf = {
        4: 6 / q(sp.Rational(8, 3)),
        5: sp.Rational(1, 2) + 6 / q(2) + 3 / q(3),
        6: 12 / q(2) + sp.Rational(3, 2),
        # PBP: pole-pole 2 (1 pair), pole-equator sqrt2 (10), adjacent 2 sin(pi/5) (5), next 2 sin(2pi/5) (5)
        7: sp.Rational(1, 2) + 10 / q(2) + 5 / (2 * sp.sin(sp.pi / 5)) + 5 / (2 * sp.sin(2 * sp.pi / 5)),
    }
    cf[7] = sp.nsimplify(sp.radsimp(sp.simplify(cf[7].rewrite(sp.sqrt))))
    published = {4: "3.674234614", 5: "6.474691495", 6: "9.985281374", 7: "14.452977414"}
    confs = {4: tetra(), 5: tbp(), 6: octa(), 7: pbp()}
    out = {}
    for N in (4, 5, 6, 7):
        Eb = energy_ball(confs[N], 1)
        exact = sp.N(cf[N], 60)
        ok_cf = Eb.is_finite() and float(Eb.rad()) < 1e-30 and Eb.overlaps(arb(str(exact)))
        pub = arb(published[N]) + arb("0 +/- 5e-10")
        ok_pub = Eb.is_finite() and Eb.overlaps(pub)
        report(ok_cf, f"N={N}: arb energy {Eb.str(20)} encloses closed form {sp.nsimplify(cf[N])} = {sp.N(cf[N], 20)}")
        report(ok_pub, f"N={N}: published table value {published[N]} (+/- 5e-10 rounding) consistent")
        out[N] = (str(cf[N]), str(sp.N(cf[N], 30)))
    return out


def tangential_gradient_zero(P, s, name):
    N = len(P)
    active = [(i, b) for i in range(N) for b in (0, 1)]
    E = energy_jet(P, s, active)
    ok = all(arb(0) in gk or gk.overlaps(arb(0)) for gk in E.g)
    width = max(float(abs(gk).upper()) for gk in E.g)
    report(ok, f"{name}: tangential gradient balls contain 0 (max |ball| <= {width:.2e})")
    return E


def rotation_fields(P):
    """3 tangent vectors (in chart coordinates) of the infinitesimal rotations w x p_i."""
    bases = [tangent_basis(p) for p in P]
    R = []
    for w in ([1, 0, 0], [0, 1, 0], [0, 0, 1]):
        w = [arb(c) for c in w]
        col = []
        for i, p in enumerate(P):
            v = cross(w, p)
            e1, e2 = bases[i]
            col += [sum(v[c] * e1[c] for c in range(3)), sum(v[c] * e2[c] for c in range(3))]
        R.append(col)
    return R  # 3 lists of length 2N


def full_hessian_check(P, s, name, expect_pd=True):
    E = tangential_gradient_zero(P, s, name)
    H = E.h
    n = len(H)
    R = rotation_fields(P)
    # H R = 0 (balls contain zero)
    hr_ok = True
    for col in R:
        for i in range(n):
            val = sum(H[i][j] * col[j] for j in range(n))
            if not val.overlaps(arb(0)):
                hr_ok = False
    report(hr_ok, f"{name}: H R = 0 for the three rotation fields (balls contain 0)")
    M = [[H[i][j] + sum(R[k][i] * R[k][j] for k in range(3)) for j in range(n)] for i in range(n)]
    piv, pd = ldl_pivots(M)
    if expect_pd:
        report(pd, f"{name}: H + R R^T certified positive definite ({n}x{n}, min pivot lower bound "
                   f"{min(float(p.lower()) for p in piv):.6f})")
    else:
        neg = (not pd) and (piv[-1] < 0)
        report(neg, f"{name}: negative control, H + R R^T certified INDEFINITE (pivot {len(piv)} = "
                    f"{piv[-1].str(8)})")
    return E


def gauge_active(P):
    """fix point 0 entirely; point 1 only moves along e1 (the rotation about p0 moves p1 along e2 if p1 not +-p0)."""
    N = len(P)
    act = [(1, 0)] + [(i, b) for i in range(2, N) for b in (0, 1)]
    return act


def gauge_check(P, s, name, expect="pd"):
    # reorder so that point 1 is not antipodal to point 0 (otherwise the slice does not kill rotations about p0)
    for j in range(1, len(P)):
        dot = sum(P[0][c] * P[j][c] for c in range(3))
        if dot > -arb("0.5"):
            P = [P[0], P[j]] + [P[k] for k in range(1, len(P)) if k != j]
            break
    act = gauge_active(P)
    E = energy_jet(P, s, act)
    H = E.h
    piv, pd = ldl_pivots(H)
    if expect == "pd":
        lam = min_eig_lower(H, 50.0)
        report(pd and lam > 0, f"{name}: gauge Hessian ({len(H)}x{len(H)}) certified PD; certified "
                               f"lambda_min >= {lam:.6f}")
        return lam
    if expect == "not_pd":
        ok = not pd
        report(ok, f"{name}: negative control, gauge Hessian NOT certified PD (pivot {len(piv)} = "
                   f"{piv[-1].str(8)})")
        return None
    if expect == "indef":
        # certified indefinite: some pivot certainly negative while all earlier pivots are certainly positive
        ok = (not pd) and piv[-1] < 0
        report(ok, f"{name}: gauge Hessian certified indefinite (pivot {len(piv)} = "
                   f"{piv[-1].str(8)})")
        return None


def gauge_check_pbp_alt_labelling():
    """gauge with point 0 = an equator point and point 1 = the north pole (a different slice)."""
    P = pbp()
    P = [P[2], P[0], P[1], P[3], P[4], P[5], P[6]]
    return gauge_check(P, 1, "PBP(relabelled gauge)")


def main():
    print("== 1. closed forms and published values")
    cf = closed_forms()
    print("   PBP closed form:", cf[7][0], "=", cf[7][1])
    print("== 2/3. criticality and strict local minimality modulo SO(3)")
    full_hessian_check(tetra(), 1, "tetrahedron")
    full_hessian_check(tbp(), 1, "TBP")
    full_hessian_check(octa(), 1, "octahedron")
    full_hessian_check(pbp(), 1, "PBP")
    lam = gauge_check(pbp(), 1, "PBP")
    gauge_check_pbp_alt_labelling()
    print("== 3b. PBP under Riesz s-kernels (observation, not part of the N=7 Coulomb claim; cube below is the negative control)")
    scan = []
    for snum, sden in ((1, 4), (1, 2), (3, 4), (5, 4), (3, 2), (7, 4), (19, 10), (199, 100)):
        sv = arb(snum) / sden
        l = gauge_check(pbp(), sv, f"PBP(s={snum}/{sden})")
        scan.append((f"{snum}/{sden}", l))
    for snum, sden in ((201, 100), (5, 2), (3, 1), (4, 1), (6, 1)):
        sv = arb(snum) / sden
        gauge_check(pbp(), sv, f"PBP(s={snum}/{sden})", expect="indef")
    print("   lambda_min lower bounds (gauge chart, 11x11) by s:", scan)
    print("== 4. negative controls")
    full_hessian_check(cube(), 1, "cube", expect_pd=False)
    gauge_check(cube(), 1, "cube", expect="indef")
    gauge_check(pbp(), 0, "PBP(log)", expect="not_pd")
    gauge_check(pbp(), 2, "PBP(s=2)", expect="not_pd")
    print(f"SUMMARY: {CHECKS['pass']} passed, {CHECKS['fail']} failed; PBP gauge lambda_min >= {lam:.6f}")
    if CHECKS["pass"] == 0 or CHECKS["fail"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()

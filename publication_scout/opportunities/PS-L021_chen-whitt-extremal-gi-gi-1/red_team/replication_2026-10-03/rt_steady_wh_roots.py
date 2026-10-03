"""Red-team replication (2026-10-03): steady-state moments of W for S1-S3 by the Wiener-Hopf / root method.

Different algorithm from the discovery agent (they used monotone Lindley iteration with directed rounding, and a
Spitzer-series float check).  Here: put X = V - U on the lattice Z/L, X in {-a..b} (units 1/L).  Stationary
W = (W + X)^+ gives, with W(z) = E z^W and q_m = P(W + X = m) for m = -a..-1,
    W(z) * P(z) = R(z),  P(z) = z^a (A(z) - 1),  R(z) = sum_m q_m (z^{m+a} - z^a),
A(z) = E z^X.  P has exactly a roots in |z| <= 1 (Rouche, negative drift), one is z = 1.  Analyticity of W in the
unit disk forces R to vanish at the a-1 roots with |z| < 1; normalisation W(1) = 1 gives sum_m m q_m = E[X].
Solve the a x a linear system in high precision (mpmath, 80 digits), then expand R/P at z = 1 to get factorial
moments, then ordinary moments on the real scale.  Roots: numpy float roots polished by mpmath Newton/polyroots.
Floating, not rigorous; reported precision diagnostics include the residual of the linear system and the
imaginary part of the computed moments.
"""
import sys
from fractions import Fraction as Q
from math import lcm
import mpmath as mp
import numpy as np

mp.mp.dps = 80


def F0(c2):
    return {Q(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}


def Fu(c2, M):
    a = (M - 1) ** 2
    return {1 - c2 / (M - 1): a / (c2 + a), M: c2 / (c2 + a)}


def steady_moments(F, G, kmax=4):
    L = 1
    for x in list(F) + list(G):
        L = lcm(L, x.denominator)
    X = {}
    for v, pv in G.items():
        for u, pu in F.items():
            d = (v - u) * L
            assert d.denominator == 1
            X[int(d)] = X.get(int(d), 0) + pv * pu
    a = -min(X); b = max(X)
    assert a > 0 and b > 0
    EX = sum(x * p for x, p in X.items())
    assert EX < 0
    # P(z) = sum_x p_x z^{x+a} - z^a ; coefficients by degree
    deg = a + b
    coef = [Q(0)] * (deg + 1)
    for x, p in X.items():
        coef[x + a] += p
    coef[a] -= 1
    # roots
    npc = np.array([float(c) for c in reversed(coef)])
    r0 = np.roots(npc)
    mpcoef = [mp.mpf(c.numerator) / c.denominator for c in coef]
    def Pz(z):
        return mp.polyval(list(reversed(mpcoef)), z)
    dco = [i * mpcoef[i] for i in range(1, deg + 1)]
    def dPz(z):
        return mp.polyval(list(reversed(dco)), z)
    roots = []
    for z in r0:
        z = mp.mpc(z.real, z.imag)
        for _ in range(60):
            dz = Pz(z) / dPz(z)
            z -= dz
            if abs(dz) < mp.mpf(10) ** (-75):
                break
        roots.append(z)
    inside = [z for z in roots if abs(z) < 1 - mp.mpf(10) ** (-30)]
    near1 = [z for z in roots if abs(z - 1) < mp.mpf(10) ** (-30)]
    assert len(near1) == 1, len(near1)
    assert len(inside) == a - 1, (len(inside), a)
    # unknowns q_{-a..-1}; R(z) = sum_m q_m (z^{m+a} - z^a)
    ms = list(range(-a, 0))
    rows, rhs = [], []
    for z in inside:
        rows.append([z ** (m + a) - z ** a for m in ms]); rhs.append(0)
    rows.append([m for m in ms]); rhs.append(mp.mpf(EX.numerator) / EX.denominator)
    A = mp.matrix(rows); B = mp.matrix(rhs)
    q = mp.lu_solve(A, B)
    resid = mp.norm(A * q - B)
    # Taylor of R and P at z = 1 + h up to order kmax+1
    K = kmax + 2
    def taylor_poly(cdict):  # cdict: degree -> coeff ; returns coeffs in h
        out = [mp.mpc(0)] * (K + 1)
        for d, c in cdict.items():
            for j in range(0, min(d, K) + 1):
                out[j] += c * mp.binomial(d, j)
        return out
    Pd = {i: mpcoef[i] for i in range(deg + 1)}
    Rd = {}
    for m, qm in zip(ms, q):
        Rd[m + a] = Rd.get(m + a, 0) + qm
        Rd[a] = Rd.get(a, 0) - qm
    Ph = taylor_poly(Pd); Rh = taylor_poly(Rd)
    # both vanish at h=0; divide by h
    Ph = Ph[1:]; Rh = Rh[1:]
    # series division W = R/P
    Wh = []
    for j in range(K - 1):
        s = Rh[j] - sum(Wh[i] * Ph[j - i] for i in range(j))
        Wh.append(s / Ph[0])
    # Wh[j] = E[C(W,j)] (lattice units).  Convert to ordinary moments via Stirling numbers
    fact = [Wh[j] * mp.factorial(j) for j in range(kmax + 1)]  # falling factorial moments
    from sympy.functions.combinatorial.numbers import stirling
    moms = {}
    imag = mp.mpf(0)
    for k in range(1, kmax + 1):
        s = sum(int(stirling(k, j, kind=2)) * fact[j] for j in range(0, k + 1))
        imag = max(imag, abs(mp.im(s)))
        moms[k] = mp.re(s) / mp.mpf(L) ** k
    return moms, dict(L=L, a=a, b=b, resid=resid, W0=mp.re(Wh[0]), imag=imag)


CASES = [
    ("S1", "upper", Q(1, 10), Q(7, 5), {Q(27, 50): Q(19, 55), Q(109, 100): Q(36, 55)},
     {Q(0): Q(511, 5661), Q(51, 50): Q(50, 459), Q(111, 100): Q(800, 999)}, (2, 3, 4)),
    ("S2", "lower", Q(1, 10), Q(6, 5), {Q(0): Q(1, 5), Q(9, 8): Q(4, 5)}, {Q(1, 5): Q(5, 37), Q(9, 8): Q(32, 37)}, (2,)),
    ("S3", "lower", Q(1, 10), Q(6, 5), {Q(0): Q(1, 5), Q(9, 8): Q(4, 5)}, {Q(2, 5): Q(5, 23), Q(7, 6): Q(18, 23)}, (2,)),
]


def main():
    nchecks = 0
    for cid, side, c2, M, G, F, ks in CASES:
        assert sum(F.values()) == 1 and sum(w * x for x, w in F.items()) == 1
        assert sum(w * x * x for x, w in F.items()) - 1 == c2 and max(F) <= M and min(F) >= 0 and 1 + c2 < M
        res = {}
        for name, f in (("F", F), ("F0", F0(c2)), ("Fu", Fu(c2, M))):
            res[name], diag = steady_moments(f, G)
            print(cid, name, "L=%d a=%d b=%d resid=%s W(1)=%s imag=%s" % (
                diag["L"], diag["a"], diag["b"], mp.nstr(diag["resid"], 3), mp.nstr(diag["W0"], 20), mp.nstr(diag["imag"], 3)))
            for k in range(1, 5):
                print("    E[W^%d] = %s" % (k, mp.nstr(res[name][k], 25)))
        for k in (1, 2, 3, 4):
            lo, mid, hi = res["Fu"][k], res["F"][k], res["F0"][k]
            print("  %s k=%d lower(Fu<=F) %s  upper(F<=F0) %s  claimed_violation=%s" % (
                cid, k, lo <= mid, mid <= hi, k in ks))
        for k in ks:
            nchecks += 1
            v = res["F"][k] > res["F0"][k] if side == "upper" else res["F"][k] < res["Fu"][k]
            print("  ==> %s %s k=%d violated: %s" % (cid, side, k, v))
    print("steady-state claimed violations checked:", nchecks)


if __name__ == "__main__":
    main()

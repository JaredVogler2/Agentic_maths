"""Third, formula-level check of the steady-state MEAN (k = 1) and of kappa_2, kappa_3 via Spitzer's series
    kappa_k(W) = sum_{j>=1} E[(S_j^+)^k] / j      (k = 1: E[W]; k = 2: Var W; k = 3: third cumulant),
computed from the lattice law of the random walk S_j (plain convolution powers, no reflection, no roots).
(1) exact check of the finite-n identity E[W_n] = sum_{j<=n} E[S_j^+]/j against exact Lindley values;
(2) float64 evaluation (sanity check, not a certificate) of kappa_1..3 for the key steady-state pairs, with the
    truncation of far-negative mass handled by collapsing it into one bin (which can only bias upward, by <= e^{-gamma T}).
Run: python3 rt_spitzer_series.py > rt_spitzer_series.log
"""
import math
from fractions import Fraction as Q
import numpy as np

from rt_laws import law, F0, Fu, Gu, G0, fmt
from rt_transient import increment_law, EWk_iter


def exact_series_mean(F, G, n):
    """sum_{j<=n} E[S_j^+]/j exactly (Fractions)."""
    X = increment_law(F, G)
    dist = {Q(0): Q(1)}
    tot = Q(0)
    for j in range(1, n + 1):
        nd = {}
        for s, ps in dist.items():
            for x, px in X.items():
                nd[s + x] = nd.get(s + x, Q(0)) + ps * px
        dist = nd
        tot += sum(p * s for s, p in dist.items() if s > 0) / j
    return tot


def float_series(F, G, J=60000, Tneg=None):
    X = increment_law(F, G)
    L = 1
    for x in list(F) + list(G):
        L = L * Q(x).denominator // math.gcd(L, Q(x).denominator)
    js = {int(x * L): float(p) for x, p in X.items()}
    jmin, jmax = min(js), max(js)
    w = np.zeros(jmax - jmin + 1)
    for j, p in js.items():
        w[j - jmin] += p
    # drift and Cramer-type decay for choosing the negative truncation
    mu = float(sum(p * x for x, p in X.items()))
    var = float(sum(p * x * x for x, p in X.items())) - mu * mu
    gam = 2 * abs(mu) / var                               # rough Cramer-root scale (only sets the window)
    if Tneg is None:
        Tneg = int(40 / gam * L) + 1                      # collapse below -40/gamma: upward bias ~ e^{-40}
    Upos = int(60 / gam * L) + 1
    off = Tneg
    size = Tneg + Upos
    p = np.zeros(size); p[off] = 1.0
    grid = (np.arange(size) - off) / L
    pos = grid > 0
    g1, g2, g3 = np.where(pos, grid, 0), np.where(pos, grid ** 2, 0), np.where(pos, grid ** 3, 0)
    k1 = k2 = k3 = 0.0
    for j in range(1, J + 1):
        c = np.convolve(p, w)                           # index i of c <-> lattice (i + jmin - off)
        newp = np.zeros(size)
        # shift by jmin
        start = -jmin                                   # c[start + t] corresponds to lattice t - off
        seg = c[start:start + size]
        newp[:len(seg)] = seg
        newp[0] += c[:start].sum()                      # collapse below -Tneg into the bottom bin (upward bias)
        newp[-1] += c[start + size:].sum() if len(c) > start + size else 0.0
        p = newp
        a1, a2, a3 = p @ g1, p @ g2, p @ g3
        k1 += a1 / j; k2 += a2 / j; k3 += a3 / j
        if j > 200 and a1 / j < 1e-16 * k1 and a3 / j < 1e-16 * max(k3, 1e-300):
            break
    return k1, k2, k3, j


print("(1) exact identity E[W_n] = sum_{j<=n} E[S_j^+]/j (Spitzer, finite n):")
for F, G in ((F0(Q(1)), Gu(Q(1, 2), Q(2), Q(4))), (Fu(Q(4), Q(8)), law({Q(3, 7): Q(49, 67), Q(13, 8): Q(18, 67)}))):
    for n in (1, 2, 3, 4):
        a, b = EWk_iter(F, G, n, 1), exact_series_mean(F, G, n)
        print("   n=%d: Lindley %s  series %s  equal: %s" % (n, a, b, a == b))

print("(2) float Spitzer series for kappa_1..3 (sanity check against the rigorous values):")
cases = [
    ("upper-F (a)/(c)-upper, violating", law({0: Q(119, 600), Q(21, 20): Q(1, 33), Q(5, 4): Q(19, 25), Q(8, 5): Q(1, 88)}),
     Gu(Q(3, 4), Q(4), Q(6))),
    ("upper-F (a)/(c)-upper, (F_0,G_u)", F0(Q(1, 4)), Gu(Q(3, 4), Q(4), Q(6))),
    ("upper-G (b)/(c)-upper, violating", F0(Q(1, 2)),
     law({Q(1, 4): Q(3, 160), Q(3, 8): Q(19, 25), Q(1, 2): Q(3, 140), Q(9, 4): Q(1119, 5600)})),
    ("upper-G (b)/(c)-upper, (F_0,G_u)", F0(Q(1, 2)), Gu(Q(3, 4), Q(1), Q(3))),
    ("LG n=2 cert (b)/(c)-lower, violating", Fu(Q(4), Q(8)), law({Q(3, 7): Q(49, 67), Q(13, 8): Q(18, 67)})),
    ("LG n=2 cert (b)/(c)-lower, (F_u,G_0)", Fu(Q(4), Q(8)), G0(Q(3, 4), Q(1, 2))),
]
for name, F, G in cases:
    k1, k2, k3, J = float_series(F, G)
    m1 = k1; m2 = k2 + k1 ** 2; m3 = k3 + 3 * k2 * k1 + k1 ** 3
    print("   %-40s kappa1=E[W]=%.10f kappa2=%.8f kappa3=%.6f  ->  E[W^2]=%.8f E[W^3]=%.6f  (J=%d)" % (
        name, k1, k2, k3, m2, m3, J))

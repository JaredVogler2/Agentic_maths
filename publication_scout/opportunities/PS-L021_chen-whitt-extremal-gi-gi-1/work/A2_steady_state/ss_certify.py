"""A2 rigorous steady-state bounds for lattice GI/GI/1 (exact integer fixed-point arithmetic with directed rounding).

Setting: F, G finite-support with rational atoms; X = V - U lives on the lattice Z/L.  The stationary waiting time W
is supported on {j/L : j >= 0}; its survival function s(j) = P(W > j/L) is the minimal fixed point of
    (T s)(j) = sum_d p_d * s(j - d),   with s(i) := 1 for i < 0,
where p_d = P(L X = d).  T is monotone in s and in each p_d (s >= 0).
 * LOWER chain: s_0 = 0 (i.e. W_0 = 0); s_n = T^n s_0 increases to s (this is P(W_n > j/L)).  On a finite grid
   j < N we set s_n(j) := 0 for j >= N (a lower bound); products rounded DOWN.
 * UPPER chain (Kingman): if theta > 0 has E[exp(theta X)] <= 1 then P(W > x) <= exp(-theta x) for all x >= 0, and the
   bound b(j) = exp(-theta j/L) satisfies T b <= b.  s_0 = b >= s; s_n = T^n b >= s and s_n <= b; beyond the grid
   we substitute b (>= s_n there); products rounded UP.
 Moments: E[W^k] = sum_{j>=0} s(j) * ((j+1)^k - j^k) / L^k.  Lower bound: grid sum of lower chain.  Upper bound:
   grid sum of upper chain + analytic tail sum_{j>=N} b(j)((j+1)^k - j^k)/L^k (upper-rounded by mpmath intervals).
Survival values are integers scaled by 2^S; p_d = a_d / Q exactly (Q = common denominator)."""
from fractions import Fraction as Fr
from math import lcm
import numpy as np, mpmath, sys, json, time
from mpmath import iv
S = 64; ONE = 1 << S
def step_dist(F, G):
    L = 1
    for x in list(F) + list(G): L = lcm(L, Fr(x).denominator)
    X = {}
    for v, pv in G.items():
        for u, pu in F.items():
            d = int((v - u) * L); assert Fr(d, L) == v - u
            X[d] = X.get(d, Fr(0)) + pv * pu
    assert sum(X.values()) == 1
    return L, X
def kingman_theta(L, X):
    """largest-ish rational theta with E exp(theta X) <= 1, verified with interval arithmetic."""
    f = lambda t: sum(float(p) * mpmath.e ** (t * d / L) for d, p in X.items()) - 1
    t = mpmath.findroot(f, 0.5 * (1 - float(sum(p * d for d, p in X.items()) / L * 0) + 0.5))  # rough
    th = Fr(float(t) * (1 - 1e-6)).limit_denominator(10 ** 9)
    iv.dps = 50
    val = sum(iv.mpf([p.numerator, p.numerator]) / p.denominator * iv.exp(iv.mpf(th.numerator) / th.denominator * d / L) for d, p in X.items())
    assert th > 0 and val.b <= 1, (th, val)
    return th
def find_theta(L, X):
    mean = sum(p * d for d, p in X.items()); assert mean < 0
    # bisection for theta* on (0, big)
    def g(t): return sum(float(p) * mpmath.exp(t * d / L) for d, p in X.items()) - 1
    lo, hi = 1e-9, 1.0
    while g(hi) < 0: hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if g(mid) < 0: lo = mid
        else: hi = mid
    th = Fr(lo * (1 - 1e-7)).limit_denominator(10 ** 9)
    iv.dps = 60
    val = iv.mpf(0)
    for d, p in X.items():
        val += iv.mpf(p.numerator) / p.denominator * iv.exp(iv.mpf(th.numerator) / th.denominator * d / L)
    assert th > 0 and val.b <= 1, (th, val)
    return th
def bvals(th, L, j0, j1):
    """ceil(2^S * exp(-th j/L)) for j in [j0, j1) (upper-rounded via interval arithmetic)."""
    iv.dps = 60; out = []
    for j in range(j0, j1):
        e = iv.exp(-iv.mpf(th.numerator) / th.denominator * j / L) * ONE
        out.append(int(mpmath.ceil(e.b)))
    return out
def run_chain(L, X, N, n_iter, upper, th=None):
    Q = 1
    for p in X.values(): Q = lcm(Q, p.denominator)
    A = {d: int(p * Q) for d, p in X.items()}
    dmin, dmax = min(A), max(A)
    if upper:
        s = bvals(th, L, 0, N); beyond = bvals(th, L, N, N + max(0, -dmin) + 1)
    else:
        s = [0] * N; beyond = [0] * (max(0, -dmin) + 1)
    s = np.array(s, dtype=object)
    ext_lo = max(0, dmax)  # indices j - d < 0 need value ONE
    for it in range(n_iter):
        # padded array: positions -dmax .. N-1-dmin
        left = np.array([ONE] * ext_lo, dtype=object)
        right = np.array(beyond[: max(0, -dmin)], dtype=object)
        P = np.concatenate([left, s, right]) if len(right) else np.concatenate([left, s])
        acc = np.zeros(N, dtype=object)
        for d, a in A.items():
            # value at j - d  -> P index (j - d + ext_lo)
            start = ext_lo - d
            acc = acc + a * P[start: start + N]
        if upper: s = -((-acc) // Q)
        else: s = acc // Q
    return s
def moment_from_surv(s, L, k):
    """exact rational (scaled) sum_j s(j)((j+1)^k - j^k)/L^k / 2^S."""
    tot = 0
    for j, v in enumerate(s):
        if v: tot += int(v) * ((j + 1) ** k - j ** k)
    return Fr(tot, ONE * L ** k)
def tail_upper(th, L, N, k):
    """upper bound of sum_{j>=N} exp(-th j/L)((j+1)^k - j^k)/L^k: bound (j+1)^k-j^k <= k (j+1)^(k-1); for j >= N the
    ratio of consecutive terms is <= r = exp(-th/L) ((N+2)/(N+1))^(k-1) < 1, so the sum <= first/(1-r)."""
    iv.dps = 60; t = iv.mpf(th.numerator) / th.denominator
    first = k * iv.mpf(N + 1) ** (k - 1) * iv.exp(-t * N / L) / iv.mpf(L) ** k
    r = iv.exp(-t / L) * (iv.mpf(N + 2) / (N + 1)) ** (k - 1)
    assert r.b < 1
    ub = (first / (1 - r)).b
    # exact rational upper bound: Fraction of the mpf upper endpoint, times (1 + 2^-40) for safety
    return Fr(*mpmath.mpf(ub.b).man_exp_pair()) if False else Fr(mpmath.mpf(ub.b)._mpf_[1]) * (Fr(2) ** mpmath.mpf(ub.b)._mpf_[2]) * (-1 if mpmath.mpf(ub.b)._mpf_[0] else 1) * (1 + Fr(1, 2 ** 40))
def bounds(F, G, ks, N, n_iter):
    L, X = step_dist(F, G); th = find_theta(L, X)
    lo = run_chain(L, X, N, n_iter, upper=False)
    up = run_chain(L, X, N, n_iter, upper=True, th=th)
    res = {}
    for k in ks:
        lb = moment_from_surv(lo, L, k); ub = moment_from_surv(up, L, k)
        tail = tail_upper(th, L, N, k)
        res[k] = (lb, ub, tail)
    return L, th, res

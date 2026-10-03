"""Exact (Fraction) implementations of E[W_n^k], W_0 = 0, for finite-support F (interarrival) and G (service).
Implementation A: distributional Lindley recursion (dict convolution).  Implementation B: enumeration of the
joint support of (U_0..U_{n-1}, V_0..V_{n-1}) with W_n computed pathwise by the Lindley recursion
W_{i+1} = max(W_i + V_i - U_i, 0).  Implementation C (in verification/) uses the reversed max-of-partial-sums
formula.  Distributions: dict value -> probability (Fractions)."""
from fractions import Fraction as Fr
import itertools
def check_dist(D):
    assert all(isinstance(x, Fr) and isinstance(p, Fr) for x, p in D.items())
    assert sum(D.values()) == 1 and all(p > 0 for p in D.values())
def moment_A(F, G, n, k):
    D = {}
    for v, pv in G.items():
        for u, pu in F.items():
            D[v - u] = D.get(v - u, 0) + pv * pu
    W = {Fr(0): Fr(1)}
    for _ in range(n):
        N = {}
        for w, pw in W.items():
            for d, pd in D.items():
                x = max(w + d, Fr(0)); N[x] = N.get(x, 0) + pw * pd
        W = N
    return sum(p * w ** k for w, p in W.items())
def moment_B(F, G, n, k):
    Fi = list(F.items()); Gi = list(G.items()); tot = Fr(0)
    for us in itertools.product(Fi, repeat=n):
        pu = Fr(1)
        for _, p in us: pu *= p
        for vs in itertools.product(Gi, repeat=n):
            p = pu
            for _, q in vs: p *= q
            w = Fr(0)
            for (u, _), (v, _) in zip(us, vs): w = max(w + v - u, Fr(0))
            tot += p * w ** k
    return tot
def F0(c2): return {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def two_point(c2, a):
    """two-point law with mean 1, scv c2, lower point a < 1: upper point b = 1 + c2/(1-a)."""
    b = 1 + c2 / (1 - a); p = (b - 1) / (b - a)
    return {a: p, b: 1 - p}
def three_point(xs, m1, m2):
    """probabilities on support xs (3 points) with mean m1 and second moment m2 (Cramer); None if not positive."""
    x1, x2, x3 = xs
    # Lagrange-type closed form
    def L(xi, xj, xk): return (m2 - (xj + xk) * m1 + xj * xk) / ((xi - xj) * (xi - xk))
    ps = [L(x1, x2, x3), L(x2, x1, x3), L(x3, x1, x2)]
    return dict(zip(xs, ps)) if all(p > 0 for p in ps) else None
def in_P2(F, c2, M):
    return (sum(F.values()) == 1 and sum(p * x for x, p in F.items()) == 1 and
            sum(p * x * x for x, p in F.items()) == 1 + c2 and all(0 <= x <= M for x in F) and all(p > 0 for p in F.values()))

"""Primal and dual rational certificates for the best fitted Bernoulli KL.

All error bounds use fractions. Decimal strings are for display only.
"""
from fractions import Fraction as F
from functools import lru_cache
from network import M, E, W

SCALE = 10**24
TERMS = 32


@lru_cache(None)
def reduced_log(x):
    """ln x for 1 <= x <= 2, enclosing the omitted positive tail."""
    assert 1 <= x <= 2
    z = F(x-1, x+1)
    power, s = z, F(0)
    for k in range(TERMS):
        s += 2*power/(2*k+1)
        power *= z*z
    err = 2*power/((2*TERMS+1)*(1-z*z))
    return F((s*SCALE)//1, SCALE), F(-((-(s+err)*SCALE)//1), SCALE)


def logbounds(x):
    assert x > 0
    x, k = F(x), 0
    while x < 1:
        x *= 2
        k -= 1
    while x >= 2:
        x /= 2
        k += 1
    a, b = reduced_log(x)
    c, d = reduced_log(F(2))
    return a+min(k*c, k*d), b+max(k*c, k*d)


def verify(panel):
    a = dict(zip(M, W['strengths']))
    b = dict(zip(M, W['exp_dual']))
    assert min(a.values()) > 0 and min(b.values()) > 0
    N = sum(panel.n.values())
    p = {e: F(a[u], a[u] + a[v]) for e in E for u, v in [e]}
    approx = panel.totals({e: panel.n[e]*p[e] for e in E})
    eps = sum(abs(approx[x]-panel.j[x]) for x in M)/2
    baseline = min(panel.n[e]*p[e]*(1-p[e]) for e in E)
    # Adjacent error gaps bound every pairwise log-odds error uniformly.
    assert 0 <= eps < baseline
    radius = (len(M)-1)*logbounds(baseline/(baseline-eps))[1]
    assert radius < F(1, 10**10)

    # First-endpoint allocations that maximize the dual support.
    h_first = {}
    for e in E:
        u, v = e
        if b[u] == b[v]:
            m = F(W['interior_missing_in_trillionths'][e], 10**12)
        else:
            m = panel.cap[e] if b[u] > b[v] else F(0)
        h_first[e] = panel.fixed[e] + m
    panel.check_completion(h_first)
    h = panel.totals(h_first)
    # Primal. Start from the tilted fit, then repair its tiny imbalance on a star.
    fit = {}
    for e in E:
        u, v = e
        fit[e] = panel.n[e]*F(a[u]*b[v], a[u]*b[v]+a[v]*b[u])
    tilted = panel.totals(fit)
    for x in M[:-1]:
        fit[x+M[-1]] += h[x]-tilted[x]
    assert panel.totals(fit) == h
    upper = F(0)
    for e in E:
        q = fit[e]/panel.n[e]
        assert 0 < q < 1
        upper += panel.n[e]*(q*logbounds(q/p[e])[1] +
                              (1-q)*logbounds((1-q)/(1-p[e]))[1])
    # Dual. w = log b, with an arbitrary common shift.
    lower = -sum(h[x]*logbounds(b[x])[1] for x in M)
    for e in E:
        u, v = e
        lower -= panel.n[e]*logbounds(p[e]/b[u]+(1-p[e])/b[v])[1]
    lo, hi = lower-N*radius, upper+N*radius
    assert F(125702321, 10**7) < lo <= hi < F(125702322, 10**7)
    return lo, hi, radius

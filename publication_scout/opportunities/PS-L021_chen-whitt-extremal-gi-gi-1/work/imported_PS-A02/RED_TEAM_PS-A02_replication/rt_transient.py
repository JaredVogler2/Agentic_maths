"""Red-team replication for PS-A02 -- exact E[W_n^k] for finitely supported rational laws.

Three independent evaluations (all exact Fractions):
  A. distribution iteration of the Lindley recursion W_{m+1} = (W_m + V_m - U_m)^+ from W_0 = 0;
  B. brute-force enumeration over all (U_0,V_0,...,U_{n-1},V_{n-1}) applying the recursion pathwise;
  C. random-walk maximum: W_n =_d max(0, S_1, ..., S_n), S_j = X_1 + ... + X_j, X = V - U,
     enumerated over the joint law of (X_1, ..., X_n).
Written from the model statement only.
"""
from fractions import Fraction as Q
from itertools import product


def increment_law(F, G):
    """Law of X = V - U with U ~ F, V ~ G independent."""
    X = {}
    for u, pu in F.items():
        for v, pv in G.items():
            X[v - u] = X.get(v - u, Q(0)) + pu * pv
    return X


def EWk_iter(F, G, n, k):
    """Method A: E[W_n^k] by exact distribution iteration."""
    X = increment_law(F, G)
    dist = {Q(0): Q(1)}
    for _ in range(n):
        nd = {}
        for w, pw in dist.items():
            for x, px in X.items():
                y = w + x
                if y < 0:
                    y = Q(0)
                nd[y] = nd.get(y, Q(0)) + pw * px
        dist = nd
    return sum(p * w ** k for w, p in dist.items())


def EWk_brute(F, G, n, k):
    """Method B: pathwise recursion over every sample path (U_0,V_0,...,U_{n-1},V_{n-1})."""
    Fi, Gi = list(F.items()), list(G.items())
    tot = Q(0)
    for path in product(product(Fi, Gi), repeat=n):
        pr = Q(1)
        w = Q(0)
        for (u, pu), (v, pv) in path:
            pr *= pu * pv
            w = max(w + v - u, Q(0))
        tot += pr * w ** k
    return tot


def EWk_maxwalk(F, G, n, k):
    """Method C: E[max(0,S_1,...,S_n)^k] over the i.i.d. increments X = V - U."""
    X = list(increment_law(F, G).items())
    tot = Q(0)
    for seq in product(X, repeat=n):
        pr = Q(1)
        s = Q(0)
        m = Q(0)
        for x, px in seq:
            pr *= px
            s += x
            if s > m:
                m = s
        tot += pr * m ** k
    return tot


def EWk(F, G, n, k, check=True):
    a = EWk_iter(F, G, n, k)
    if check:
        b = EWk_brute(F, G, n, k)
        c = EWk_maxwalk(F, G, n, k)
        assert a == b == c, (a, b, c)
    return a

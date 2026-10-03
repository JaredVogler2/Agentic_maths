"""PS-L034 search/evaluation core for the 1D skiving stock problem (SSP) gap.

Instance E = (l, L, b): item lengths l_i, availabilities b_i, target length L.
Gilmore-Gomory LP (Zak 2003 / Martinovic-Scheithauer): max sum x_j s.t. sum_j a_ij x_j <= b_i, x >= 0,
over packing patterns a in Z_+^m with l.a >= L (a_i NOT bounded by b_i; this is the plain, not 'proper', relaxation).
gap Delta(E) = z_LP - z_IP  (Martinovic 2020/2022, Def. 2).

z_LP: exact column generation in Fractions (revised simplex with explicit B^-1, pricing = unbounded
min-cost covering knapsack DP, exact).
z_IP: memoised recursion over remaining availability vectors (largest-item branching).
"""
from fractions import Fraction as F
from functools import lru_cache


def price(y, l, L):
    """min y.a over a in Z_+^m with l.a >= L (exact). Returns (cost, a)."""
    m = len(l)
    INF = None
    g = [F(0)] + [INF] * L        # g[c] = min cost to cover residual length c
    arg = [-1] * (L + 1)
    for c in range(1, L + 1):
        best = INF; bi = -1
        for i in range(m):
            v = y[i] + g[max(0, c - l[i])]
            if best is INF or v < best:
                best = v; bi = i
        g[c] = best; arg[c] = bi
    a = [0] * m
    c = L
    while c > 0:
        i = arg[c]; a[i] += 1; c = max(0, c - l[i])
    return g[L], a


def solve_lp(l, L, b, max_iter=100000):
    """Exact SSP pattern LP. Returns (z, patterns, x, y)."""
    m = len(l)
    # basis: list of columns (each a list of m Fractions) and cost; start with slacks
    cols = [[F(int(i == k)) for i in range(m)] for k in range(m)]
    cost = [F(0)] * m
    pats = [None] * m             # None = slack
    Binv = [[F(int(i == k)) for k in range(m)] for i in range(m)]
    xB = [F(v) for v in b]
    for it in range(max_iter):
        # duals y = c_B B^-1
        y = [sum(cost[r] * Binv[r][i] for r in range(m)) for i in range(m)]
        # slack columns: reduced cost 0 - y_i  -> need y_i >= 0 (enter slack if y_i < 0)
        enter = None
        for i in range(m):
            if y[i] < 0:
                enter = ([F(int(k == i)) for k in range(m)], F(0), None); break
        if enter is None:
            pc, a = price(y, l, L)
            if pc >= 1:
                z = sum(cost[r] * xB[r] for r in range(m))
                return z, pats, xB, y
            enter = ([F(v) for v in a], F(1), tuple(a))
        col, cj, pat = enter
        d = [sum(Binv[r][k] * col[k] for k in range(m)) for r in range(m)]
        # ratio test (Bland on ties: smallest row)
        best = None; rr = -1
        for r in range(m):
            if d[r] > 0:
                t = xB[r] / d[r]
                if best is None or t < best:
                    best = t; rr = r
        if rr < 0:
            raise RuntimeError("unbounded")
        piv = d[rr]
        for r in range(m):
            if r != rr and d[r] != 0:
                f = d[r] / piv
                Binv[r] = [Binv[r][k] - f * Binv[rr][k] for k in range(m)]
                xB[r] -= f * xB[rr]
        Binv[rr] = [v / piv for v in Binv[rr]]
        xB[rr] = xB[rr] / piv
        cols[rr] = col; cost[rr] = cj; pats[rr] = pat
    raise RuntimeError("iteration limit")


def minimal_patterns_bounded(l, L, avail):
    """All a <= avail with l.a >= L that are minimal (removing any used item drops below L)."""
    m = len(l)
    order = sorted(range(m), key=lambda i: -l[i])
    out = []
    a = [0] * m

    def rec(k, s, minl):
        if s >= L:
            if s - minl < L:
                out.append(tuple(a))
            return
        if k == m:
            return
        i = order[k]
        for c in range(avail[i], -1, -1):
            if c and s + (c - 1) * l[i] >= L:
                continue  # c copies would already overshoot minimality (c-1 suffice)
            a[i] = c
            rec(k + 1, s + c * l[i], l[i] if c else minl)
        a[i] = 0
    rec(0, 0, 10**18)
    return out


def solve_ip(l, L, b):
    """Exact max number of bins. Returns (z, list of patterns)."""
    m = len(l)
    order = sorted(range(m), key=lambda i: -l[i])
    l2 = [l[i] for i in order]

    @lru_cache(maxsize=None)
    def f(S):
        tot = sum(l2[i] * S[i] for i in range(m))
        if tot < L:
            return 0, ()
        top = next(i for i in range(m) if S[i] > 0)
        # option 1: discard one copy of the top item
        S1 = list(S); S1[top] -= 1
        best = f(tuple(S1)); best = (best[0], best[1])
        if best[0] == tot // L:
            return best
        # option 2: top item goes into a bin; enumerate minimal bins containing it
        av = list(S); av[top] -= 1
        for p in minimal_patterns_bounded(l2, L - l2[top], av) if L - l2[top] > 0 else [tuple([0] * m)]:
            p = list(p); p[top] += 1
            S2 = tuple(S[i] - p[i] for i in range(m))
            v, sol = f(S2)
            if v + 1 > best[0]:
                best = (v + 1, sol + (tuple(p),))
                if best[0] == tot // L:
                    break
        return best
    z, sol = f(tuple(b[i] for i in order))
    inv = [0] * m
    for k, i in enumerate(order):
        inv[i] = k
    sol = [tuple(p[inv[i]] for i in range(m)) for p in sol]
    return z, sol


def gap(l, L, b):
    z, pats, x, y = solve_lp(l, L, b)
    zi, sol = solve_ip(l, L, b)
    return z - zi, z, zi


if __name__ == "__main__":
    for (l, L, b, exp) in [((21, 14, 6), 42, (1, 2, 6), F(43, 42)),
                           ((62, 40, 37, 32, 29, 16, 9, 6, 4), 81, (1, 1, 1, 1, 1, 1, 1, 2, 1), F(20, 21))]:
        g, z, zi = gap(l, L, b)
        print(l, L, b, "z_LP =", z, "z_IP =", zi, "gap =", g, "expected", exp, "OK" if g == exp else "MISMATCH")

"""Exact independent checks for ROBUST.md. Python 3.10+, standard library.

The finite comparison here deliberately distinguishes signed finite-horizon
planning from a physical policy. The infinite-horizon proofs use stationarity.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod
import json


def step(s, z, d):
    v = list(s[1:])+[z]
    v[0] += max(s[0]-d, 0)
    return tuple(v)


def cost(x, d, h, p):
    return h*max(x-d, 0)+p*max(d-x, 0)


def mean(P):
    return sum(x*w for x, w in P)


def sigma(a, b):
    return max(sum(a[k:])-sum(b[k:]) for k in range(len(a)+1))


def discrepancy(P, Q):
    knots = sorted({0} | {x for x, w in P+Q})
    def hinge(R, t):
        return sum(w*max(t-x, 0) for x, w in R)
    curve = [hinge(P, t)-hinge(Q, t) for t in knots]
    assert curve[0] == 0 and curve[-1] == mean(Q)-mean(P)
    variation = sum(abs(x-y) for x, y in zip(curve, curve[1:]))
    assert max(curve)-min(curve) <= variation
    return min(curve), max(curve), variation


@lru_cache(maxsize=None)
def paths(R, n):
    return tuple((tuple(x for x, w in xs), prod(w for x, w in xs))
                 for xs in product(R, repeat=n))


@lru_cache(maxsize=40000)
def carry(P, s):
    def final(ds):
        y = F(0)
        for v, d in zip(s, ds, strict=True):
            y = max(0, y+v-d)
        return y
    return sum(w*final(ds) for ds, w in paths(P, len(s)))


def projection():
    point = ((F(1), F(1)),)
    zero = ((F(0), F(1)),)
    wide = ((0, F(1, 4)), (2, F(1, 2)), (4, F(1, 4)))
    thin = ((1, F(1, 2)), (3, F(1, 2)))
    skew = ((0, F(1, 4)), (2, F(3, 4)))
    assert discrepancy(wide, thin) == (0, F(1, 4), 1)
    laws = [zero, point, wide, thin, skew]
    pairs = [(P, Q) for P in laws for Q in laws if P != Q]
    cases = placements = hybrids = 0
    n = 4
    h, p = 2, 5
    for L, u, (P, Q) in product((1, 2, 3), (F(0), F(3, 4), F(2)), pairs):
        m, M, _ = discrepancy(P, Q)
        shift = L*M
        def value(ds, cut, actual, collect=False):
            nonlocal placements
            state = (0,)*L
            total = gap = F(0)
            for t, d in enumerate(ds):
                R, target = (P, u+shift) if t < cut else (Q, u)
                val = carry(R, state)
                total += val
                if collect:
                    e = carry(actual, state)-val
                    assert L*m <= e <= L*M
                    gap += e
                    placements += 1
                state = step(state, target-val, d)
            return total, gap
        base = sum(w*value(ds, 0, Q)[0] for ds, w in paths(Q, n))/n
        observed = shifted = err = F(0)
        for ds, w in paths(P, n):
            prev, e = value(ds, 0, P, True)
            observed += w*prev/n
            err += w*e/n
            for i in range(1, n+1):
                nxt = value(ds, i, P)[0]
                assert nxt-prev <= shift
                prev = nxt
                hybrids += 1
            shifted += w*prev/n
        assert m <= observed-base <= M
        assert shifted-observed <= shift
        # Cost expressions with the explicit terminal correction removed.
        delta = mean(P)-mean(Q)
        upper = p*delta+(p+h*(L+1))*M
        lower = p*delta+(p+h*(L+1))*m
        assert lower <= p*delta+(p+h)*(observed-base)+h*err <= upper
        assert p*(delta-shift)+(p+h)*(shifted-base) <= upper
        cases += 1
    carry.cache_clear()
    return {"shifted_comparisons": cases, "hybrid_changes": hybrids,
            "conditional_forecasts": placements, "crossing_omega": "1/4", "crossing_W1": "1"}


def replay_positions():
    # Test both replays for (A8), including signed states and controls.
    # The post-order inequality checks preservation of *any* position cap.
    count = 0
    def trajectory(s, orders, demands):
        pos, losses, holdings = [], [], []
        for d, z in zip(demands, orders, strict=True):
            pos.append(sum(s)+z)
            losses.append(max(d-s[0], 0))
            holdings.append(max(s[0]-d, 0))
            s = step(s, z, d)
        return pos, losses, holdings
    for L in (1, 2, 3):
        for s, j, early in product(product((-2, 0, 2), repeat=L), range(L),
                                   product((-1, 1), repeat=2)):
            orders = early+(0, 1, -1)
            for ds in product((0, 2), repeat=5):
                pos, losses, held = trajectory(s, orders, ds)
                for sign in (-1, 1):
                    d = F(3, 2)
                    t = list(s)
                    t[j] += sign*d
                    repaid = orders if sign < 0 else (orders[0]-d, *orders[1:])
                    new, lost, hold = trajectory(tuple(t), repaid, ds)
                    assert all(x <= y for x, y in zip(new, pos, strict=True))
                    a = b = F(0)
                    for i in range(len(ds)):
                        a += lost[i]-losses[i]
                        b += hold[i]-held[i]
                        if sign > 0:
                            assert a <= 0 and b <= (L-j)*d
                        else:
                            assert 0 <= a <= d and b <= 0
                    count += 1
    return count


def dynamic(lead, dist, h, p, signed=True, beta=F(1)):
    """Calculate exact values on integer inputs without enumerating real actions.

    Scaled demands are nonnegative integers. The signed range below is valid
    without an external cap. Carry before the order is between low and high.
    Below -high, increasing the order to -high reduces the arrival penalty
    and leaves zero carry. Above B-low, the excess can be deferred to the
    next receipt. In the physical problem also impose nonnegative orders.
    Cumulative rounding in LEARNING.md makes the integer search exact.
    """
    B = max(d for d, w in dist)
    assert sum(w for _, w in dist) == 1
    @lru_cache(maxsize=None)
    def table(s, dates):
        if dates == 0:
            return F(0), 0
        if dates <= lead:
            choices = (0,)
        else:
            low = high = 0
            for x in s:
                low = max(0, low+x-B)
                high = max(0, high+x)
            lo, hi = (-high, B-low) if signed else (0, max(0, B-low))
            choices = range(lo, hi+1)
        def evaluate(z):
            return sum(w*(cost(s[0], d, h, p)+beta*table(step(s, z, d), dates-1)[0])
                       for d, w in dist)
        return min((evaluate(z), z) for z in choices)
    return table


def finite():
    P = ((0, F(1, 2)), (2, F(1, 4)), (3, F(1, 4)))
    free = dynamic(2, P, 1, 11)
    actual = dynamic(2, P, 1, 11, False)
    zero = (0, 0)
    a, b = free(zero, 9)[0], actual(zero, 9)[0]
    assert (a, b) == (F(52989, 1024), F(52991, 1024))
    s = zero
    issued = []
    for t in range(4):
        v = free(s, 9-t)[1]
        issued.append(v)
        s = step(s, v, 0)
    assert s == (6, 1) and free(s, 5)[1] == -1 and actual(s, 5)[1] == 0
    assert free(s, 5)[0] == F(2707, 128) and actual(s, 5)[0] == F(677, 32)
    pairs = slopes = 0
    for L in (1, 2):
        for beta in (F(1), F(3, 4)):
            f = dynamic(L, P, 1, 11, True, beta)
            grid = list(product(range(-1, 3), repeat=L))
            for n in (L+1, L+3):
                for s in grid:
                    for t in grid:
                        assert f(t, n)[1]-f(s, n)[1] <= sigma(s, t)
                        pairs += 1
                    for j in range(L):
                        t = list(s)
                        t[j] += 1
                        gap = f(tuple(t), n)[0]-f(s, n)[0]
                        assert -11 <= gap <= L-j
                        slopes += 1
            f.cache_clear()
    free.cache_clear()
    actual.cache_clear()
    return {"finite_signed_optimum": str(a), "finite_physical_optimum": str(b),
            "gap": str(b-a), "zero_path_orders": issued+[-1],
            "directed_pairs": pairs, "coordinate_slopes": slopes}


def threshold():
    h = 1
    horizons = ratios = 0
    for L, r in product((1, 2, 3), (F(1, 2), F(3, 4))):
        P = ((0, 1-r), (1, r))
        N = L+1
        R = sum(r**(-j) for j in range(1, N+1))
        cut = h*(R-N)
        for beta in (F(1), F(4, 5)):
            # Direct physical finite-horizon optimization at the threshold.
            f = dynamic(L, P, h, cut, False, beta)
            for T in range(L, 2*L+5):
                full = sum(beta**i*(cut*r if i < L else h*(1-r)*min(i-L+1, N))
                           for i in range(T))
                assert full == f((0,)*L, T)[0]
                horizons += 1
            f.cache_clear()
        # For binary demand, a one-unit reduction from full service loses
        # one unit at the first run of N ones, then renews. Evaluate mean
        # waiting time by solving e_j = 1 + r e_(j+1) + (1-r)e_0.
        a = b = F(0)
        for _ in range(N):
            a, b = 1+r*a, (1-r)+r*b
        assert a/(1-b) == R
        for p in (cut/2, cut, 2*cut):
            delta = -h+(p+h*N)/R
            assert (delta > 0) == (p > cut) and (delta < 0) == (p < cut)
            ratios += 1
    # Simultaneous strict low and high atom witnesses at the same price.
    sharp = []
    for L in (1, 2, 5, 12, 40):
        p, eps = F(3), F(1, (L+2)**2)
        low = ((1, eps), (2, 1-eps))
        high = ((2, 1-eps), (3, eps))
        center = ((2, F(1)),)
        assert eps < h/(h+p) and sum((1-eps)**(-j)-1 for j in range(1, L+2)) < p/h
        assert discrepancy(low, center) == (0, eps, eps)
        assert discrepancy(high, center) == (-eps, 0, eps)
        sharp.append({"lead": L, "shock_probability": str(eps),
                      "low_cost": str((L+1)*eps), "high_cost": str(p*eps)})
    return {"finite_optimum_checks": horizons, "price_sides": ratios, "sharp_examples": sharp}


def run():
    return {"forecast": projection(), "signed_path_comparisons": replay_positions(),
            "finite": finite(), "threshold": threshold()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print(json.dumps(run(), indent=2, sort_keys=True))


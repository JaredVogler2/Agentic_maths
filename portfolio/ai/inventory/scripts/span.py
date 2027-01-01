"""Finite independent checks of the periodic extension, only integer/rational arithmetic."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import gcd
import json


def polynomial(lengths):
    # Build sum_e U_e(z) R_e(z) = U_d(z) by repeated subtraction of lengths,
    # using U_a - z^(a-b) U_b = U_{a-b}. Coefficients keyed by (e, power).
    first = lengths[0]
    a = first
    left = Counter({(a, 0): F(1)})
    for added in lengths[1:]:
        b = added
        right = Counter({(b, 0): F(1)})
        while a != b:
            if a < b:
                a, b, left, right = b, a, right, left
            a -= b
            for (e, i), c in right.items():
                left[e, i+a] -= c
    d = gcd(*lengths)
    assert a == d
    # Adjust R_e(1) without changing the identity, by adding a multiple of
    # U_first / U_d to R_e and subtracting the same multiple of U_e / U_d
    # from R_first.
    def total(e):
        return sum(c for (k, j), c in left.items() if k == e)
    for e in lengths[1:]:
        fix = (F(d, e*len(lengths)) - total(e))*F(d, first)
        for j in range(0, first, d):
            left[e, j] += fix
        for j in range(0, e, d):
            left[first, j] -= fix
    verify = Counter()
    for (e, i), c in left.items():
        for j in range(e):
            verify[i+j] += c
    assert all(total(e) == F(d, e*len(lengths)) for e in lengths)
    assert all(v == int(i < d) for i, v in verify.items())
    assert sum(verify.values()) == d
    return d


def support_xy(lengths):
    # Use an explicit finite pass to check the projected first-tie identity
    # with a genuinely path-dependent terminal factor.
    d = gcd(*lengths)
    jumps = (1,) + tuple(1-e for e in lengths)
    assert sum(jumps) < 0
    m = max(lengths)-1
    n = len(jumps)

    def slope(z, past):
        return 1 if z > 0 else 0 if z < 0 else F(1 + 2*(past % 4), 9)

    @lru_cache(None)
    def follow(history, remaining):
        if not remaining:
            return F()
        return sum(slope(history[-1]+x, history[0]) *
                   (1+follow(history[1:]+(max(history[-1]+x, 0),), remaining-1))
                   for x in jumps)/n

    @lru_cache(None)
    def first(L, b, k):
        start = Counter({(b,): F(1)})
        for step in range(L+k):
            new = Counter()
            for hist, mass in start.items():
                for x in jumps:
                    state = max(hist[-1]+x, 0)
                    if step >= L and state == 0:
                        continue
                    new[(hist+(state,))[-(L+1):]] += mass/n
            start = new
        out = F()
        for hist, mass in start.items():
            if -hist[-1] in jumps:
                out += mass/n * slope(0, hist[0]) * (1+follow(hist[1:]+(0,), 2))
        return out

    @lru_cache(None)
    def projected(L, b, k, j):
        if not j:
            return first(L, b, k)
        return sum(projected(L, max(0,b+x), k, j-1) for x in jumps)/n

    out = Counter()
    for L, b, k in product((1, 2, 3), range(m+3), range(4*d)):
        value = first(L, b, k)
        assert value == projected(L, b, (k//d)*d, k % d)
        out['periodic_projection_cases'] += 1
        out['strictly_positive_cases'] += int(value > 0)
    return out


def paths(lengths):
    d = gcd(*lengths)
    jumps = (1,) + tuple(1-e for e in lengths)
    m = max(lengths)-1
    out = Counter()
    for k in range(7):
        for prefix in product(jumps, repeat=k):
            total = sum(prefix)
            empty = 0
            for x in prefix:
                empty = max(0, empty+x)
            for b in range(m+3):
                stock = [b]
                for x in prefix:
                    stock.append(max(0, stock[-1]+x))
                assert stock[-1] == max(empty, b+total)
                for x in jumps:
                    if stock[-1]+x == 0:
                        assert all(stock[1:]) == all(stock[1+k%d:])
                        out['path_ties'] += 1
                    pre = max(b+x,0)
                    for y in prefix:
                        pre = max(pre+y,0)
                    assert pre == max(empty, b+x+total)
                    if b+total < -1 or b+total > 2*m:
                        assert pre == stock[-1] or min(pre,stock[-1]) > m
                        out['outside_strip'] += 1
                    out['prepend_checks'] += 1
    return out


def run():
    if not __debug__:
        raise SystemExit("Run without -O")
    counts = Counter()
    for size in range(1,6):
        for lengths in combinations(range(1,13),size):
            d = polynomial(lengths)
            assert d == gcd(*lengths)
            counts['polynomials'] += 1
            counts['nontrivial_span_polynomials'] += int(d > 1)
    for lengths in ((2,3),(4,6),(2,4),(3,),(6,10,15),(6,10),(6,12),(1,2,3),(3,6),(5,)):
        counts.update(paths(lengths))
        counts.update(support_xy(lengths))
    return dict(counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(run(), indent=2, sort_keys=True))

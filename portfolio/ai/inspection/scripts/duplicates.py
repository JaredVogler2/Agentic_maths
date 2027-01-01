"""Exact synthetic challenge for DUPLICATES.md. No external solver."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import lcm, prod
from pathlib import Path
from random import Random
import json

DATA = Path(__file__).resolve().parents[1] / "evidence"


def game(array, early, z, t):
    """Return rows of probabilities, in base order then R,S. H has index 0."""
    m = len(array)
    d = m + (3 if early else 2)
    def die(s, weights):
        mass = sum(weights)
        q = [1-s] + [s * v / mass for v in weights]
        assert len(q) == d and sum(q) == 1
        out = [(1-z)/d + z*x for x in q]
        assert 0 < d*z <= F(1,10)
        assert all(1-d*z <= d*x <= 1+d*z for x in out)
        return out
    def point(i):
        return [int(j == i) for j in range(d-1)]
    a, b = m-1, m
    rows = [die(F(1,256) if early else F(1,4), list(r) + [0]*early) for r in array]
    anchor = die(F(0) if early else (1-z)/4, point(a))
    s = F(1,16) if early else F(1,256)
    return rows + [anchor, die(s, point(a)), die(t*s, point(b))]


def injective(dice, excluded=None):
    """Mass of injective outcomes of each subset, all on a common denominator.

    Add one color at a time, assigning it to no die or one new die.
    No exchange, prefix-ordering or last-die restriction is used.
    """
    n = len(dice)
    factors = [lcm(*(p.denominator for p in die)) for die in dice]
    weights = [[int(p * c) for p in die] for die, c in zip(dice, factors)]
    table = [1] + [0]*((1 << n)-1)
    for color in range(len(dice[0])):
        if color == excluded:
            continue
        for mask in range(len(table)-1, -1, -1):
            left = mask
            while left:
                k = left & -left
                table[mask] += weights[k.bit_length()-1][color] * table[mask-k]
                left -= k
    den = prod(factors)
    for mask in range(len(table)):
        table[mask] *= prod(factors[i] for i in range(n) if not mask >> i & 1)
    assert table[0] == den
    return table, den


def oracle(masses, early):
    """All possible optimal last dice by minimizing over all permutations."""
    full = len(masses)-1
    bits = tuple(1 << i for i in range(full.bit_length()))
    n, den = len(bits), masses[0]
    if early:
        val = [0]*full
        for subset in range(1, full):
            val[subset] = min(val[subset-k] + masses[subset-k] for k in bits if subset & k)
        last = [val[full-k] + masses[full-k] for k in bits]
    else:
        last = [n*den - masses[full-k] for k in bits]
    best = min(last)
    return tuple(i for i, x in enumerate(last) if x == best), best


def frontiers(x, y, n, early):
    """Two endpoint costs for every nondominated prefix order.

    A prefix order dominated at both endpoints cannot do better at any
    interior query. Prune within one subset only, always keeping each
    possible last die separate at the final stage.
    """
    full = (1<<n)-1
    bits = [1<<i for i in range(n)]
    if not early:
        return [[(n*x[0]-x[full-k],n*y[0]-y[full-k])] for k in bits]
    dp = [[(0,0)]]
    for s in range(1,full):
        candidates = []
        for k in bits:
            if s & k:
                old = s-k
                candidates.extend((a+x[old],b+y[old]) for a,b in dp[old])
        keep = []
        for a,b in sorted(candidates):
            if not keep or b < keep[-1][1]:
                keep.append((a,b))
        dp.append(keep)
    return [[(a+x[full-k],b+y[full-k]) for a,b in dp[full-k]] for k in bits]


def ratio(array, early, z, counts):
    first, final = (game(array, early, z, t) for t in (F(1,4), F(4)))
    n = len(first)
    # The probability of each injective event is affine in one die's row.
    # Interpolate all subset masses exactly. Reoptimize the permutation each time.
    u, a = injective(first)
    v, b = injective(final)
    x = [b*g for g in u]
    y = [a*g for g in v]
    pool = frontiers(x,y,n,early)
    def ask(t,check=False):
        r = (4*t-1)/15
        num, den = r.numerator, r.denominator
        values = [min((den-num)*g+num*k for g,k in lines) for lines in pool]
        best = min(values)
        result = tuple(i for i,v in enumerate(values) if v == best)
        if check:
            w = [(den-num)*g + num*k for g, k in zip(x, y)]
            assert (result,best) == oracle(w, early)
        counts["ordering_queries"] += 1
        assert result and all(i in (n-2, n-1) for i in result)
        counts["ambiguous_answers"] += len(result) == 2
        return result

    lo, hi = F(1,4), F(4)
    bound = prod(lcm(*(p.denominator for p in die)) for die in first[:-2])
    iterations = 0
    while (hi-lo) * (2*bound*bound) >= 1:
        midpoint = (hi+lo)/2
        result = ask(midpoint, iterations == 0)
        # Deliberately alternate the direction chosen on exact ties.
        chosen = result[iterations % len(result)]
        if chosen == (n-2 if early else n-1):
            lo = midpoint
        else:
            hi = midpoint
        iterations += 1
    out = ((lo+hi)/2).limit_denominator(bound)
    counts["max_bisections"] = max(counts["max_bisections"], iterations)
    assert lo <= out <= hi and F(1,4) < out < F(4)
    assert ask(out, True) == (n-2, n-1)
    # A separate direct probability ratio, with each candidate column excluded.
    base = first[:-2]
    m = len(array)
    probability = []
    for color in (0, m, m+1):
        w, den = injective(base, color)
        probability.append(F(w[-1], den))
    h, ga, gb = probability
    assert (ga-h)/(gb-h) == out
    counts["recovered_ratios"] += 1
    return out


def extrapolate(values, degree):
    """Rational Gauss-Jordan, free coefficients set to zero."""
    rows = []
    for z, ratio in values:
        v = [z**j for j in range(degree+1)]
        rows.append(v + [-a * ratio for a in v] + [F(0)])
    rows.append([F(0)]*(degree+1) + [F(1)]*(degree+2))
    n = 2*(degree+1)
    pivots = []
    for j in range(n):
        k = len(pivots)
        pivot = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        denom = rows[k][j]
        rows[k] = [v / denom for v in rows[k]]
        for i, row in enumerate(rows):
            multiplier = row[j]
            if i != k and multiplier:
                rows[i] = [a - multiplier*b for a, b in zip(row, rows[k])]
        pivots.append(j)
    assert all(not any(row) for row in rows[len(pivots):])
    ans = [F(0)] * n
    for i, j in enumerate(pivots):
        ans[j] = rows[i][-1]
    assert sum(ans[degree+1:]) == 1
    return sum(ans[:degree+1]), n - len(pivots)


def permanent(rows):
    return sum(prod(rows[i][j] for i, j in enumerate(perm)) for perm in permutations(range(len(rows))))


def recover(matrix, early, eps, counts):
    m = len(matrix)
    current = [[int(i == j) for j in range(m)] for i in range(m)]
    p = 1
    degree = m + 2
    d = m + (3 if early else 2)
    for j in range(m):
        arr = [r[:j] + r[j+1:] + [r[j], target[j]] for r, target in zip(current, matrix)]
        values = []
        for i in range(1, 2*degree+2):
            z = eps*i/(d*(2*degree+1))
            values.append((z, ratio(arr, early, z, counts)))
        factor, free = extrapolate(values, degree)
        counts["rank_deficient_systems"] += free > 0
        assert (p*factor).denominator == 1
        p = int(p*factor)
        for i in range(m):
            current[i][j] = matrix[i][j]
        # Check only after solving the oracle-based interpolation.
        assert p == permanent(current)
        counts["column_replacements"] += 1
    counts["matrices"] += 1
    return p


def direct(early, counts):
    """Full assignments and orders for m=1, without the distinct-prefix formula."""
    d = 4 if early else 3
    n = 4
    for t in (F(1,4), F(1), F(4)):
        dice = game([[1,1]], early, F(1,10*d), t)
        masses, den = injective(dice)
        opt, val = oracle(masses, early)
        all_orders = {}
        weights = [lcm(*(p.denominator for p in die)) for die in dice]
        rows = [[int(x*q) for x in die] for die, q in zip(dice, weights)]
        for perm in permutations(range(n)):
            cost = 0
            for draw in product(range(d), repeat=n):
                seen = set()
                for k, i in enumerate(perm, 1):
                    seen.add(draw[i])
                    if len(seen) == d or (early and len(seen) + n-k < d):
                        break
                cost += k * prod(rows[j][draw[j]] for j in range(n))
                counts["order_outcome_pairs"] += 1
            all_orders[perm] = cost
        assert val == min(all_orders.values()) and den == prod(weights)
        for perm, value in all_orders.items():
            if value == val and early:
                assert set(perm[-2:]) == {2,3}
        assert set(opt) == {perm[-1] for perm, value in all_orders.items() if value == val}


def matrices():
    for m in range(1, 4):
        for values in product((0,1), repeat=m*m-m):
            stream = iter(values)
            yield [[1 if i == j else next(stream) for j in range(m)] for i in range(m)], F(1,10)
    rng = Random(1307)
    for m in (4, 5):
        for eps in (F(1,10), F(1,10**6)):
            yield [[int(i == j or rng.randrange(2)) for j in range(m)] for i in range(m)], eps


def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    out = {}
    for early, name in ((True, "early_or_duplicate"), (False, "ordinary")):
        counts = Counter()
        direct(early, counts)
        for matrix, eps in matrices():
            recover(matrix, early, eps, counts)
        out[name] = dict(sorted(counts.items()))
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    result = run()
    assert result == json.loads((DATA / "duplicates.json").read_text())
    print("PASS", sum(v["ordering_queries"] for v in result.values()), "exact ordering queries")

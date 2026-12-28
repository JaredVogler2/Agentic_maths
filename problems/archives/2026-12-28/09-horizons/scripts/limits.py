"""Exact boundary of the simultaneous single-cutoff exclusion test.

Costs and gains use integer units of 20**(-n). Decimal displays are rounded.
"""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from math import comb

if not __debug__:
    raise ValueError("Run with assertions enabled")


def solve(p, n):
    d = 20**n
    x = [p**k * (20-p)**(n-k) for k in range(n+1)]
    y = [(p+3)**k * (17-p)**(n-k) for k in range(n+1)]

    def cap(paths):
        """Smallest common error cap for fractional rejection on these paths."""
        a = b = 0
        for k in reversed(range(n+1)):
            w = x[k] + y[k]
            if a+b+w*paths[k] >= d:
                return F(a*w + (d-a-b)*x[k], d*w)
            a += paths[k]*x[k]
            b += paths[k]*y[k]
        return F(d-b, d)

    all_paths = [comb(n, k) for k in range(n+1)]
    sole = cap(all_paths)
    rows = []
    for j in range(1, n+1):
        paths = all_paths.copy()
        suffix = [comb(n-j, k) for k in range(n-j+1)]
        row = []
        for r in range(j+1):
            left = comb(j, r)
            for k, right in enumerate(suffix):
                paths[k+r] -= left*right
            row.append(cap(paths))
        assert sorted(row) == row and row[0] >= sole and row[-1] == 1
        rows.append(row)

    def boundary(t, strict=False):
        # strict=True uses the largest cutoff possible just below t.
        search = bisect_left if strict else bisect_right
        return [search(row, t)-1 for row in rows]

    def alpha(cuts):
        paths = [1]
        for r in cuts:
            paths = [a+b for a, b in zip(paths+[0], [0]+paths)]
            paths[:r+1] = [0]*(r+1)
        return F(sum(i*j for i, j in zip(paths, x)), d)

    def backward(cuts):
        # Cross-check the event probabilities using conditional recursion.
        prob = [1]*(n+1)
        for j in range(n, 0, -1):
            r = cuts[j-1]
            prob[:r+1] = [0]*(r+1)
            prob = [(20-p)*a+p*b for a,b in zip(prob, prob[1:])]
        return F(prob[0], d)

    vals = sorted({sole} | {t for row in rows for t in row})
    lo, hi = -1, len(vals)-1
    while hi > lo+1:
        m = (lo+hi)//2
        if alpha(boundary(vals[m])) > vals[m]:
            lo = m
        else:
            hi = m
    assert lo >= 0
    left, right = vals[lo], vals[hi]
    before = alpha(boundary(left))
    after = alpha(boundary(right))
    assert before > left and after <= right
    endpoint = min(before, right)
    # For these data the first failure is a jump. Independently verify the
    # two sides of that jump without relying on the binary search.
    assert before > right and endpoint == right > F(10023, 100000)
    old, new = boundary(endpoint, True), boundary(endpoint)
    assert alpha(old) == backward(old) == before
    assert alpha(new) == backward(new) == after
    changes = [(j, a, b) for j, (a, b) in enumerate(zip(old, new), 1) if a != b]
    print(f"p0={p}/20 N={n} fractional unrestricted minimum {float(sole):.12f}")
    print(f"  exclusion for common cap below {endpoint}")
    print(f"  endpoint {float(endpoint):.15f}")
    print(f"  cutoff changes (time, old, new) {changes}")
    print(f"  simultaneous null just below {float(before):.15f} at endpoint {float(after):.15f}")
    print("  PASS. Excluded through common cap 0.10023 inclusive.")


if __name__ == "__main__":
    for p, n in [(6, 68), (10, 71)]:
        solve(p, n)

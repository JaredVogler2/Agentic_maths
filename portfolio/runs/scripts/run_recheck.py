"""Recheck Note 7B from working/failing bit recurrences and successive differences."""

from functools import cache
from itertools import product
from fractions import Fraction as F


def point(case, i, j, l):
    s = i + 1
    if case:
        s += 1 + l
        d = s + j
        k = d + i + 1
    else:
        d = s + j
        k = s + d + l
    assert 1 <= s <= d < k and (s + d > k) == bool(case)
    return k, s, d


@cache
def polynomials(k, h):
    # Evaluate word polynomials in a large base and only retain the first h+1 digits.
    # No product coefficient exceeds 2^(10k), by total word length.
    bits = 10 * k + 2
    mod = 1 << (bits * (h + 1))
    a = [1]
    for i in range(1, 6 * k + 1):
        # Choose the first working bit or an all-failed word.
        a.append(((sum(a[max(0, i - k) :]) << bits) + int(i < k)) % mod)
    return a


def comparison(t, k, s, d, h):
    values = polynomials(k, h)
    K = t * k
    x = values[K + s] * values[K + d]
    y = values[K] * values[K + s + d]
    bits = 10 * k + 2
    mask = (1 << bits) - 1
    return [
        ((x >> (i * bits)) & mask) - ((y >> (i * bits)) & mask) for i in range(h + 1)
    ]


@cache
def formal_polys(k):
    # Ordinary coefficient lists with X^a p^b at position 9a+b.
    # The first forbidden run is at k or immediately follows a working component.
    a = [[1] for _ in range(k)]
    a.append([1] + [0] * 8 + [-1])
    for i in range(k + 1, 5 * k):
        v = a[-1].copy()
        for j, c in enumerate(a[-k - 1]):
            if not c:
                continue
            while len(v) <= 10 + j:
                v.append(0)
            v[j + 10] -= c
        a.append(v)
    return a


def products(t, k, s, d):
    K = t * k
    a = formal_polys(k)
    out = [0] * 80
    for left, right, sign in [(K, K + s + d, -1), (K + s, K + d, 1)]:
        for i, u in enumerate(a[left]):
            if u:
                for j, v in enumerate(a[right]):
                    if v:
                        out[i + j] += sign * u * v
    return out


def forward(a):
    out = []
    while a:
        out.append(a[0])
        a = [y - x for x, y in zip(a, a[1:])]
    return out


def simplex(bound):
    for i in range(bound + 1):
        for j in range(bound + 1 - i):
            for l in range(bound + 1 - i - j):
                yield i, j, l


def check(values, deg):
    # Include a full extra layer to check degree bounds numerically.
    bound = deg + 1
    v = {p: values(p) for p in simplex(bound)}
    for _ in range(3):
        w = {}
        for i, j, l0 in simplex(bound):
            if l0:
                continue
            row = forward([v[i, j, l] for l in range(bound - i - j + 1)])
            for l, val in enumerate(row):
                w[l, i, j] = val
        v = w
    assert min(v.values()) >= 0 and all(x == 0 for p, x in v.items() if sum(p) > deg)
    return sum(x > 0 for x in v.values())


def window():
    for t, case in product((1, 2, 3), (0, 1)):
        v = {p: comparison(t, *point(case, *p), 18) for p in simplex(19)}
        assert v[0, 0, 0][2 * t] == 1
        lo = sum(check(lambda p: v[p][h], h) for h in range(19))
        u = {p: products(t, *point(case, *p)) for p in simplex(2 * t + 2)}
        hi = 0
        for i in range(80):
            a, b = divmod(i, 9)
            if b > a or a > 2 * t + 1:
                assert all(w[i] == 0 for w in u.values())
                continue
            sign = -1 if (a, b) == (t + 1, t) else 1
            hi += check(lambda p: sign * u[p][i], b)

        def enlarged(p):
            k, s, d = point(case, *p)
            j = 9 * (t + 1) + t
            return ((t - 1) * k + s + d - t) * u[p][j] + (19 - t) * u[p][j + 1]

        comb = check(enlarged, t + 1)
        print("recurrence t", t, "region", case, "positive totals", lo, hi, comb)


def fourth():
    exceptions = []
    for k in range(2, 12):
        for s in range(1, k):
            for d in range(s, k):
                row = comparison(4, k, s, d, 10 * k)
                assert row[8] > 0
                if min(row) < 0:
                    exceptions.append((k, s, d))
                    for _ in range(7):
                        row = [x + 20 * y for x, y in zip(row + [0], [0] + row)]
                    assert min(row) >= 0
    assert exceptions == [(10, 7, 7), (11, 7, 7), (11, 7, 8), (11, 8, 8)]
    print("four exceptional polynomials pass multiplication by (1+20w)^7")
    for j in range(3):
        counts = []
        for k in range(10 + j, 10 + j + 3 * 12, 3):
            s = round(F(2 * k, 3))
            counts.append(-comparison(4, k, s, s, 10)[10])
        x = forward(counts)
        assert min(x[:-1]) > 0 and x[-1] == 0
        values = []
        for k in range(12 + j, 12 + j + 3 * 34, 3):
            s = round(F(2 * k, 3))
            w = F(2, 5 * k)
            row = comparison(4, k, s, s, 32)
            # Recheck a slightly stronger threshold from a Horner evaluation.
            val = 0
            for x in reversed(row):
                val = val * w + x
            values.append((-val - F(1, 10**10)) * k**32)
        v = forward(values)
        assert min(v[:-1]) > 0 and v[-1] == 0
    print("each residue class passes the stronger truncation threshold 1e-10")
    for k in range(12, 101):
        s = round(F(2 * k, 3))
        # Direct substitution of p=2/(5k+2), with a common denominator.
        a = 5 * k
        seq = [(a + 2) ** l for l in range(k)] + [(a + 2) ** k - a**k]
        for l in range(k + 1, 4 * k + 2 * s + 1):
            seq.append((a + 2) * seq[-1] - 2 * a**k * seq[-k - 1])
        assert seq[4 * k + s] ** 2 < seq[4 * k] * seq[-1]
    print("direct fourth-block probability reversals from 12 through 100")


def subsets():
    # Count failed sets containing each index directly on all small binary words.
    tests = 0
    for k in (2, 3, 4):
        for n in range(2 * k + 3, 17):
            f = [[0] * (n + 1) for _ in range(n)]
            for w in range(1 << n):
                b = format(w, "0" + str(n) + "b")
                if "0" * k not in b:
                    continue
                for i, c in enumerate(b):
                    if c == "0":
                        f[i][b.count("0")] += 1
            for t in (1, 2, 3):
                K = t * k
                for i in range(K + 1, n - K - 1):
                    s = i - K
                    d = n - 1 - i - K
                    a = comparison(t, k, s, d, n - 1) if max(s, d) < k else None
                    delta = [x - y for x, y in zip(f[i], f[K])]
                    assert min(delta) >= 0 and max(delta) > 0
                    if a:
                        assert delta == a[::-1] + [0]
                    tests += 1
    print("direct subset comparisons", tests)


if __name__ == "__main__":
    window()
    fourth()
    subsets()

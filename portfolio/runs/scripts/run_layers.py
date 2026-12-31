"""Integer finite-difference certificates for Note 7B. Standard library only."""

from collections import defaultdict
from functools import cache
from math import comb as C, factorial
from itertools import product


def triples(degree):
    for a in range(degree + 1):
        for b in range(degree + 1 - a):
            for c in range(degree + 1 - a - b):
                yield (a, b, c)


def sizes(case, x, y, z):
    # Output k,s,d with 1 <= s <= d < k.
    if not case:
        return 2 + 2 * x + y + z, 1 + x, 1 + x + y
    return 3 + 2 * x + y + z, 2 + x + z, 2 + x + y + z


def certificate(f, degree, case, zero=False):
    """Return number of coefficients and number strictly positive."""
    grid = list(triples(degree))
    a = {i: f(*sizes(case, *i)) for i in grid}
    constant = a[0, 0, 0]
    for l in range(3):
        a = {
            i: sum(
                (-1) ** (i[l] - j) * C(i[l], j) * a[i[:l] + (j,) + i[l + 1 :]]
                for j in range(i[l] + 1)
            )
            for i in grid
        }
    assert min(a.values()) >= 0
    if zero:
        assert max(a.values()) == 0
    return len(a), sum(v > 0 for v in a.values()), constant


@cache
def words(n, k, h):
    """Avoiding words with exactly h working positions, via gap inclusion-exclusion."""
    return sum(
        (-1) ** j * C(h + 1, j) * C(n - j * k, h) for j in range(min(h + 1, n // k) + 1)
    )


def count(t, k, s, d, h):
    K = t * k
    return sum(
        words(K + s, k, i) * words(K + d, k, h - i)
        - words(K, k, i) * words(K + s + d, k, h - i)
        for i in range(h + 1)
    )


def probability(n, k):
    # Coefficients of X^a p^b in r_n for X=(1-p)^k.
    return {
        (a, b): (-1) ** a * C(n - a * k, b)
        for a in range(n // k + 1)
        for b in (a, a - 1)
        if 0 <= b <= n - a * k
    }


@cache
def formal(t, k, s, d):
    K = t * k
    out = defaultdict(int)
    for i, j, sign in ((s, d, 1), (0, s + d, -1)):
        for (a, b), u in probability(K + i, k).items():
            for (l, m), v in probability(K + j, k).items():
                out[a + l, b + m] += sign * u * v
    return dict(out)


def all_layers():
    for t, case in product((1, 2, 3), (0, 1)):
        small = positive = tests = good = 0
        for h in range(19):
            n, g, c = certificate(lambda k, s, d: count(t, k, s, d, h), h, case)
            small += n
            positive += g
            if h == 2 * t:
                assert c == 1
        for a in range(2 * t + 2):
            for b in range(a + 1):
                sign = -1 if (a, b) == (t + 1, t) else 1
                n, g, c = certificate(
                    lambda k, s, d: sign * formal(t, k, s, d).get((a, b), 0), b, case
                )
                tests += n
                good += g

        def pair(k, s, d):
            z = formal(t, k, s, d)
            N = (t - 1) * k + s + d
            return (N - t) * z.get((t + 1, t), 0) + (19 - t) * z.get((t + 1, t + 1), 0)

        n, g, c = certificate(pair, t + 1, case)
        print(
            "t",
            t,
            "case",
            case,
            "low",
            small,
            positive,
            "formal",
            tests,
            good,
            "pair",
            n,
            g,
        )


def fourth_small():
    exceptions = []
    total = 0
    for k in range(2, 12):
        for s in range(1, k):
            for d in range(s, k):
                total += 1
                a = [count(4, k, s, d, h) for h in range(8 * k + s + d + 1)]
                assert not any(a[:8]) and a[8] > 0
                if min(a) >= 0:
                    continue
                exceptions.append((k, s, d))
                a = a[8:]
                while a[-1] == 0:
                    a.pop()
                # Q(w) = the remaining polynomial. Use w=y/(10*(1+y)), w=(1+y)/10.
                N = len(a) - 1
                left = [
                    sum(a[h] * 10 ** (N - h) * C(N - h, j - h) for h in range(j + 1))
                    for j in range(N + 1)
                ]
                right = [
                    sum(a[h] * 10 ** (N - h) * C(h, j) for h in range(j, N + 1))
                    for j in range(N + 1)
                ]
                assert min(left) > 0 and min(right) > 0
                print("exception", k, s, d, "degree", N, "h=10", a[2], "positive split")
    assert exceptions == [(10, 7, 7), (11, 7, 7), (11, 7, 8), (11, 8, 8)]
    print(total, "small fourth-block pairs tested")


def certify_sequence(f, base, degree):
    vals = [f(base + 3 * i) for i in range(degree + 2)]
    for i in range(degree + 1):
        assert vals[0] > 0
        vals = [v - u for u, v in zip(vals, vals[1:])]
    assert vals == [0]


def fourth_large():
    def layer(k):
        s = (2 * k + 1) // 3
        return -count(4, k, s, s, 10)

    def truncated(k):
        s = (2 * k + 1) // 3
        return (
            -(10**11)
            * sum(count(4, k, s, s, h) * (5 * k) ** (32 - h) * 2**h for h in range(33))
            - (5 * k) ** 32
        )

    for base in (10, 11, 12):
        certify_sequence(layer, base, 10)
        print("all 11 layer differences positive from", base, "step 3")
    for base in (12, 13, 14):
        certify_sequence(truncated, base, 32)
        print("all 33 truncated differences positive from", base, "step 3")
    assert 2 * 4**33 * 34 * 10**16 < factorial(33) * 30
    print("absolute tail below 1e-16")


if __name__ == "__main__":
    all_layers()
    fourth_small()
    fourth_large()

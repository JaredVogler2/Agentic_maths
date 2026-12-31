"""Exact fair-point reversal gaps and max-norm radii. Standard library only."""

from math import comb
from fractions import Fraction as F
from decimal import Decimal, localcontext
from hashlib import sha256


def avoid(k, n):
    # Inclusion-exclusion for k or more failures in a gap between working bits.
    total = 0
    for j in range(n // k + 1):
        L = n - k * j
        for offset in (j, j - 1):
            if 0 <= offset <= L:
                total += (-1) ** j * (comb(L, offset) << (L - offset))
    return total


def support(k):
    m = k * (k - 1)
    return 2 * m + 7, m + 1, m + 3


def gap(k):
    m = k * (k - 1)
    a, b, c, d = [avoid(k, m + r) for r in (0, 2, 4, 6)]
    return F(a * d - b * c, 1 << (2 * m + 5))


def exact(k):
    # The numerator unit is 2**(-n). Derivatives are for success probabilities.
    n, i, j = support(k)
    cnt = [1 << r for r in range(k)] + [(1 << k) - 1]
    for r in range(k + 1, n + 1):
        cnt.append(2 * cnt[-1] - cnt[r - k - 1])
    works = [None] + [2 * cnt[r - 1] * cnt[n - r] for r in range(1, n + 1)]

    def joint(a, b):
        if a == b:
            return 0
        if a > b:
            a, b = b, a
        both = 4 * cnt[a - 1] * cnt[b - a - 1] * cnt[n - b]
        return 4 * (both - works[a] - works[b] + cnt[n])

    grad = [joint(i, r) - joint(j, r) for r in range(1, n + 1)]
    base = 2 * (works[i] - works[j])
    assert F(base, 1 << n) == gap(k)
    return base, grad


def sci(x):
    with localcontext() as ctx:
        ctx.prec = 16
        return format(Decimal(x.numerator) / Decimal(x.denominator), ".11E")


def gradient_fingerprint(grad, n):
    return sha256(
        b"".join(v.to_bytes((n + 15) // 8, "big", signed=True) for v in grad)
    ).hexdigest()


def report(k):
    n, i, j = support(k)
    d, g = exact(k)
    x = F(1, 2 ** (k + 1))
    m = 1 << n
    D = F(g[j - 1], m)
    delta = F(d, m)
    error = (n - k + 2) ** 2 * x * x / 2
    assert 0 < delta <= 4 * error and D < 0 and g[i - 1] == -g[j - 1]
    assert abs(D + 4 * (k - 3) * x) <= 4 * error

    def h(r):
        return r - k + 1 if 1 <= r <= k else 0

    def estimate(r):
        return h(abs(i - r)) - h(abs(j - r))

    assert sum(abs(estimate(r)) for r in range(1, n + 1)) == 6 * k - 12
    assert all(
        abs(F(v, m) - 4 * x * estimate(r)) <= 8 * error for r, v in enumerate(g, 1)
    )
    print("k", k, "n", n, "gradient fingerprint", gradient_fingerprint(g, n))
    print("gap", sci(delta), "J", sci(D), "one-coordinate tie", sci(-delta / D))
    eps = F(1, 10**280)
    for mode, active, count in [
        ("all", g, 6 * k - 12),
        ("others", [v for t, v in enumerate(g, 1) if t not in [i, j]], 4 * k - 6),
        ("pair", [g[i - 1], g[j - 1]], 2 * k - 6),
    ]:
        L = F(sum(map(abs, active)), m)
        assert abs(L - 4 * x * count) <= 8 * n * error
        nominal = delta / L
        lo, hi = nominal * (1 - eps), nominal * (1 + eps)
        assert 0 < lo < hi < F(1, 2)
        assert L * lo + 4 * n * n * lo**2 < delta < L * hi - 4 * n * n * hi**2
        if mode == "pair":
            assert nominal == -delta / (2 * D)
        print(mode, "L", sci(L), "radius", sci(nominal), "relative bracket +/- 1e-280")
        if k == 33:
            if mode == "all":
                assert F("8e-317") < lo < hi < F("9e-317")
            if mode == "pair":
                assert F("2.5e-316") < lo < hi < F("2.6e-316")


def tail(k):
    q = F(3, 2) * F(3, 4) ** k
    return 8 * k * k * F(9, 8) ** k * q / (1 - q)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    assert gap(32) < 0
    assert all(gap(k) > 0 for k in range(33, 128))
    assert tail(128) < F(1, 10000) and F(129, 128) ** 2 * F(27, 32) < 1
    assert 1 + 7 * F(122, 249) ** 6 - F(3, 4) - F(5, 16) > F(3, 100)
    print("negative at 32, positive at 33 through 127, infinite tail tested at 128")
    for k in (33, 34, 40, 64):
        report(k)

"""Separate check via survivor counts and backwards continuation values.

No import of radius.py. States record the trailing number of failed bits.
The interval check rounds outwards after each transition, including tiny
changes to success probabilities that binary floating point would lose.
"""

from hashlib import sha256
from fractions import Fraction as F
from decimal import Decimal, localcontext


def forced(k, n, j, works):
    # Zero-based site j is pinned to one outcome.
    H = [[1] + [0] * (k - 1)]
    for site in range(n):
        before = H[-1]
        first = sum(before) if site != j or works else 0
        others = before[:-1] if site != j or not works else [0] * (k - 1)
        H.append([first] + others)
    total = sum(H.pop())
    follow = [1] * k
    slope = [0] * n
    for site in range(n - 1, -1, -1):
        before = H.pop()
        no = [*follow[1:], 0]
        yes = follow[0]
        if site == j:
            follow = [yes] * k if works else no
        else:
            slope[site] = sum(before) * yes - sum(a * b for a, b in zip(before, no))
            follow = [u + yes for u in no]
    assert follow[0] == total
    return total, slope


def fair(k):
    m = k * (k - 1)
    n = 2 * m + 7
    gap = 0
    derivative = [0] * n
    for site, coef in ((m, 1), (m + 2, -1)):
        for bit in (0, 1):
            sign = coef * (2 * bit - 1)
            count, ds = forced(k, n, site, bit)
            gap += 2 * sign * count
            derivative = [u + 4 * sign * v for u, v in zip(derivative, ds)]
    return gap, derivative


def directed(k, ps, unit, j, bit, upper):
    h = [unit] + [0] * (k - 1)
    pad = unit - 1 if upper else 0
    for site, p in enumerate(ps):
        if site == j:
            h = [sum(h)] + [0] * (k - 1) if bit else [0] + h[:-1]
        else:
            fail = unit - p
            h = [(p * sum(h) + pad) // unit] + [
                (fail * r + pad) // unit for r in h[:-1]
            ]
    return sum(h)


def round_check(k, gap, grad):
    m = k * (k - 1)
    len(grad)
    unit = 10**380
    for label in ["all", "others", "pair"]:
        vec = [
            u if label == "all" or ((j in [m, m + 2]) == (label == "pair")) else 0
            for j, u in enumerate(grad)
        ]
        norm = sum(abs(i) for i in vec)
        radius = F(gap, norm)
        for sign in (-1, 1):
            travel = int(radius * unit * (1 + F(sign, 10**6)))
            p = [unit // 2 - travel * ((u > 0) - (u < 0)) for u in vec]
            assert all(0 < v < unit for v in p)
            # At the smaller change demand a positive lower bound. At the
            # larger change demand a negative upper bound, all via counts.
            bound = 0
            for j, coef in [(m, 1), (m + 2, -1)]:
                for bit in [True, False]:
                    c = coef if bit else -coef
                    bound += c * directed(k, p, unit, j, bit, sign * c > 0)
            assert sign * bound < 0
            with localcontext() as ctx:
                ctx.prec = 14
                print(
                    label,
                    "distance",
                    Decimal(travel) / unit,
                    "gap",
                    "at least" if sign < 0 else "at most",
                    Decimal(bound) / unit,
                    flush=True,
                )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    for k in (33, 34, 40, 64):
        d, g = fair(k)
        n = len(g)
        assert d > 0 and g[k * (k - 1)] == -g[k * (k - 1) + 2] > 0
        digest = sha256(
            b"".join(q.to_bytes((n + 15) // 8, "big", signed=True) for q in g)
        ).hexdigest()
        with localcontext() as ctx:
            ctx.prec = 12
            print(
                "k",
                k,
                "n",
                n,
                "gap",
                Decimal(d) / (1 << n),
                "gradient fingerprint",
                digest,
                flush=True,
            )
        if k == 33:
            round_check(k, d, g)

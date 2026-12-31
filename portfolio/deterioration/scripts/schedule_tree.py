"""Dyadic tree experiment for Note 17B. Only integers in the core.
Input is the multiset of coefficients AFTER fixing the initial job.
"""

from fractions import Fraction as F
from math import ceil
from itertools import product
from random import Random


def merge(x, y, unit):
    # Apply x followed by y. Keep exact choice bits for reconstruction.
    a, b, c, d, e, f, g, h, mask = x
    A, B, C, D, E, F0, G, H, mask2 = y
    z = (
        A * a,
        A * b + B * unit,
        C * c,
        C * d + D * unit,
        G * e + E * a,
        G * f + F0 * c,
        G * g,
        G * h + E * b + F0 * d + H * unit,
    )
    return tuple(t // unit for t in z) + (mask | mask2,)


def key(t, unit, rho, rate):
    # Geometric intervals. Above 1/2 use the distance from 1 for a and c.
    def bin_id(x, diag):
        side = diag and x * 2 > unit
        if side:
            x = unit - x
        if x <= rho:
            return side, 0, 0
        h = x.bit_length() - 1
        return side, h + 1, (x * rate) >> h

    return tuple(bin_id(t[i], i in (0, 2)) for i in range(6))


def tree(seq, eps):
    n = len(seq)
    assert n >= 2 and 0 < eps <= 1
    h = (n - 1).bit_length()
    N = n + 1
    M = (ceil(10**5 * N**9 / eps) - 1).bit_length()  # rho=2^-M
    rate = ceil(64 * h * (M + 1) / eps)
    extra = (128 * N**6 - 1).bit_length()
    unit = 1 << (M + extra)
    rho = 1 << extra
    data = []
    s = unit
    for i, x in enumerate(seq):
        assert x > 1
        w = unit * x.denominator // x.numerator
        s = s * w // unit
        # left, right
        data.append(
            [
                (unit, s, w, unit, unit, 0, w, 0, 1 << i),
                (w, unit, unit, s, 0, unit, w, 0, 0),
            ]
        )
    total = drops = changes = 0
    while len(data) > 1:
        new = []
        for i in range(0, len(data) - 1, 2):
            keep = {}
            count = 0
            for left, right in product(data[i], data[i + 1]):
                count += 1
                z = merge(left, right, unit)
                k = key(z, unit, rho, rate)
                if k in keep:
                    changes += z[:8] != keep[k][:8]
                    if z[7] >= keep[k][7]:
                        continue
                keep[k] = z
            new.append(list(keep.values()))
            total += count
            drops += count - len(keep)
        if len(data) % 2:
            new.append(data[-1])
        data = new
    best = min(data[0], key=lambda z: z[4] + z[5] + z[7])
    return (
        best[8],
        F(best[4] + best[5] + best[7], unit),
        F(1, 1 << M),
        total,
        drops,
        changes,
    )


def normalized(seq, mask):
    left = [x for i, x in enumerate(seq) if mask >> i & 1]
    right = [x for i, x in enumerate(seq) if not mask >> i & 1]
    z = F(1)
    J = F(1)
    v = F(0)
    for x in left[::-1] + right:
        z = 1 + x * z
        J *= x
        v += z - 1
    return v / J


def exhaustive(seq):
    # Full completion recursion on both outer choices, in integer arithmetic.
    # Normalize all coefficients to the same denominator.
    from math import lcm, prod

    d = lcm(*(x.denominator for x in seq))
    a = [int(x * d) for x in seq]

    def fit(mask):
        l = []
        r = []
        for i, x in enumerate(a):
            (l if mask >> i & 1 else r).append(x)
        total = 0
        u = 1
        v = 1
        for x in l[::-1] + r:
            total = total * d + u * x
            v *= d
            u = x * u + v
        return total

    return F(min(fit(m) for m in range(1 << (len(seq) - 1))), prod(a))


if __name__ == "__main__":
    rng = Random(21119)
    tested = made = thinned = unequal = subopt = 0
    worst = F(1)
    for n in range(2, 15):
        for den in (1, 7, 10**6, 10**90):
            a = sorted([F(1) + F(rng.randint(1, 31), den) for i in range(n)])
            if den == 10**90:
                a[-1] = F(10**120)
            opt = exhaustive(a)
            eps = F(1, 10)
            mask, pred, rho, tests, drops, changes = tree(a, eps)
            value = normalized(a, mask)
            assert pred <= value <= pred + 3 * rho
            assert opt <= value <= (1 + eps) * opt
            made += tests
            thinned += drops
            unequal += changes
            tested += 1
            subopt += value != opt
            worst = max(worst, value / opt)
    print(
        "trees",
        tested,
        "suboptimal",
        subopt,
        "worst excess billionths rounded up",
        ceil((worst - 1) * 10**9),
    )
    print("candidate products", made, "thinned", thinned, "unequal merges", unequal)
    assert unequal > 0

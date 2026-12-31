"""Assignment of slopes to slots with their own positive constants and weights.

The number of upward jumps in the internal b_i/w_i ratios must be bounded
for the polynomial-size guarantee. Exact rational operations throughout.
"""

from itertools import permutations
from fractions import Fraction as F
from math import ceil
from random import Random


def cost(word, b, w):
    z = b[0]
    total = w[0] * z
    for i, r in enumerate(word, 1):
        z = r * z + b[i]
        total += w[i] * z
    return total


def join(u, v):
    a, b, c, d = u
    p, q, r, s = v
    return a * p, p * b + q, c + r * a, d + r * b + s


def scale(x, m):
    if not x:
        return None
    a = x.numerator
    b = x.denominator
    j = a.bit_length() - b.bit_length()
    if j >= 0:
        if a < b << j:
            j -= 1
    elif a << (-j) < b:
        j -= 1
    return j, (m * a // (b << j) if j >= 0 else (m * a << (-j)) // b)


def solve(a, b, w, eps):
    n = len(a)
    assert (
        n > 0 and len(b) == len(w) == n + 1 and min(b) > 0 and min(w) > 0 and min(a) > 1
    )
    assert 0 < eps <= 1
    cuts = [0] + [i for i in range(1, n - 1) if b[i + 1] * w[i] > b[i] * w[i + 1]] + [n]
    spans = list(zip(cuts, cuts[1:]))
    m = ceil(2 * n * len(spans) / eps)
    empty = (1, 0, 0, 0)
    states = [((None,) * len(spans), (empty,) * len(spans), (0,) * n)]
    drops = 0
    for x in sorted(a):
        bins = {}
        for loc, trans, word in states:
            for j, ((lo, hi), occupied) in enumerate(zip(spans, loc)):
                if occupied is None:
                    choices = range(lo + 1, hi + 1)
                else:
                    l, r = occupied
                    choices = ([l - 1] if l > lo + 1 else []) + (
                        [r + 1] if r < hi else []
                    )
                for i in choices:
                    slot = (x, b[i], w[i] * x, w[i] * b[i])
                    if occupied is None:
                        pos = (i, i)
                        new = slot
                    elif i < l:
                        pos = (i, r)
                        new = join(slot, trans[j])
                    else:
                        pos = (l, i)
                        new = join(trans[j], slot)
                    keyloc = loc[:j] + (pos,) + loc[j + 1 :]
                    info = trans[:j] + (new,) + trans[j + 1 :]
                    seq = word[: i - 1] + (x,) + word[i:]
                    key = keyloc, tuple(scale(t, m) for group in info for t in group)
                    if key in bins:
                        drops += 1
                    bins[key] = (keyloc, info, seq)
        states = bins.values()
    best = None
    for loc, trans, seq in states:
        z = b[0]
        obj = z * w[0]
        for a0, b0, c0, d0 in trans:
            obj += c0 * z + d0
            z = a0 * z + b0
        assert obj == cost(seq, b, w)
        best = min(best, (obj, seq)) if best else (obj, seq)
    return best, len(spans), drops


def good(word, b, w):
    start = 0
    n = len(word)
    for i in [t for t in range(1, n - 1) if b[t + 1] * w[t] > b[t] * w[t + 1]] + [n]:
        u = word[start:i]
        rising = False
        for x, y in zip(u, u[1:]):
            if rising and x > y:
                return False
            if x < y:
                rising = True
        start = i
    return True


if __name__ == "__main__":
    rng = Random(616)
    total = checked = losses = merges = 0
    blocks = set()
    for n in range(3, 8):
        for rep in range(12):
            a = [
                rng.randint(2, 8) if rep % 2 else 1 + F(rng.randint(1, 20), 500)
                for _ in range(n)
            ]
            w = [rng.randint(1, 9) for _ in range(n + 1)]
            ratios = sorted([rng.randint(1, 40) for _ in range(n + 1)], reverse=True)
            if rep % 3:
                p = rng.randint(1, n - 1)
                ratios[p:] = sorted(
                    [rng.randint(1, 80) for _ in ratios[p:]], reverse=True
                )
            b = [r * u for r, u in zip(ratios, w)]
            opt = None
            for v in permutations(a):
                total += 1
                y = cost(v, b, w)
                if opt is None or y < opt:
                    opt = y
                    valid = True
                if y == opt:
                    valid = valid and good(v, b, w)
            assert valid
            eps = F(1, 4)
            (cost0, word), h, count = solve(a, b, w, eps)
            blocks.add(h)
            assert good(word, b, w)
            assert opt <= cost0 <= opt * (1 + eps)
            merges += count
            checked += 1
            losses += cost0 > opt
    print(
        "trials",
        checked,
        "permutations",
        total,
        "runs",
        sorted(blocks),
        "merged",
        merges,
        "suboptimal",
        losses,
    )
    # A jump at slot two can put the largest coefficient in the interior.
    b = (10, 1, 100, 10)
    w = (1, 1, 1, 1)
    scores = sorted((cost(v, b, w), v) for v in permutations((2, 3, 4)))
    assert scores[:2] == [(723, (3, 4, 2)), (730, (4, 3, 2))]
    assert solve((2, 3, 4), b, w, F(1, 10))[0] == scores[0]
    print("unrestricted and best global V on three slots", scores[:2])

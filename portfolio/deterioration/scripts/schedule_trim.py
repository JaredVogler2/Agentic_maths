"""Two-key approximation for the sum of completion times. No floating point in the algorithm."""

from fractions import Fraction as F
from itertools import permutations
from math import ceil
from random import Random


def cell(x, y, m):
    """Return a dyadic interval for x/y >= 1, subdivided m ways."""
    j = x.bit_length() - y.bit_length()
    if x < y << j:
        j -= 1
    assert j >= 0
    return j, m * x // (y << j)


def score(word):
    z = total = F(1)
    for a in word:
        z = 1 + a * z
        total += z
    return total


def schedule(coefficients, epsilon, mirror=True):
    """Input AFTER fixing the initial job. Return word, exact cost, bound, max cells and merges.

    Coefficients are integers or Fractions. The bit mask encodes left/right
    choices, with reflection of a partial word implemented by complementing.
    """
    n = len(coefficients)
    assert n and 0 < epsilon <= 1
    seq = sorted(map(F, coefficients))
    assert seq[0] > 1
    m = ceil(F(2 * n) / epsilon)
    bound = F(1)
    J = Q = 1
    states = [(1, 1, 0, 0)]
    peak = collisions = 0
    for i, x in enumerate(seq):
        num = x.numerator
        den = x.denominator
        J *= num
        Q *= den
        bins = {}
        removed = []
        for p, s, c, mask in states:
            for left in (True, False):
                bits = 2 * mask + int(left)
                if left:
                    u, v, w = Q + num * p, den * s + J, den * c + num * p
                else:
                    u, v, w = den * p + J, Q + num * s, den * c + num * s
                if mirror and u > v:
                    u, v = v, u
                    bits ^= (1 << (i + 1)) - 1
                key = cell(u, J, m), cell(v, J, m)
                z = u, v, w, bits
                if key in bins:
                    collisions += 1
                    a = bins[key]
                    if (w, u, v, bits) >= (a[2], a[0], a[1], a[3]):
                        z, a = a, z
                    removed.append((key, a))
                bins[key] = z
        states = list(bins.values())
        peak = max(peak, len(states))
        b = F(1)
        for key, (u, v, w, _) in removed:
            U, V, W, _ = bins[key]
            assert W <= w
            if U * b.denominator > u * b.numerator:
                b = F(U, u)
            if V * b.denominator > v * b.numerator:
                b = F(V, v)
        assert b <= 1 + F(1, m)
        bound *= b
    p, s, c, bits = min(states, key=lambda x: x[2])
    value = F(c, Q) + n + 1
    left = []
    right = []
    for j, x in enumerate(seq):
        (left if bits >> (n - 1 - j) & 1 else right).append(x)
    word = tuple(left[::-1] + right)
    assert score(word) == value
    assert bound <= 1 + epsilon
    return word, value, bound, peak, collisions


def greedy(seq):
    u = v = 1
    l = []
    r = []
    for x in sorted(seq, reverse=True):
        if u <= v:
            u = 1 + x * u
            l.append(x)
        else:
            v = 1 + x * v
            r.append(x)
    return tuple(l + r[::-1])


def complete(seq):
    return min(map(score, permutations(seq)))


def demo(values, epsilon):
    if len(values) < 2 or min(values) <= 1 or not 0 < epsilon <= 1:
        raise SystemExit("Use at least two coefficients above 1 and epsilon in (0,1].")
    a = sorted(values, reverse=True)
    w, c, b, peak, _ = schedule(a[1:], epsilon)
    g = greedy(a[1:])
    opt = min((c, w), (score(g), g))
    print("order", *[str(q) for q in (a[0],) + opt[1]])
    print("cost", opt[0])
    print("lower bound", c / b)
    print("relative gap at most", float(ceil((opt[0] * b / c - 1) * 10**9) / 10**9))
    print("peak cells", peak)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "coefficients",
        type=F,
        nargs="*",
        help="a=1+alpha values including first job. Use integers, decimal strings or fractions.",
    )
    parser.add_argument("--epsilon", type=F, default=F(1, 10))
    parser.add_argument(
        "--stress",
        action="store_true",
        help="Also test suffix lengths 120 and 240. Requires more time and memory.",
    )
    args = parser.parse_args()
    if args.coefficients:
        demo(args.coefficients, args.epsilon)
        raise SystemExit()
    rng = Random(627130)
    tests = losses = ties = merges = diffs = 0
    worst = F(1)
    for n in range(2, 8):
        for trial in range(11):
            den = [1, 7, 911, 10**6][trial % 4]
            seq = [1 + F(rng.randint(1, 30), den) for _ in range(n)]
            lo = complete(seq)
            ties += len(set(seq)) < n
            for e in [F(1, 50), F(1, 4), F(1)]:
                w, y, b, peak, l = schedule(seq, e)
                assert lo <= y <= b * lo
                _, y2, b2, _, _ = schedule(seq, e, False)
                assert lo <= y2 <= b2 * lo
                diffs += y2 != y
                worst = max(worst, y / lo)
                merges += l
                tests += 1
                losses += y > lo
    print("mirror disagreements", diffs)
    print(
        "exact comparisons",
        tests,
        "nonoptimal",
        losses,
        "tied instances",
        ties,
        "pruned",
        merges,
        "worst fraction",
        worst,
    )
    seq = [13, 12, 11, 10, 3, 2]
    w, y, b, p, l = schedule(seq, F(1, 100))
    assert y == 122849 and score(greedy(seq)) == 122850
    print("seven-job test", tuple(map(int, w)), y, "greedy", score(greedy(seq)))
    for n in (30, 60, 120, 240) if args.stress else (30, 60):
        for den in (25, 5000):
            seq = [1 + F(rng.randint(1, 100), den) for _ in range(n)]
            w, y, b, peak, l = schedule(seq, F(1, 10))
            print(
                "suffix length",
                n,
                "denominator",
                den,
                "peak",
                peak,
                "merges",
                l,
                "bound at most",
                float(ceil(b * 10**6) / 10**6),
                "ratio to greedy",
                round(float(y / score(greedy(seq))), 9),
            )

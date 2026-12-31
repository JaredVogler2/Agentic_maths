"""Finite strip certificates for orders 3 and 7, with independent exact arithmetic.
These are sufficient for a continuum of thresholds and all larger real powers
via the induction and integral argument in the note.
"""

from fractions import Fraction as F
from math import factorial, lcm
from collections import Counter


def law(split):
    s = {3: F(1, 4), 0: F(3, 4)}
    a = {0: F(7, 16), 2: F(3, 8), 4: F(3, 16)} if split else {0: F(1, 2), 3: F(1, 2)}
    assert sum(a.values()) == 1 and min(a.values()) > 0
    assert sum(k * p for k, p in a.items()) == F(3, 2)
    assert sum(k * k * p for k, p in a.items()) == F(9, 2)
    # All input from the original two independent probabilities.
    g = Counter()
    for v, p in s.items():
        for u, w in a.items():
            g[v - u] += p * w
    base = F(19, 16)
    assert base**6 > F(11, 4)  # exp(1)<11/4
    assert sum(p * base**k for k, p in g.items()) < F(15, 16)
    d = lcm(*(p.denominator for p in g.values()))
    return {i: int(p * d) for i, p in g.items()}, d


def nextrow(old, law):
    row = Counter()
    for j, q in law.items():
        for k, p in old.items():
            row[max(0, k + j)] += p * q
    return row


def controls(p, z, k):
    # Bernstein coefficients on [z,z+1] of E(max(W-s,0)^k).
    terms = [(r - z, w) for r, w in p.items() if r > z]
    return [
        sum(w * x ** (k - i) * (x - 1) ** i for x, w in terms) for i in range(k + 1)
    ]


def audit():
    u, pu = law(False)
    g, pg = law(True)
    U = G = {0: 1}
    N = 240
    totals = Counter()
    for n in range(1, N + 1):
        U, G = nextrow(U, u), nextrow(G, g)
        assert sum(U.values()) == pu**n and sum(G.values()) == pg**n
        for order, scale, base in [(3, F(1), 1), (7, F(7, 8), 2)]:
            if n < base:
                continue
            for z in range(3 * base if n == base else 3):
                v = controls(U, z, order)
                r = controls(G, z, order)
                for x, y in zip(v, r):
                    assert scale.numerator * x * pg**n >= scale.denominator * y * pu**n
                    totals[order] += 1
                if n == N:
                    err = 16 * F(15, 16) ** (N + 1) * factorial(order) * 6**order
                    margin = min(
                        scale * F(x, pu**N) - F(y, pg**N) for x, y in zip(v, r)
                    )
                    assert margin > err
                    print(
                        "order",
                        order,
                        "interval",
                        z,
                        "lower slack exceeds",
                        int(margin),
                        "remaining error below",
                        float(err),
                    )
    print("Bernstein coefficient comparisons", dict(sorted(totals.items())))
    print("upper and split laws", sorted(u.items()), sorted(g.items()))


if __name__ == "__main__":
    audit()

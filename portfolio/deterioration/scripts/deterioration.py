"""Symbolic endpoint inequalities and cost identities for regular schedules."""

from itertools import permutations
from random import Random
from math import prod
import sympy as s


def p(W):
    a = 1
    for x in reversed(W):
        a = 1 + x * a
    return a


def suffix(W):
    return p(W[::-1])


def valley(W):
    m = W.index(min(W))
    return all(a > b for a, b in zip(W[:m], W[1 : m + 1])) and all(
        a < b for a, b in zip(W[m:], W[m + 1 :])
    )


def cost(W):
    return sum(prod(W[i:j]) for i in range(len(W)) for j in range(i + 1, len(W) + 1))


def main():
    h, d = s.symbols("h d")
    for m in range(2, 6):
        x = 2 + h + (m - 1) * d
        ds = []
        for rank in permutations(range(m)):
            if not valley(rank) or {rank[0], rank[-1]} != {m - 1, m - 2}:
                continue
            W = [2 + h + j * d for j in rank]
            poly = s.Poly((x + 2 * d) * p(W) - (x + d) * suffix(W), d, h)
            assert all(i >= 1 and z > 0 for (i, j), z in poly.terms())
            ds.append(poly.coeff_monomial(d))
        print(
            "inner length",
            m,
            "number of polynomials",
            len(ds),
            "linear minima",
            min(ds),
        )
    x = 2 + 5 * d + h
    f = s.Poly((x - d) ** 2 * (x + 2) - 2 * (x + d) * (2 * x - d), h, d)
    assert all(a > 0 for a in f.coeffs()) and f.coeff_monomial(d**2) == 36
    print("propagation", f.as_expr())
    r = Random(261217)
    for _ in range(1500):
        W = [r.randint(2, 24) for j in range(r.randint(2, 13))]
        i, j = sorted(r.sample(list(range(len(W))), 2))
        L, B, R = W[:i], W[i : j + 1], W[j + 1 :]
        H = B[1:-1]
        a, b = B[0], B[-1]
        U, V = suffix(L), p(R)
        assert cost(W) - cost(L + B[::-1] + R) == (U - V) * (p(B) - suffix(B))
        assert cost(W) - cost(L + [b] + H + [a] + R) == (a - b) * (
            U * p(H) - V * suffix(H)
        )
    print("block comparison identities", 3000)


if __name__ == "__main__":
    main()

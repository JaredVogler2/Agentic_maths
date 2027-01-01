"""Finite stress tests for the two-judge construction. The general argument is in JUDGMENT.md."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt, prod
from random import Random

from solve import point_totals


def groups():
    low = ("100", "010", "001")
    high = ("110", "011", "101")
    pad = "110"
    assert all(x not in ("000", "111") for x in low+high+(pad,))
    assert point_totals(1, *map(int, pad)) == (0, 1, 2)

    def heads(blocks):
        return tuple(sum(map(int, column)) for column in zip(*blocks))

    for a in range(1, 5):
        human = low*a + (pad,)
        changed = high*a + (pad,)
        m = len(human)
        base = heads(human)
        assert base == (a+1, a+1, a)
        assert point_totals(m, *base) == point_totals(m, *heads(changed)) == (m-1, m, m+1)
        # Select any supported vote independently on every comparison.
        choices = [sorted(set(pair)) for pair in zip("".join(human), "".join(changed))]
        good = Counter()
        for ballot in product(*choices):
            y = [sum(map(int, ballot[j::3])) for j in range(3)]
            if point_totals(m, *y) == point_totals(m, *base):
                v = tuple(x-b for x, b in zip(y, base))
                assert len(set(v)) == 1
                good[v[0]] += 1
        assert set(good) == set(range(a+1))
        if a == 1:
            assert tuple(x-b for x, b in zip(base, heads(changed))) == (-1, -1, -1)
    print("Transitive three-comparison blocks and attainable changes checked for a = 1 through 4.")


def primes(n, r):
    found = []
    p = n+r+17
    while len(found) < n:
        if all(p % i for i in range(2, isqrt(p)+1)):
            found.append(p)
        p += 1
    return found


def coefficients(prime, triple):
    P = prod(prime[i] for i in triple)
    q0 = sum((P//prime[i])*pow(P//prime[i], -2, prime[i]) for i in triple) % P
    assert 1 <= q0 < P
    for j in range(1, len(prime)+2):
        q = q0+j*P
        if all(q % p for p in prime):
            break
    else:
        raise AssertionError("No admissible auxiliary denominator")
    assert P < q < (len(prime)+2)*P
    a, rem = divmod(q*sum(P//prime[i] for i in triple)-1, P)
    assert not rem and 1 <= a and 4*a < q
    assert Q(1, P*q)+Q(a, q) == sum(Q(1, prime[i]) for i in triple)
    # Coefficients modulo each element prime after multiplication by it.
    for i, p in enumerate(prime):
        assert q % p
        if i in triple:
            assert pow((P//p)*q, -1, p) == 1
        else:
            assert (P*q) % p
    return P, q, a


def check_family(n, triples, stats):
    prime = primes(n, len(triples))
    data = [coefficients(prime, s) for s in triples]
    rhs = sum(Q(1, p) for p in prime)
    lhs = [Q(1, P*q)+Q(a, q) for P, q, a in data]
    covers = 0
    # Test every candidate of the required cardinality, including overlaps.
    for subset in combinations(range(len(data)), n//3):
        genuine = len({i for j in subset for i in triples[j]}) == n
        assert genuine == (sum(lhs[i] for i in subset) == rhs)
        covers += genuine
        stats["subsets"] += 1
    stats["triples"] += len(triples)
    stats["covers"] += covers
    stats["feasible" if covers else "infeasible"] += 1


def tests():
    stats = Counter()
    # All 256 tripartite instances for three parts of size two.
    universe = list(product(range(2), range(2, 4), range(4, 6)))
    for k in range(256):
        check_family(6, [s for j, s in enumerate(universe) if k >> j & 1], stats)
    rng = Random(4124)
    for n in (3, 6, 9, 12):
        triples = list(combinations(range(n), 3))
        for k in range(80):
            family = rng.sample(triples, min(len(triples), rng.randint(1, 11)))
            if k % 2 and n > 3:
                family = sorted(set(family) | {tuple(range(i, i+3)) for i in range(0, n, 3)})
            check_family(n, family, stats)
    assert stats["feasible"] + stats["infeasible"] == 576
    assert min(stats["feasible"], stats["infeasible"]) > 0
    print("Reduction checks passed on 576 families, including all 256 two-by-two-by-two cases.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    groups()
    tests()

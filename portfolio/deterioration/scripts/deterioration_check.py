"""Exhaustive checks by the original completion-time recursion, using integers."""

from itertools import permutations
from math import factorial


def pattern(a):
    # Input is in decreasing order. Remove the largest coefficient first.
    l = []
    r = []
    for i, x in enumerate(a[1:]):
        (l if i % 4 in (0, 3) else r).append(x)
    return (a[0],) + tuple(l + r[::-1])


def rule(a, den):
    # Implement Algorithm P by comparing the end scores in exact arithmetic.
    left = []
    right = []
    U, V = 1, 1
    D, E = 1, 1
    for x in a[1:]:
        if U * E <= V * D:
            left.append(x)
            D *= den
            U = D + x * U
        else:
            right.append(x)
            E *= den
            V = E + x * V
    return (a[0],) + tuple(left + right[::-1])


def alternatives(a):
    def generate(L, B, R):
        if len(B) == 1:
            yield (a[0],) + L + B + R
        else:
            yield from generate(L + B[:1], B[1:], R)
            yield from generate(L, B[1:], B[:1] + R)

    # Fix the second-largest coefficient on the left to quotient reversal.
    yield from generate(a[1:2], a[2:], ())


def value(seq, den):
    # Completion and total after i+1 jobs scaled by den**i.
    t = total = scale = 1
    for x in seq[1:]:
        scale *= den
        t = scale + x * t
        total = total * den + t
    return total


def main():
    total = 0
    vs = 0
    for den, base, step in [(1, 2, 1), (3, 7, 11), (10000, 20000, 1), (5, 29, 2)]:
        for n in range(3, 21):
            a = tuple(base + i * step for i in reversed(range(n)))
            best = pattern(a)
            rev = (a[0],) + best[:0:-1]
            c = value(best, den)
            assert rule(a, den) == best and value(rev, den) == c
            if n <= 9:
                for w in permutations(a):
                    v = value(w, den)
                    assert (v == c and w in (best, rev)) or (
                        v > c and w not in (best, rev)
                    )
                total += factorial(n)
            seen = 0
            for w in alternatives(a):
                assert w == best or value(w, den) > c
                seen += 1
            assert seen == 2 ** (n - 3)
            vs += seen
        print(
            "checked denominator", den, "base numerator", base, "step numerator", step
        )
    print("all-permutation candidates", total, "V candidates modulo reversal", vs)
    bad = (14, 13, 12, 11, 10, 3, 2)
    heuristic = rule(bad, 1)
    optimum = min(permutations(bad), key=lambda w: value(w, 1))
    print("irregular heuristic", heuristic, value(heuristic, 1))
    print("irregular optimum", optimum, value(optimum, 1))
    assert (value(heuristic, 1), value(optimum, 1)) == (122850, 122849)
    regular = pattern(tuple(range(16, 1, -1)))
    print("regular example", regular, value(regular, 1))


if __name__ == "__main__":
    main()

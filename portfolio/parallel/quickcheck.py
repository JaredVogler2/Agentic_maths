"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def parallel():
    """13. Evaluate both log-density derivatives directly for rational exp(t)."""

    def derivative(groups, a, b):
        r = s = F(0)
        for rate, n in groups:
            u, v = a**rate, b**rate
            r += F(n * rate * v, u - v)
            s += F(n * rate**2 * u * v, (u - v) ** 2)
        return r - s / r

    cases = [
        ([(1000, 1), (1001, 7), (1280, 13)], [(1001, 8), (1281, 13)], 101, 100, 770),
        (
            [(660, 1), (661, 10), (818, 11), (2100, 12)],
            [(661, 11), (819, 11), (2099, 12)],
            61,
            60,
            45,
        ),
    ]
    for i, (left, right, a, b, bound) in enumerate(cases):
        x, y = ([r for r, n in g for _ in range(n)] for g in (left, right))
        diff = [q - p for p, q in zip(x, y)]
        assert x == sorted(x) and y == sorted(y) and len(x) == len(y) == [21, 34][i]
        signs = [v for v in diff if v]
        assert diff[0] == 1 and signs == sorted(signs, reverse=True)
        assert set(signs) <= {-1, 1} and sum(diff) >= 0
        assert (sum(x) == sum(y)) == bool(i)
        delta = (derivative(left, a, b) - derivative(right, a, b)) * 10**6
        assert -bound < delta < 1 - bound
    return (
        "negative log-ratio slopes for 21 and 34 components, equal total hazard for 34"
    )


if __name__ == "__main__":
    print(parallel())

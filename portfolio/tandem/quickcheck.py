"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def tandem():
    """6B. Direct clearing calculation at routing probability one half."""
    p = F(1, 2)
    u = 2 / (2 - p)
    b = F(2, 5) * (1 - F(179, 1000) * p + F(78, 1000) * p**2)
    c = F(2, 5)

    def actions(h):
        v = {(0, 0): F(0)}
        gap = {}
        for total in range(1, 5):
            for i in range(total + 1):
                j = total - i
                a = v.get((i - 1, j), 0)
                z = v.get((i, j - 1), 0)
                k = b * i + c * j
                expense = h * i + j + b * i * a + c * j * z
                first = (expense + u * ((1 - p) * a + p * v.get((i - 1, j + 1), 0))) / (
                    k + u
                )
                second = (expense + z) / (k + 1)
                if i * j:
                    gap[i, j] = first - second
                v[i, j] = min(first, second) if i * j else (first if i else second)
        return gap

    x, y = (actions(F(h))[1, 1] for h in (0, 1))
    h = -x / (y - x) + p / 10000
    gap = actions(h)
    assert min(map(abs, gap.values())) > p / 50000

    def choose(i, j):
        return 1 if gap[i, j] < 0 else 2

    assert (
        [choose(i, 1) for i in range(1, 4)]
        == [choose(1, i) for i in range(1, 4)]
        == [1, 2, 1]
    )
    return "station choices 1, 2, 1 along both axes in the clearing model at p=1/2"


if __name__ == "__main__":
    print(tandem())

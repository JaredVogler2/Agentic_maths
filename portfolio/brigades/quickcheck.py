"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
from itertools import combinations_with_replacement
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def brigades():
    """2. Count cycles directly on short grids at speeds 4, 3, 2, 1."""
    cycles = set()
    supports = set()
    for q in range(1, 13):
        for start in combinations_with_replacement(range(q + 1), 3):
            pos = start
            states = []
            while pos not in states:
                states.append(pos)
                x, y, z = pos
                t = q - z
                third = min(y + 2 * t, q)
                second = min(x + 3 * t, third)
                first = min(4 * t, second)
                pos = first, second, third
            if pos != start:
                continue
            cycle = tuple(sorted(tuple(F(v, q) for v in item) for item in states))
            cycles.add(cycle)
            a = (0,) + start + (q,)
            supports.add(tuple(a[i] < a[i + 1] for i in range(4)))
    periods = sorted(map(len, cycles))
    assert periods == [1, 2, 4, 4, 4] and len(supports) == 15
    return "5 cycles with periods 1, 2, 4, 4, 4 on grids through denominator 12"


if __name__ == "__main__":
    print(brigades())

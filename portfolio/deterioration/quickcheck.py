"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from itertools import permutations
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def deterioration():
    """17. Compare the end-filling order to all 7! schedules in each example."""

    def cost(seq):
        now = total = 0
        for r in seq:
            now = 1 + r * now
            total += now
        return total

    def test(values):
        seq = [values[0]] + [0] * 6
        for i, v in zip([1, 6, 5, 2, 3, 4], values[1:]):
            seq[i] = v
        optimum = min(map(cost, permutations(values)))
        return cost(seq), optimum

    a, b = test([14, 13, 12, 11, 10, 9, 8])
    assert a == b
    assert test([14, 13, 12, 11, 10, 3, 2]) == (122850, 122849)
    return "regular optimum %d, irregular rule 122,850 versus optimum 122,849" % a


if __name__ == "__main__":
    print(deterioration())

"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def queues():
    """4. Count outcomes with integer weights and waits in thirds of a unit."""

    def counts(law):
        ways = {0: 1}
        for _ in range(40):
            nxt = {}
            for prior, v in ways.items():
                for service, p in [(0, 3), (3, 1)]:
                    for arrival, r in law:
                        w = max(0, prior + service - arrival)
                        nxt[w] = nxt.get(w, 0) + v * p * r
            ways = nxt
            yield sum(w * w * ways[w] for w in ways)

    ref = counts([(0, 8), (3, 8)])
    other = counts([(0, 7), (2, 6), (4, 3)])
    ratios = [F(g, f) for f, g in zip(ref, other)]
    assert [n + 1 for n, r in enumerate(ratios) if r > 1] == list(range(6, 26))
    assert ratios.index(max(ratios)) + 1 == 11
    return (
        "second moment exceeds reference at steps 6 to 25 of 40, peak excess %.4f%%"
        % (100 * (max(ratios) - 1))
    )


if __name__ == "__main__":
    print(queues())

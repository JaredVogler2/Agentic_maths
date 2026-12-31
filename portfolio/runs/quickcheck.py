"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def runs():
    """7. Count the binary strings with no bad run using their last working bit."""
    k = 33
    n = 2 * k * (k - 1) + 7
    good = [1 << i for i in range(k)]
    while len(good) <= n:
        good.append(sum(good[-k:]))

    def pivotal(m, i):
        return good[i - 1] * good[m - i]

    i = (k - 1) * k + 1
    assert pivotal(n, i + 2) < pivotal(n, i)
    # Test the preceding length at all eligible anchors against later first-half sites.
    for t in range(2, k + 1):
        a = t * k + 1
        for j in range(a + 1, n // 2 + 1):
            assert pivotal(n - 1, j) > pivotal(n - 1, a)
    return "run length 33, reversal at length %d between positions %d and %d" % (
        n,
        i,
        i + 2,
    )


if __name__ == "__main__":
    print(runs())

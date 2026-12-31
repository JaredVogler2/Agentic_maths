"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def rain():
    """9D. Fit 100 interior sites and both endpoints for c=1/2 and B=1."""
    c = F(1, 2)
    m = 10**8 + 1
    T = m * (1 + c) + 1
    # Construct a sparse local fit from 100 interior observations plus endpoints.
    ids = [0] + [1 + j * (2 * m - 1) // 99 for j in range(100)] + [2 * m + 1]
    times = [j // 2 * (1 + c) + j % 2 for j in ids]
    Q = [(1 - c) * t + 2 * c * (j % 2 and j != 2 * m + 1) for j, t in zip(ids, times)]
    drift = 1 + F(202) / T
    pieces = []
    for i in range(1, len(ids)):
        d = times[i] - times[i - 1]
        h = Q[i] - Q[i - 1]
        low = max(-drift * d, h - c * drift * d)
        high = min(drift * d, h + c * drift * d)
        assert low <= high
        pieces.append((low, high, d, h))
    # Distribute the required X increment greedily from the far end.
    extra = T - sum(t[0] for t in pieces)
    X = Y = F(0)
    for a, b, d, h in reversed(pieces):
        dx = a + min(extra, b - a)
        extra -= dx - a
        dy = (h - dx) / c
        assert max(abs(dx), abs(dy)) <= drift * d
        X += dx
        Y += dy
    assert (X, Y, extra) == (T, -T, 0)
    # Compare the general bounds of (C7) and the sparse path construction.
    ratio = (m * (1 + c) ** 2 - 3) / (m * (1 + c * c) + 9) / drift
    assert F("1.79999") < ratio < F(9, 5)
    return (
        "one 102-site fit passes and the formula gives a full/local lower bound of %.8f"
        % float(ratio)
    )


if __name__ == "__main__":
    print(rain())

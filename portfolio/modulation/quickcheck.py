"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def modulation():
    """15C. Prove a positive coefficient increase at shape 19 and 3,499 states."""

    def arc(q, n):
        return sum(F((-1) ** j, (2 * j + 1) * q ** (2 * j + 1)) for j in range(n))

    # Upper bound on pi by Machin's identity with alternating-series endpoints.
    w = (16 * arc(5, 9) - 4 * arc(239, 4)) / 3499
    d = F(8978547, 10**10)
    assert 0 < w < F(1, 1000)
    assert d > (w - w**3 / 6 + w**5 / 120) / (1 - w * w / 2)

    def real_l(x):
        # Real part of ((1+z/19)^(-19)+z-1)/z^2, z=x*(d+i).
        a, b = x * d, x
        u, v = 1 + a / 19, b / 19
        denom = u * u + v * v
        r, s = F(1), F(0)
        for _ in range(19):
            r, s = (r * u + s * v) / denom, (s * u - r * v) / denom
        return ((r + a - 1) * (a * a - b * b) + (s + b) * 2 * a * b) / (
            a * a + b * b
        ) ** 2

    change = (real_l(F(733119, 100000)) - real_l(F(733099, 100000))) / 2
    assert F(497, 10**15) < change < F(498, 10**15)
    return "3,499-state construction at shape 19, coefficient increase %.6g" % float(
        change
    )


if __name__ == "__main__":
    print(modulation())

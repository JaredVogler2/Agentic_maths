"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
from math import comb, factorial
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def appointments():
    """16B. Compare six fixed schedules at ratio 9, without claiming optimality."""
    # The appointments have gaps x,y rounded to three decimals for this check.
    # Exponential and Erlang-2 densities. Expand exp(-rate*t) in alternating
    # polynomial bounds on [0,1], integrate against the nonnegative idle kernels.
    laws = {
        "A": [(1, F(1), F(1))],
        "B": [(2, F(4), F(4, 5)), (2, F(2, 3), F(1, 5))],
        "C": [(2, F(2), F(1))],
    }

    def density(name, degree):
        ans = [F(0)] * (degree + 2)
        for shape, r, p in laws[name]:
            for j in range(degree + 1):
                ans[j + shape - 1] += p * r**shape * (-r) ** j / factorial(j)
        return ans

    def cost(order, x, y, degree):
        assert x + y < 1 and 100 * 4**22 < factorial(22)
        # Odd truncation 21 lies above zero, since exp(-4)>1/100.
        f = density(order[0], degree)
        g = density(order[1], degree)
        cdf = sum(a * x ** (j + 1) / (j + 1) for j, a in enumerate(f))

        def idle(h, z):
            return sum(a * z ** (j + 2) / ((j + 1) * (j + 2)) for j, a in enumerate(h))

        second = cdf * idle(g, y)
        # On 0 < v < y integrate f(x+v) * idle(g,y-v) with the beta identity.
        for i in range(len(f)):
            coeff = sum(f[j] * comb(j, i) * x ** (j - i) for j in range(i, len(f)))
            for j, a in enumerate(g):
                second += (
                    coeff
                    * a
                    * y ** (i + j + 3)
                    * F(factorial(i) * factorial(j), factorial(i + j + 3))
                )
        return 3 - 2 * x - y + 11 * idle(f, x) + 10 * second

    bounds = {}
    for perm, p, q in [
        ("ABC", 148, 390),
        ("ACB", 139, 586),
        ("BAC", 174, 352),
        ("BCA", 172, 526),
        ("CAB", 315, 419),
        ("CBA", 326, 397),
    ]:
        lo, hi = (cost(perm, F(p, 1000), F(q, 1000), d) for d in (21, 20))
        assert 0 <= hi - lo < F(1, 10**6)
        bounds[perm] = lo, hi
    assert bounds["CBA"][1] < min(x[0] for name, x in bounds.items() if name != "CBA")
    return (
        "among six rounded schedules at price ratio 9, CBA costs %.5f and CAB %.5f"
        % (float(bounds["CBA"][1]), float(bounds["CAB"][1]))
    )


if __name__ == "__main__":
    print(appointments())

"""All finite-threshold inequalities with rational enclosures. Independent of a queue solver."""

from fractions import Fraction as F
from math import factorial
from itertools import product


def exp_neg(t, degree):
    # Taylor's integral remainder has the sign of the next term at t>=0.
    assert t >= 0
    return sum((-t) ** j / factorial(j) for j in range(degree + 1))


def erlang_cdf(z, degree):
    return 1 - (1 + z) * exp_neg(z, degree)


def partial_moment(rate, x, degree):
    # Integral of the order-two Erlang cdf from zero to x.
    return x - 2 / rate + (x + 2 / rate) * exp_neg(rate * x, degree)


def bounds(n):
    assert n % 2 == 0
    # Verify strict endpoint comparisons and monotone density ratios.
    for d in [F(1)]:
        assert 1 - exp_neg(1 * d, n) > erlang_cdf(2 * d, n + 1) > 0
        assert F(4, 5) * erlang_cdf(4 * d, n) + F(1, 5) * erlang_cdf(
            F(2, 3) * d, n
        ) > erlang_cdf(2 * d, n + 1)
        # f_B/f_C has derivative of sign exp(10x/3) - 216.
        assert exp_neg(F(10, 3), n + 1) > F(1, 216)
        # f_B/f_C(0)>1, f_A/f_C decreases on (0,1].
    G = lambda x, i: 1 - 4 * exp_neg(x, i) + (3 + 2 * x) * exp_neg(2 * x, i + 1)
    # G uses lower then upper approximations depending on n.
    assert G(F(1), n) > F(1, 5)

    # P(B+C <= 1) using termwise integration of the product density on a simplex.
    def cdf_sum(r, s):
        # Combined Taylor polynomial of exp(-r*x-s*y), powers integrated against x*y.
        val = F(0)
        for k in range(n + 2):
            v = sum((i + 1) * (k - i + 1) * r**i * s ** (k - i) for i in range(k + 1))
            val += (-1) ** k * v / factorial(k + 4)
        return r**2 * s**2 * val

    BC = F(4, 5) * cdf_sum(F(4), F(2)) + F(1, 5) * cdf_sum(F(2, 3), F(2))
    assert BC > F(1, 5)
    d = F(23, 50)
    assert F(64, 5) * d * exp_neg(3 * d, n + 1) > 1
    diff = (
        d
        - 1
        + exp_neg(d, n + 1)
        - F(4, 5) * partial_moment(F(4), d, n)
        - F(1, 5) * partial_moment(F(2, 3), d, n)
    )
    assert diff > F(7, 100000)
    assert G(d, n) > F(1, 27)
    values = [G(F(1), n), BC, diff, G(d, n)]
    for small, big, s in [(10, 14, F(53, 200)), (14, 27, F(4, 25))]:
        # F_C(s) < 1/(1+big*exp(-d)) and G(s+d)-exp(-d)G(s)>1/small.
        assert erlang_cdf(2 * s, n + 1) < 1 / (1 + big * exp_neg(d, n))
        assert G(s, n + 1) > 0
        q3 = G(s + d, n) - exp_neg(d, n) * G(s, n + 1)
        assert q3 > F(1, small)
        values.append(q3)
    print(
        "degree",
        n,
        "lower bounds times 1e7 rounded down",
        *[v * 10**7 // 1 for v in values],
    )


def envelope():
    # Exact path identity with an arbitrary past and future maximum.
    # a may be negative when there is a wait.
    m = 0
    for a, b, x, y in product(range(-5, 9), range(-9, 8), range(10), range(10)):
        kernel = lambda u, v: max(0, min(a - u, b + v))
        assert kernel(x, y) == max(0, a - x - max(0, a - b - x - y))
        assert kernel(x + 1, y) <= kernel(x, y) <= kernel(x, y + 1)
        m += 1
    print("path identities and monotonicity", m)


if __name__ == "__main__":
    bounds(28)
    bounds(44)
    envelope()

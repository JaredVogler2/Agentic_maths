"""Exact verification for LISTS.md. No floating-point comparisons."""
from fractions import Fraction as F
from itertools import combinations
from math import isqrt, lcm
from pathlib import Path
import json

DATA = Path(__file__).resolve().parents[1] / "evidence"


def constant(knots):
    xs = [F(1, a) for a in knots]
    return 1 / (1 - xs[0]) + sum(4 / (x - y) for x, y in zip(xs, xs[1:])) + 1 / xs[-1]


def minimize(h):
    """DP over integer knots, with a rigorous upper bound on each next knot."""
    if h == 1:
        return F(4), (2,)
    # Conditional on penultimate a, 4ab/(b-a)+b = 5a+4a^2/(b-a)+(b-a)
    # is minimized at b=3a, with value 9a.
    trial = tuple(range(2, h + 1)) + (3 * h,)
    incumbent = constant(trial)
    prev = {}
    for k in range(1, h):
        # At b_k=a the remaining reciprocal gaps sum to 1/a. Cauchy bounds
        # the remaining cost by (2*(h-k)+1)^2*a from below.
        factor = (2 * (h-k) + 1)**2
        layer = {}
        for a in range(k + 1, int(incumbent / factor) + 1):
            if k == 1:
                subtotal, points = F(a, a-1), (a,)
            else:
                best = min(((v + F(4 * i * a, a-i), t + (a,))
                            for i, (v, t) in prev.items() if i < a), default=None)
                if best is None:
                    continue
                subtotal, points = best
            if subtotal + factor * a <= incumbent:
                layer[a] = subtotal, points
        prev = layer
    value, points = min((cost + 9 * a, xs + (3 * a,)) for a, (cost, xs) in prev.items())
    assert constant(points) == value
    return value, points


def exact_family(knots, gamma):
    """Prove equality at the first convenient common multiple and its doubles."""
    xs = [F(1, a) for a in knots]
    prices = [F(1)] + [(x+y)/2 for x, y in zip(xs, xs[1:])] + [F(0)]
    left = [1/(p-x) for p, x in zip(prices, xs)]
    right = [1/(x-p) for p, x in zip(prices[1:], xs)]
    widths = [a+b for a, b in zip(left, right)]
    assert sum(widths) == gamma
    e = lcm(*((w/b).denominator for w, b in zip(widths, knots)))
    for scale in (e, e * 2):
        masses = [w * scale for w in widths]
        assert all(x > 0 and (x / b).denominator == 1 for x, b in zip(masses, knots))
        cuts = []
        total = F(0)
        for a, m in zip(left, masses):
            cuts.append(total + a * scale)
            total += m
        assert total == scale * gamma
        # Explicit support-line equations. Do not use the partition DP here.
        lines = []
        for z in cuts:
            spent, intercept = z, F(0)
            for x, m in zip(xs, masses):
                used = min(m, spent)
                spent -= used
                intercept += x * (m - used)
            assert not spent
            lines.append((intercept, z))
        test = set(xs + prices)
        for (a, b), (c, d) in combinations(lines, 2):
            switch = (c-a)/(b-d)
            if 0 <= switch <= 1:
                test.add(switch)
        gaps = {}
        for eta in test:
            true = sum(min(eta, x) * m for m, x in zip(masses, xs))
            gaps[eta] = min(a + b * eta for a, b in lines) - true
        assert min(gaps.values()) >= 0 and max(gaps.values()) == scale
        assert all(gaps[eta] == scale for eta in prices)
        # No single line can serve two test prices at strictly smaller error.
        for i, j in combinations(range(len(prices)), 2):
            x = xs[i]
            assert prices[i] > x > prices[j]
            assert masses[i] >= scale/(prices[i]-x) + scale/(x-prices[j])
    return e


def leading_coefficient(terms=100_000):
    """Rigorous bounds after scaling square roots to integers."""
    unit = 10**15
    partial = sum(isqrt(unit**2 // (j * (j+1) * (2*j+1))) for j in range(1, terms+1))
    # Bound term j between 1/(sqrt(2)*(j+1)^1.5) and 1/(sqrt(2)*j^1.5).
    # Integral tests bound the remaining sum without a numerical quadrature.
    lower = partial + isqrt(2 * unit**2 // (terms+2))
    upper = partial + terms + isqrt(2 * unit**2 // terms) + 1
    divisor = 4 * unit**2
    lo = (3 * lower**2 * 10**7) // divisor
    hi = (3 * upper**2 * 10**7 + divisor - 1) // divisor
    assert 14842350 < lo < hi < 14842450
    return [lo, hi, 10**7]


def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    small = json.loads((DATA / "quotas.json").read_text())["menus"]
    rows = []
    for h in range(1, 17):
        gamma, knots = minimize(h)
        if h <= 3:
            # Direct enumeration, bounding the last integer only by the objective.
            assert min(constant(s) for s in combinations(range(2, int(gamma)+1), h)) == gamma
        scale = exact_family(knots, gamma)
        assert (scale * gamma).denominator == 1
        for total, loss in small["maximum_regret_by_total_and_h_omitting_zeros"].items():
            pure = F(loss[h-1]) if len(loss) >= h else F(0)
            assert abs(pure - int(total)/gamma) <= 1
        rows.append([h, str(gamma), list(knots), scale, int(scale * gamma)])
    return {"h_gamma_knots_regret_total": rows, "asymptotic_interval": leading_coefficient()}


if __name__ == "__main__":
    result = run()
    assert result == json.loads((DATA / "lists.json").read_text())
    print("PASS", len(result["h_gamma_knots_regret_total"]), "integer optimizations,",
          "matching lower examples and the asymptotic coefficient interval")

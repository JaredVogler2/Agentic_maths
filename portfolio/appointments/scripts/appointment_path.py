"""Reconstruct proposed knots. Acceptance uses appointment_path_check.py only."""

from functools import lru_cache
from fractions import Fraction as F
import json
from mpmath import mp
from appointment_quad import solution
from appointment_path_check import evaluate, parts, unit, check, orders, place, L, U

mp.dps = 52


def val(a):
    return mp.mpf(a.numerator) / a.denominator


spec = {i: [(val(w), k, val(r)) for w, k, r in m] for i, m in parts.items()}


def proposal(order, g):
    i, j = order[:2]
    _, x, y = solution(i, j, float(g))
    gamma = val(g)

    def tail(i, z):
        return sum(w * (1 + (k - 1) * r * z) * mp.exp(-r * z) for w, k, r in spec[i])

    def diff(x, y):
        tmp = 0
        for w, m, r in spec[i]:
            for p, k, t in spec[j]:
                # Integral via hypergeometric moments, not forward recursion.
                def moment(a):
                    return y ** (a + 1) * mp.hyp1f1(a + 1, a + 2, (r - t) * y) / (a + 1)

                rs = (1 + (m - 1) * r * (x + y)) * moment(k - 1) - (m - 1) * r * moment(
                    k
                )
                tmp += w * p * t**k * mp.exp(-r * (x + y)) * rs
        return (
            (1 - tail(i, x)) * (1 + (1 + gamma) * tail(j, y)) - 1,
            gamma - (1 + gamma) * (tail(j, y) + tmp),
        )

    a, b = mp.findroot(diff, (x, y), tol=mp.mpf("1e-42"))
    return [int(mp.nint(z * unit)) for z in (a, b)]


if __name__ == "__main__":
    data = {}

    @lru_cache(None)
    def cost(t, order):
        a = proposal(order, t)
        data.setdefault(str(t), {})[order] = a
        return evaluate(order, t, a)

    def strip(lo, hi, win, others):
        assert hi - lo > F(1, 10**9)
        mid = (lo + hi) / 2
        _, _, fixed, idle = cost(mid, win)
        if all(cost(z, s)[0] > (fixed + z * idle).hi for z in (lo, hi) for s in others):
            return [lo, hi]
        return strip(lo, mid, win, others)[:-1] + strip(mid, hi, win, others)

    cuts = [F(1, 20)]
    for hi, win in [(F(4), "CAB"), (F("4.1"), "CAB"), (F(9), "CBA")]:
        test = [k for k in orders if k != win and not (hi == F("4.1") and k == "CBA")]
        cuts.extend(strip(cuts[-1], hi, win, test)[1:])
        print("intervals through", hi, len(cuts) - 1, flush=True)
    data["grid"] = list(map(str, cuts))
    for s, t in [("CBA", "3.9"), ("CBA", "4"), ("CAB", "4.1"), ("CAB", "4.2")]:
        cost(F(t), s)
    for t in [L, U]:
        for s in ["CAB", "CBA"]:
            cost(t, s)
    useful = check(data)
    out = {"grid": data["grid"]}
    for z, s in sorted(useful):
        out.setdefault(z, {})[s] = data[z][s]
    place.write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")

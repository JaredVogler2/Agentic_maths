"""Exact rational verifier of all six optimal-cost curves. Standard library only."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from math import factorial, ceil, floor
import json
from pathlib import Path

orders = tuple("".join(p) for p in permutations("ABC"))
parts = {
    "A": [(F(1), 1, F(1))],
    "B": [(F(4, 5), 2, F(4)), (F(1, 5), 2, F(2, 3))],
    "C": [(F(1), 2, F(2))],
}
unit = 10**19
place = Path("evidence/appointment_path.json")
L = F("4.0083627640")
U = F("4.0083627642")


class Interval:
    def __init__(self, lower, upper=None):
        self.lo = F(lower)
        self.hi = self.lo if upper is None else F(upper)
        assert self.lo <= self.hi

    def __mul__(self, other):
        if not isinstance(other, Interval):
            a, b = self.lo * other, self.hi * other
            return Interval(min(a, b), max(a, b))
        vals = [x * y for x in (self.lo, self.hi) for y in (other.lo, other.hi)]
        return Interval(min(vals), max(vals))

    __rmul__ = __mul__

    def __add__(self, other):
        if isinstance(other, Interval):
            return Interval(self.lo + other.lo, self.hi + other.hi)
        return Interval(self.lo + other, self.hi + other)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __abs__(self):
        return max(abs(self.lo), abs(self.hi))

    def enclose(self):
        m = 10**36
        return Interval(F(floor(m * self.lo), m), F(ceil(m * self.hi), m))


@lru_cache(None)
def exp_neg(q):
    q = F(q)
    assert 0 <= q < 1000
    j = 0
    while q > 1:
        q /= 2
        j += 1
    t = F(1)
    a = t
    for n in range(1, 39):
        t *= -q / n
        a += t
    # Degree 38 upper, 39 lower by Taylor's theorem.
    v = Interval(a - t * q / 39, a).enclose()
    for _ in range(j):
        v = (v * v).enclose()
    return v


def elementary(person, x, loss):
    # Return tail or stop-loss transform of service.
    out = Interval(0)
    for w, m, r in parts[person]:
        a, b = (m / r, F(m - 1)) if loss else (1, (m - 1) * r)
        out += w * (a + b * x) * exp_neg(r * x)
    return out


def history(i, j, x, y, loss):
    # Integral over 0<=s<=y of f_j(s) times the selected function of i at x+y-s.
    total = Interval(0)
    for w, m, r in parts[i]:
        a, b = (m / r, F(m - 1)) if loss else (1, (m - 1) * r)
        for p, k, t in parts[j]:
            d = t - r
            A = exp_neg(r * (x + y))
            B = exp_neg(r * x + t * y)
            # Z_l=exp(-r*(x+y)) integral_0^y s^l exp(-d*s) ds
            if d == 0:
                Z = [A * (y ** (l + 1) / (l + 1)) for l in range(k + 1)]
            else:
                Z = [(A - B) * (1 / d)]
                for l in range(1, k + 1):
                    Z.append((l * Z[-1] - B * y**l) * (1 / d))
            total += (w * p * t**k / factorial(k - 1)) * (
                (a + b * (x + y)) * Z[k - 1] - b * Z[k]
            )
    return total


def evaluate(order, g, xy):
    a, c = xy
    assert type(a) == type(c) == int and a > 0 and c > 0 and g > 0
    x, y = F(a, unit), F(c, unit)
    i, j = order[:2]
    sx = elementary(i, x, False)
    sy = elementary(j, y, False)
    first = elementary(i, x, True)
    last = elementary(j, y, True) + sy * first + history(i, j, x, y, True)
    fixed = first + last
    idle = x + y - 2 + last
    # F is affine in g at fixed coordinates.
    cost = fixed + g * idle
    # Partial derivatives in the absolute appointments t_2=x, t_3=x+y.
    gx = (1 - sx) * (1 + (1 + g) * sy) - 1
    gy = g - (1 + g) * (sy + history(i, j, x, y, False))
    # An optimum has last appointment <= 2+3/g since F<=3.
    length = max(2 + 3 / g, x + y)
    low = cost.lo - length * (abs(gx) + abs(gy))
    assert cost.hi - low < F(1, 10**12)
    return low, cost.hi, fixed, idle


def check(data):
    used = set()

    @lru_cache(None)
    def v(g, order):
        used.add((str(g), order))
        return evaluate(order, g, data[str(g)][order])

    es = []
    for win, lo, hi, others in [
        ("CAB", F(1, 20), F(4), set(orders) - {"CAB"}),
        ("CAB", F(4), F("4.1"), set(orders) - {"CAB", "CBA"}),
        ("CBA", F("4.1"), F(9), set(orders) - {"CBA"}),
    ]:
        cuts = [F(z) for z in data["grid"] if lo <= F(z) <= hi]
        assert cuts == sorted(set(cuts)) and cuts[0] == lo and cuts[-1] == hi
        gaps = []
        for a, b in zip(cuts, cuts[1:]):
            _, _, fixed, idle = v((a + b) / 2, win)
            diff = min(
                v(z, j)[0] - (fixed + z * idle).hi for z in [a, b] for j in others
            )
            assert diff > 0, (win, a, b)
            gaps.append(diff)
        print(
            "cover",
            lo,
            hi,
            "intervals",
            len(gaps),
            "gap times 1e9 at least",
            floor(min(gaps) * 10**9),
        )
        es.extend(gaps)
    # Concavity of optimized cost bounds all slopes in [4,4.1].
    ub = 10 * (v(F(4), "CBA")[1] - v(F("3.9"), "CBA")[0])
    lb = 10 * (v(F("4.2"), "CAB")[0] - v(F("4.1"), "CAB")[1])
    assert ub < lb
    low = v(L, "CBA")[0] - v(L, "CAB")[1]
    high = v(U, "CBA")[1] - v(U, "CAB")[0]
    assert low > 0 > high
    print("difference slope at most", ceil((ub - lb) * 10**8), "times 1e-8")
    print(
        "scaled separation at endpoints",
        floor(low * 10**15),
        ceil(high * 10**15),
        "times 1e-15",
    )
    print("cost ratio crossover in", L, U)
    print("rational certificates", len(used), "subintervals", len(es))
    return used


if __name__ == "__main__":
    d = json.loads(place.read_text())
    used = check(d)
    assert used == {(z, s) for z in d if z != "grid" for s in d[z]}

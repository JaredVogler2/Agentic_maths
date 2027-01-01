"""Exact checks for MINIMAX.md. Python 3.10+, no external data."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json


class Aff:
    """An affine combination of nine formal symbols, including the constant."""
    labels = ("1", "x", "v", "z", "x1", "S1", "u1", "Sz1", "uz1")

    def __init__(self, vals):
        self.coeff = tuple(F(x) for x in vals)
        assert len(self.coeff) == len(self.labels)

    @classmethod
    def units(cls):
        return [cls(int(i == j) for j in range(len(cls.labels)))
                for i in range(len(cls.labels))]

    def __add__(self, other):
        if not isinstance(other, Aff):
            other = Aff((other,) + (0,) * (len(self.labels)-1))
        return Aff(a+b for a, b in zip(self.coeff, other.coeff, strict=True))

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-1)*other

    def __rsub__(self, other):
        return other + (-1)*self

    def __rmul__(self, a):
        return Aff(a*x for x in self.coeff)


FAIR = F(1, 2)
MARK = ("a", "b", "c")
CHILD = {"a": ("c", "b"), "b": ("a", "a"), "c": ("c", "a")}
INV = {"a": F(2, 5), "b": F(1, 5), "c": F(2, 5)}
PLANES = {"a": (-9, -195, -125, 135, 240),
          "b": (-42, -200, -60, 110, 310),
          "c": (-20, -200, -90, 140, 280)}
POS = {"a": (70, 0, 55, 210), "b": (F(135, 2), F(135, 2), 0, 120),
       "c": (70, F(75, 2), 30, 150)}


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def coefficients():
    """Verify (M3) and (M6) over a formal linear span, for all real arguments."""
    one, x, v, z, xm, sm, um, szm, uzm = Aff.units()
    s, u = x+v, xm+v
    now = (one, x, v, sm, xm)
    after = ((one, s, z, szm, sm), (one, u, z, uzm, um))
    # (1-S-z)^+, (q*-z)^+, (z-q*)^+, (u-1)^+
    terms = (1-s-z+szm, 1-u-z+uzm, uzm-um, um)
    g = FAIR*(x+xm+3*(1-x+xm))
    level = g-F(9, 10)
    phi = (0, -6, -3, 4, 8)
    lhs = 5*level+FAIR*sum(dot(phi, row) for row in after)-dot(phi, now)
    assert not any((lhs-dot((2, 1, 1, 5), terms)).coeff)
    w = {"a": 1-z+(1-s+sm), "b": 2*(z+sm), "c": 0}
    probs = defaultdict(F)
    for r in MARK:
        rhs = dot(POS[r], terms)
        lhs = 170*level-dot(PLANES[r], now)-5*w[r]
        for d, rr in enumerate(CHILD[r]):
            probs[rr] += FAIR*INV[r]
            lhs += FAIR*dot(PLANES[rr], after[d])
        assert not any((lhs-rhs).coeff)
        assert min(POS[r]) >= 0
    assert probs == INV
    assert F(5, 170)*INV["a"]*(1-FAIR) == F(1, 170)
    assert F(5, 170)*INV["a"]*(1-F(1, 4)) == F(3, 340)
    return {"formal_identities": 4, "formal_coefficients_per_identity": 9,
            "marker_distribution": [str(INV[r]) for r in MARK]}


def hinge(x):
    return max(x, 0)


def g(x, d):
    return hinge(x-d)+3*hinge(d-x)


def bias(x, v):
    return F(-6*x-3*v+4*hinge(x+v-1)+8*hinge(x-1), 5)


def psi(r, x, v):
    return dot(PLANES[r], (1, x, v, hinge(x+v-1), hinge(x-1)))


def direct():
    # Simulate physical residuals directly and test the marker as well.
    probes = [F(i, 3) for i in range(10)]
    states = chords = checks = 0
    for x, v in product(probes, repeat=2):
        states += 1
        q = min(hinge(1-v), hinge(2-x-v))
        assert q == hinge(1-v-hinge(x-1))
        def nxt(d):
            return v+hinge(x-d)
        def value(d):
            return g(x, d)+bias(nxt(d), q)
        for d in (F(i, 8) for i in range(9)):
            assert value(d) <= d*value(1)+(1-d)*value(0)
            if x+v <= 2 and v <= 1:
                assert 0 <= q <= 1 and nxt(d)+q <= 2
                assert FAIR*(value(1)+value(0)) == bias(x, v)+F(9, 10)
            chords += 1
        for z in probes:
            residual = FAIR*sum(g(x, d)+bias(nxt(d), z) for d in (0, 1))
            residual -= bias(x, v)+F(9, 10)
            rhs = (abs(z-q)+2*hinge(1-x-v-z))/5+hinge(v+hinge(x-1)-1)
            assert residual == rhs >= 0
            for r in MARK:
                cost = sum(170*g(x, d)+psi(rr, nxt(d), z)
                           for d, rr in enumerate(CHILD[r]))*FAIR
                w = {"a": 1-z+hinge(1-x-v), "b": 2*(z+hinge(x+v-1)), "c": 0}[r]
                u = v+hinge(x-1)
                actual = cost-153-psi(r, x, v)-5*w
                expected = dot(POS[r], (hinge(1-x-v-z), hinge(q-z), hinge(z-q), hinge(u-1)))
                assert actual == expected >= 0
                checks += 1
    return {"states": states, "chord_tests": chords, "marker_tests": checks}


def base_stock():
    stationary = [{(0, 0): F(1)},
                  {(0, 0): FAIR, (1, 0): F(1, 4), (0, 1): F(1, 4)},
                  {(0, 0): F(2, 7), (1, 0): F(2, 7), (0, 1): F(2, 7), (1, 1): F(1, 7)},
                  {s: F(1, 4) for s in product((0, 1), repeat=2)}]
    def sale(s, k, d):
        return min(k-sum(s), d)
    costs = []
    interpolations = 0
    for j, dist in enumerate(stationary):
        flow = defaultdict(F)
        total = F(0)
        for s, prob in dist.items():
            for d in (0, 1):
                flow[s[1], sale(s, j, d)] += prob*FAIR
                total += prob*FAIR*g(j-sum(s), d)
        assert flow == dist
        costs.append(total)
    assert costs == [F(3, 2), F(1), F(13, 14), F(3, 2)]
    # Close each joint graph of the two integer policies plus a real one.
    for j, fraction in product(range(3), (F(1, 4), F(1, 3), F(3, 5))):
        seen = [((0, 0), (0, 0), (0, 0))]
        for small, large, mid in seen:
            assert 0 <= sum(large)-sum(small) <= 1
            for d in (0, 1):
                s = sale(small, j, d)
                t = sale(large, j+1, d)
                u = sale(mid, j+fraction, d)
                assert s <= t and u == s+fraction*(t-s)
                y = ((small[1], s), (large[1], t), (mid[1], u))
                if y not in seen:
                    seen.append(y)
                interpolations += 1
    return {"position_costs": list(map(str, costs)), "paired_arcs": interpolations}


def simple_laws():
    # Empirical laws on {0,1/3,2/3,1}, each atom a multiple of 1/6.
    for i in range(7):
        for j in range(7-i):
            for k in range(7-i-j):
                weights = (i, j, k, 6-i-j-k)
                yield tuple((F(x, 3), F(w, 6)) for x, w in enumerate(weights) if w)


def mean(law):
    return sum(x*w for x, w in law)


def cdf(law, x):
    return sum(w for y, w in law if y <= x)


def distance(a, b):
    grid = sorted({x for x, _ in a+b})
    return sum((r-l)*abs(cdf(a, l)-cdf(b, l)) for l, r in zip(grid, grid[1:]))


def extremal(law, mu, radius):
    """Upper envelope in (M1), taking B=1. Build every affine crossing."""
    assert radius >= abs(mu-mean(law))
    down = (radius+mean(law)-mu)/2
    u = val = F(0)
    result = defaultdict(F)
    for x, w in law:
        lines = [(F(0), F(0)), (x, val-u*x-down), (F(1), mu-1)]
        cuts = {u, u+w}
        for m, z in lines:
            for a, b in lines:
                if m != a:
                    t = (b-z)/(m-a)
                    if u < t < u+w:
                        cuts.add(t)
        points = sorted(cuts)
        for left, right in zip(points, points[1:]):
            slope = max(lines, key=lambda line: line[0]*(left+right)/2+line[1])[0]
            result[slope] += right-left
        u += w
        val += w*x
    out = tuple(sorted(result.items()))
    assert sum(result.values()) == 1 and mean(out) == mu
    assert distance(law, out) <= radius
    return out


def ambiguity():
    laws = tuple(simple_laws())
    comparisons = cases = amplitude = 0
    def stop(law, z):
        return sum(q*hinge(z-x) for x, q in law)
    for q in laws:
        # Restricting to point masses or the same mean would miss the shift.
        contrast = sum(w*t*min(hinge(1-y), x) for x, w in q for y, t in q)
        assert contrast <= FAIR
        amplitude += 1
        for mu in (F(1, 3), FAIR, F(2, 3)):
            for eps in (abs(mu-mean(q)), abs(mu-mean(q))+F(2, 9), F(1)):
                r = extremal(q, mu, eps)
                cases += 1
                for p in laws:
                    if mean(p) != mu or distance(p, q) > eps:
                        continue
                    # Verify all hinges via direct expectation at all knots.
                    for z in {x for x, _ in p+r}:
                        assert stop(p, z) <= stop(r, z)
                    comparisons += 1
    q = ((FAIR, F(1)),)
    assert extremal(q, FAIR, F(1, 8)) == ((0, F(1, 8)), (FAIR, F(3, 4)), (1, F(1, 8)))
    assert extremal(q, FAIR, FAIR) == ((0, FAIR), (1, FAIR))
    return {"laws": len(laws), "extremal_constructions": cases,
            "feasible_comparisons": comparisons, "forecast_contrasts": amplitude}


def run():
    return {"formal": coefficients(), "direct": direct(),
            "base_stock": base_stock(), "ambiguity": ambiguity()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print(json.dumps(run(), indent=2, sort_keys=True))


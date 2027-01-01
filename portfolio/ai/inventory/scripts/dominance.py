"""Rational checks of lead-one binary service, independent of the proof formulas.

Conditional expectations are piecewise affine in starting clipped stock.
Propagate their knots through both possible demands. The extrema over the
starting interval enclose the stationary expectation without sampling or a
burn-in approximation. Run with Python 3.10+ and assertions enabled.
"""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import json


def service_above(U, s, benchmark, limit=90):
    """Certify M(U) > benchmark using finite-horizon expectations on [0,H]."""
    t = 1-s
    H = min(F(1), U/t)
    z = [F(0), H]
    f = z.copy()
    for step in range(1, limit+1):
        # Conditional clipped next stock is min(1, U + slope * y).
        # Every old interior kink and either clipping threshold must be
        # considered. H<1 implies that neither branch can exceed H.
        cuts = {F(0), H}
        for y in z:
            for a in (s, -t):
                x = (y-U)/a
                if 0 < x < H:
                    cuts.add(x)
        vertices = sorted(cuts)
        def query(x):
            x = min(F(1), x)
            assert 0 <= x <= H
            i = bisect_right(z, x)-1
            if z[i] == x:
                return f[i]
            return f[i]+(f[i+1]-f[i])*(x-z[i])/(z[i+1]-z[i])
        nxt = [t*query(U+s*y)+s*query(U-t*y) for y in vertices]
        assert min(nxt) >= min(f) and max(nxt) <= max(f)
        assert len(vertices) <= len(z)+1
        z, f = vertices, nxt
        if min(f) > benchmark:
            return step, len(z), min(f)-benchmark
        if max(f) <= benchmark:
            return None
    return None


def region(U, s):
    t = 1-s
    if U <= t:
        return "zero_overflow"
    if U >= 1+t:
        return "no_shortages"
    if U >= 1:
        return "above_unit"
    if s <= F(1, 2):
        return "low_probability"
    c = ((1+s)*U-1)/(s*t)
    if c < 0:
        return "multiple_steps"
    if c >= 1:
        return "single_no_correction"
    if c <= U:
        return "single_shortfall"
    return "single_affine" if s <= F(2, 3) else "single_geometric"


def geometric():
    """Rate 1/d. Carry in units of 1/d rises by 1 or falls by d-1.
    Choose rational geometric ratios x, hence exact rational matched targets.
    """
    counts = Counter()
    max_steps = max_vertices = 0
    hardest = None
    for d in list(range(2, 15))+[20, 32]:
        for x in [F(i, 64) for i in range(1, 64)]+[F(1, 1000), F(999, 1000)]:
            r = F(1, d)
            s = (1-x)/(1-x**d)
            t = 1-s
            # Check stationary balance at the origin and every positive
            # site (after canceling the common geometric power).
            assert 0 < r < s < 1
            assert s*(1-x**d) == 1-x
            assert x == t + s*x**d
            U = r/(1-x)
            benchmark = r/s
            assert U-benchmark == U*x**d
            check = service_above(U, s, benchmark)
            assert check is not None, (d, x, U, s)
            steps, knots, gap = check
            counts[region(U, s)] += 1
            max_steps = max(steps, max_steps)
            max_vertices = max(knots, max_vertices)
            if hardest is None or U*x**d < hardest[0]:
                hardest = U*x**d, d, x, steps, gap
    assert len(counts) == 9
    return dict(cases=sum(counts.values()), regions=dict(counts),
                maximum_steps=max_steps, maximum_knots=max_vertices,
                smallest_constant_overflow_example=dict(rate="1/"+str(hardest[1]),
                    ratio=str(hardest[2]), steps=hardest[3], overflow=str(hardest[0])))


def walk_floor(a, d, s, length):
    """Finite reflected walk started empty, evaluated with integer masses."""
    num, den = s.numerator, s.denominator
    v = [1]
    for _ in range(length):
        p = [0]*(len(v)+a)
        for i, n in enumerate(v):
            p[i+a] += (den-num)*n
            p[max(0, i+a-d)] += num*n
        v = p
    assert sum(v) == den**length
    return F(a, d)+F(sum(i*n for i, n in enumerate(v)), d*den**length)


def general():
    """Other rational rates. At a lower bound on the constant's mean stock
    a projection already sells more, so it beats that rate for every p>0.
    """
    counts = Counter()
    cases = 0
    max_steps = 0
    for d in range(3, 11):
        for a in range(2, d):
            if gcd(a, d) != 1:
                continue
            r = F(a, d)
            for s in [F(i, 12) for i in range(1, 12)]+[F(99, 100)]:
                if r >= s:
                    continue
                for length in (16, 64, 256):
                    U = walk_floor(a, d, s, length)
                    if U <= r/s:
                        continue
                    check = service_above(U, s, r/s, 25)
                    if check is not None:
                        break
                else:
                    raise AssertionError((r, s, U))
                counts[str(length)] += 1
                cases += 1
                max_steps = max(max_steps, check[0])
    return dict(cases=cases, finite_walk_lengths=dict(counts), maximum_steps=max_steps)


def run():
    return dict(exact_matched=geometric(), finite_walk=general())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base = Path(__file__).resolve().parents[1] / "evidence"
    assert run() == json.loads((base/"dominance.json").read_text())
    print("PASS matched binary dominance via geometric balance and backward iteration")

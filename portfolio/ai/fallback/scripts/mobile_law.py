"""Enumerate common three-seed laws with uniform product pair margins."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import gcd

SEEDS3 = list(product(range(3), repeat=3))


def dot(left, right):
    return sum(x*y for x, y in zip(left, right, strict=True))


def cell_rows():
    """Write the 27 line-sum-one array entries in eight free coordinates.

    For a cell with one index equal to 2, subtract two free cells from
    one. Repeating for cells with two and three such indices gives
    constants -1 and 3. Homogeneous coordinates keep all cuts integral.
    """
    cube = list(product((0, 1), repeat=3))
    for xyz in SEEDS3:
        count = xyz.count(2)
        weights = [(-1)**count*int(all(x == 2 or x == b for x, b in zip(xyz, item)))
                   for item in cube]
        yield ((0, 1, -1, 3)[count], *weights)


def clipped(points, row, bit):
    """Intersect a full-dimensional eight-polytope with one closed half-space."""
    positive, negative = [], []
    kept = {}
    # For each previous constraint, mark all the vertices where it is tight.
    members = [0]*bit
    for j, (v, mask) in enumerate(points.items()):
        value = dot(row, v)
        if value >= 0:
            kept[v] = mask if value else mask | (1 << bit)
        if value:
            (positive if value > 0 else negative).append((v, mask, value))
        active = mask
        while active:
            key = active & -active
            members[key.bit_length()-1] |= 1 << j
            active -= key
    for a, first, p in positive:
        for b, second, q in negative:
            common = first & second
            # Every intermediate polytope has the strictly interior product point.
            # An edge needs at least seven tight constraints in common.
            if common.bit_count() < 7:
                continue
            # Exact edge criterion. The minimal face has only these two vertices.
            face = (1 << len(points))-1
            active = common
            while active and face.bit_count() > 2:
                key = active & -active
                face &= members[key.bit_length()-1]
                active -= key
            if face.bit_count() > 2:
                continue
            raw = tuple(p*y-q*x for x, y in zip(a, b))
            scale = gcd(*raw)
            hit = tuple(z//scale for z in raw)
            assert dot(hit, row) == 0 and hit[0] > 0 and hit not in kept
            kept[hit] = common | (1 << bit)
    return kept


@lru_cache(None)
def vertices():
    """Return probability weights multiplied by 18, ordered lexicographically."""
    cuts = list(cell_rows())
    points = {(1,)+v: sum(1 << (2*i+x) for i, x in enumerate(v))
              for v in product((0, 1), repeat=8)}
    for bit, row in enumerate((r for c, r in zip(SEEDS3, cuts) if 2 in c), 16):
        points = clipped(points, row, bit)
    arrays = []
    for p in points:
        assert p[0] in (1, 2)
        x = tuple(2*dot(row, p)//p[0] for row in cuts)
        assert min(x) >= 0 and sum(x) == 18
        for i, j in combinations(range(3), 2):
            for a, b in product(range(3), repeat=2):
                assert sum(v for k, v in zip(SEEDS3, x) if (k[i], k[j]) == (a, b)) == 2
        arrays.append(x)
    assert len(set(arrays)) == len(arrays) == 66
    assert sum(1 not in p for p in arrays) == 12
    return tuple(sorted(arrays))


@lru_cache(None)
def extremes(values):
    candidates = [(F(dot(a, values), 18), a) for a in vertices()]
    return min(candidates), max(candidates)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print("PASS", len(vertices()), "vertices of the three-seed matching polytope")

"""Independent finite-window calculation in the initial-state / target plane.

Uses no marker, stationary law, dual potential, or knowledge of a minimizing
target. Splits convex polygons wherever any live scenario crosses a kink.
The resulting terminal cost is affine throughout each surviving polygon.
"""
from fractions import Fraction as F

# A vertex stores the original shifted stock and target, then one current
# shifted stock for every demand history at this depth.
ATOMS = (0, 1, 5)
WEIGHTS = (1, 3, 2)


def clip(poly, k, x):
    """Intersect a polygon with both half-planes about coordinate k = x."""
    lo = []
    hi = []
    prev = poly[-1]
    for point in poly:
        if (point[k] - x)*(prev[k] - x) < 0:
            ratio = (x - prev[k])/(point[k]-prev[k])
            new = tuple(p+ratio*(s-p) for p,s in zip(prev,point))
            assert new[k] == x
            lo.append(new)
            hi.append(new)
        if point[k] <= x:
            lo.append(point)
        if point[k] >= x:
            hi.append(point)
        prev = point
    return tuple(lo), tuple(hi)


def partition(polys):
    for k in range(2, len(polys[0][0])):
        for x in ATOMS:
            out = []
            for poly in polys:
                values = [z[k] for z in poly]
                if min(values) < x < max(values):
                    out.extend(clip(poly,k,x))
                else:
                    out.append(poly)
            polys = out
    return polys


def twice_area(poly):
    return sum(z[0]*w[1]-w[0]*z[1] for z,w in zip(poly, poly[1:]+poly[:1]))


def advance(z):
    nxt = list(z[:2])
    for v in z[2:]:
        hold = [max(F(0), v-x) for x in ATOMS]
        mean = (hold[0]+3*hold[1]+2*hold[2])/6
        nxt.extend(z[1]+y-mean for y in hold)
    return tuple(nxt)


def piece_cost(v):
    return sum(n*(31*max(0,v-x)+61*max(0,x-v)) for n,x in zip(WEIGHTS,ATOMS))/F(6)


def direct_value(v, u, depth):
    """Alternate recursion with explicit order, demand and stock, before shifting."""
    if depth == 0:
        return piece_cost(v)
    available = v+1
    h = [max(available-demand, F(0)) for demand in (1,2,6)]
    order = u+1 - (h[0]+3*h[1]+2*h[2])/6
    # An arbitrary initial pair may not be feasible for the actual policy.
    # Extending the affine recursion to all such pairs makes the bound weaker.
    return sum(n*direct_value(z+order-1,u,depth-1) for n,z in zip(WEIGHTS,h))/6


def audit():
    box = [tuple(map(F, (v,u,v))) for v,u in ((0,-1),(5,-1),(5,6),(0,6))]
    polygons = [tuple(box)]
    weights = [F(1)]
    result = []
    for depth in range(4):
        polygons = partition(polygons)
        areas = [twice_area(poly) for poly in polygons]
        assert min(areas) > 0 and sum(areas) == 70
        if depth >= 2:
            vertices = {z for poly in polygons for z in poly}
            table = {}
            for z in vertices:
                cost = sum(p*piece_cost(v) for p,v in zip(weights, z[2:]))
                assert cost == direct_value(z[0], z[1], depth)
                table[z] = cost
            # Check at the arithmetic centroid as well as all vertices.
            for poly in polygons:
                v, u = (sum(z[k] for z in poly)/len(poly) for k in (0,1))
                assert direct_value(v,u,depth) == sum(table[z] for z in poly)/len(poly)
            val, v, u = min((cost,z[0],z[1]) for z,cost in table.items())
            result.append({"horizon": depth, "polygons": len(polygons),
                           "vertices": len(vertices), "minimum": str(val),
                           "argmin_shifted": [str(v), str(u)]})
            if depth == 2:
                assert val < F(13031,150)
            else:
                assert F(13031,150) < val <= F(266,3)
        if depth < 3:
            polygons = [tuple(advance(z) for z in poly) for poly in polygons]
            weights = [p*n/6 for p in weights for n in WEIGHTS]
    return result

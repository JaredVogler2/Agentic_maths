"""PG(2,q) for prime q: points, lines, incidence; exact (n,r)-arc checker (checker 1).

Points and lines are normalised homogeneous triples over GF(q) (first nonzero coordinate = 1).
Point P = (x,y,z) lies on line L = [a,b,c] iff a*x + b*y + c*z == 0 (mod q).
Only prime q is supported (arithmetic mod q); this is asserted.
"""
import itertools


def is_prime(q):
    return q >= 2 and all(q % d for d in range(2, int(q ** 0.5) + 1))


def normalise(v, q):
    for t in v:
        if t % q:
            inv = pow(t, q - 2, q)
            return tuple((u * inv) % q for u in v)
    raise ValueError("zero vector")


def pg2(q):
    """Return (points, lines, pts_on_line, lines_through_pt, pindex).

    points: list of normalised triples, lines: list of normalised triples,
    pts_on_line[L] = sorted list of point indices on line L,
    lines_through_pt[P] = sorted list of line indices through P."""
    assert is_prime(q), "only prime q supported"
    pts = sorted({normalise(v, q) for v in itertools.product(range(q), repeat=3) if any(v)})
    assert len(pts) == q * q + q + 1
    lines = list(pts)  # same normalised triples, used as line coordinates
    pindex = {p: i for i, p in enumerate(pts)}
    pol = [[] for _ in lines]
    ltp = [[] for _ in pts]
    for j, (a, b, c) in enumerate(lines):
        for i, (x, y, z) in enumerate(pts):
            if (a * x + b * y + c * z) % q == 0:
                pol[j].append(i)
                ltp[i].append(j)
    assert all(len(s) == q + 1 for s in pol) and all(len(s) == q + 1 for s in ltp)
    return pts, lines, pol, ltp, pindex


def line_through(i, j, pts, q, pindex_lines):
    """Index of the line through distinct points i, j (cross product)."""
    (x1, y1, z1), (x2, y2, z2) = pts[i], pts[j]
    v = (y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2)
    return pindex_lines[normalise(v, q)]


def check_arc(point_triples, q):
    """Checker 1: return (n, max_line_intersection, spectrum dict {i: t_i}).

    point_triples: iterable of homogeneous triples (not necessarily normalised)."""
    pts, lines, pol, ltp, pindex = pg2(q)
    S = {pindex[normalise(tuple(int(u) % q for u in p), q)] for p in point_triples}
    counts = [sum(1 for i in pol[j] if i in S) for j in range(len(lines))]
    spec = {}
    for c in counts:
        spec[c] = spec.get(c, 0) + 1
    return len(S), max(counts), dict(sorted(spec.items()))


if __name__ == "__main__":
    import sys
    q = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    pts, lines, pol, ltp, pindex = pg2(q)
    print(f"PG(2,{q}): {len(pts)} points, {len(lines)} lines, {q+1} points per line")

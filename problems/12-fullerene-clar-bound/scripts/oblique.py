"""Finite templates for OBLIQUE.md, using integer lattice coordinates."""
from math import gcd

if not __debug__:
    raise RuntimeError("Enable assertions")


def norm(a, b):
    return a*a + a*b + b*b


def diff(p, q):
    return p[0]-q[0], p[1]-q[1]


def det(p, q):
    return p[0]*q[1]-p[1]*q[0]


def interior(a, b):
    B, C = (a, b), (-b, a+b)
    return [(i, j) for i in range(-b, a+1) for j in range(1, a+b)
            if (s := det(B, (i, j))) > 0 and (t := det((i, j), C)) > 0
            and s+t < norm(a, b)]


def triangles(sites):
    """Return all elementary triangles in the indicated point set."""
    out = set()
    for x, y in sites:
        for d in (-1, 1):
            if (x+d, y) in sites and (x, y+d) in sites:
                out.add(tuple(sorted(((x, y), (x+d, y), (x, y+d)))))
    return out


def rows(a, b):
    """Return local constraints with the two global colors coded as 0,1."""
    assert a > b > 0 and (a-b) % 3 and gcd(a, b) == 1
    v = [(0, 0), (a, b), (-b, a+b)]
    pts = interior(a, b)
    assert 2*len(pts) == norm(a, b)-1
    # Each interior key is reused in every triangle with these local labels.
    # Old sites have key None, so they can never be erased.
    base = {p: (p, int((p[0]-p[1]+a-b) % 3 == 0)) for p in pts}
    base.update({p: (None, int(i == 2)) for i, p in enumerate(v)})
    local = triangles(base)
    req = [tuple(base[x] for x in t) for t in sorted(local)]
    across = set()
    # Side i is directed from corner i to i+1. Side j runs the other way.
    for i, j in [(0, 0), (1, 2), (2, 1), (1, 1), (2, 2)]:
        h = dict(base)
        flip = int(i == j != 0)
        assert base[v[i]][1] == base[v[(j+1) % 3]][1] ^ flip
        assert base[v[(i+1) % 3]][1] == base[v[j]][1] ^ flip
        for p in pts:
            # Rotate through 120(i-j) degrees and then half-turn.
            x, y = diff(p, v[j])
            for _ in range((i-j) % 3):
                x, y = -x-y, x
            q = diff(v[(i+1) % 3], (x, y))
            assert q not in h
            h[q] = p, base[p][1] ^ flip
        crossing = {f for f in triangles(h)-local
                    if any(p in base and p not in v for p in f)}
        req.extend(tuple(h[p] for p in t) for t in sorted(crossing))
        across |= crossing
    assert 2*len(local)+len(across) == 2*norm(a, b)
    return pts, req


def template(a, b):
    pts, req = rows(a, b)
    avail = set(pts)
    conflict = {p: set() for p in pts}
    for row in req:
        assert {c for p, c in row} == {0, 1}
        for color in (0, 1):
            keys = {p for p, c in row if c == color}
            if None in keys:
                continue
            if len(keys) == 1:
                avail.discard(next(iter(keys)))
            else:
                p, q = keys
                conflict[p].add(q)
                conflict[q].add(p)
    chosen = set()
    while avail:
        p = min(avail, key=lambda x: (len(conflict[x] & avail), x))
        chosen.add(p)
        avail -= conflict[p] | {p}
    for row in req:
        assert {c for p, c in row if p not in chosen} == {0, 1}
    return chosen, len(req)


def small_pairs():
    for a in range(2, 15):
        for b in range(1, a):
            if gcd(a, b) == 1 and (a-b) % 3 and 2*norm(a, b) < 30*(a+b)-25:
                yield a, b


def deep(a, b):
    """Class A sites whose entire unit star lies in the closed old triangle."""
    B, C = (a, b), (-b, a+b)
    return {p for p in interior(a, b) if (p[0]-p[1]) % 3 == 0
            and min(det(B, p), det(p, C), norm(a, b)-det(B, p)-det(p, C)) >= a+b}


if __name__ == "__main__":
    print("a b order_factor constraints dots required")
    pairs = list(small_pairs())
    assert len(pairs) == 34
    for a, b in pairs:
        chosen, count = template(a, b)
        factor = norm(a, b)
        assert (10*len(chosen) < factor) == ((a, b) in [(2, 1), (3, 1)])
        print(a, b, factor, count, len(chosen), (factor+9)//10)
    passed = 0
    for a in range(2, 40):
        for b in range(1, a):
            if gcd(a, b) == 1 and (a-b) % 3 and (a, b) not in pairs:
                got = len(deep(a, b))
                assert 6*got >= norm(a, b)+5-6*(a+b)
                assert 10*got >= norm(a, b)
                passed += 1
    print("deep-site checks through a=39", passed)

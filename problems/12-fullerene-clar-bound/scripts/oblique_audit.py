"""Independent unit-star checks for OBLIQUE.md. Requires Python 3.10+.

Use the candidate erasures from oblique.py. Build each adjacent chart
from its corners, including all four assignments to the undetermined
colors. Check incident triangles at every interior point, all opposite
directions and the effect of changing spokes. This finite audit leaves
the arbitrary-length proof to OBLIQUE.md.
"""
from itertools import product
from math import gcd

from oblique import deep, template

if not __debug__:
    raise RuntimeError("Enable assertions")

STEPS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def diff(p, q):
    return p[0]-q[0], p[1]-q[1]


def add(p, q):
    return p[0]+q[0], p[1]+q[1]


def norm(p):
    x, y = p
    return x*x+x*y+y*y


def points(corners):
    # Enumerate the strict interior of any positively oriented chart.
    xs, ys = zip(*corners)
    sides = list(zip(corners, corners[1:]+corners[:1]))
    for x, y in product(range(min(xs)+1, max(xs)), range(min(ys)+1, max(ys))):
        if all((p[0]-x)*(q[1]-y) > (p[1]-y)*(q[0]-x) for p, q in sides):
            yield x, y


def chart(ab, corners, colors, erase):
    # Find the lattice rotation sending the basic AB vector to the
    # chart's majority edge. Invert it to recover an erasure key.
    edge = diff(corners[1], corners[0])
    x, y = ab
    for power in range(6):
        if (x, y) == edge:
            break
        x, y = -y, x+y
    else:
        raise AssertionError("invalid chart")
    for p in points(corners):
        value, = [c for v, c in zip(corners, colors)
                  if (v[0]-v[1]-p[0]+p[1]) % 3 == 0]
        x, y = diff(p, corners[0])
        for _ in range(power):
            x, y = x+y, -x
        touching = [c for v, c in zip(corners, colors) if norm(diff(p, v)) == 1]
        assert len(touching) <= 1
        # Full coloring, partial coloring and coloring after spoke changes.
        yield p, (value, None if (x, y) in erase else value,
                  1-touching[0] if touching else value)


def audit(a, b, finite):
    A, B, C = (0, 0), (a, b), (-b, a+b)
    q = norm(B)
    erase = template(a, b)[0] if finite else deep(a, b)
    base = dict(chart(B, [A, B, C], [0, 0, 1], erase))
    assert 2*len(base) == q-1 and erase <= base.keys()
    assert (10*len(erase) >= q) == (q > 13)
    if not finite:
        closed = set(base) | {A, B, C}
        assert erase == {p for p in base if (p[0]-p[1]) % 3 == 0
                         and all(add(p, u) in closed for u in STEPS)}

    for s, t in product(range(2), repeat=2):
        state = {A: (0, 0, 0), B: (0, 0, 0), C: (1, 1, 1), **base}
        # Third vertices by parallelogram completion across AB, BC, CA.
        for vertices, colors in [([B, A, diff(B, C)], [0, 0, 1]),
                                 ([C, B, add(B, C)], [1, 0, s]),
                                 ([A, C, diff(C, B)], [0, 1, t])]:
            while colors[0] != colors[1]:
                vertices = vertices[1:]+vertices[:1]
                colors = colors[1:]+colors[:1]
            extra = dict(chart(B, vertices, colors, erase))
            assert len(extra) == len(base) and not (state.keys() & extra.keys())
            state.update(extra)
        for p, center in base.items():
            ring = [state[add(p, u)] for u in STEPS]
            for i in range(3 if q >= 13 else 2):
                for u, v in zip(ring, ring[1:]+ring[:1]):
                    assert {0, 1} <= {center[i], u[i], v[i]}, (a, b, p, i)
                if i != 1:
                    for u, v in zip(ring[:3], ring[3:]):
                        assert {0, 1} <= {center[i], u[i], v[i]}, (a, b, p, i)
    return 4*len(base)


if __name__ == "__main__":
    finite = [(a, b) for a in range(2, 15) for b in range(1, a)
              if gcd(a, b) == 1 and (a-b) % 3 and 2*norm((a, b))+25 < 30*(a+b)]
    assert len(finite) == 34
    larger = [(15, 2), (16, 15), (35, 1), (39, 20)]
    for label, cases in [("finite", finite), ("sample", larger)]:
        total = sum(audit(a, b, label == "finite") for a, b in cases)
        print(label, "parameters", len(cases), "interior stars across four settings", total)
    print("PASS all incident triangle colors and all interior opposite-pair tests")

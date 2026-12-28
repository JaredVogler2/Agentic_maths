"""Five-plane certificate. See SLABS.md. Run with assertions and python-flint."""
import json
import sys
from itertools import combinations_with_replacement
from flint import arb
import verify_planes as vp
import verify_tubes as vt


def weights(path):
    with open(path) as file:
        data = json.load(file, parse_float=arb)
    V = [[arb(v) for v in row] for row in data["weights"]]
    pivots = data["pivots"]
    assert len(V) == len(vt.classes) and len(pivots) == 33
    assert len({tuple(p) for p in pivots}) == 33
    assert all(0 <= i < len(V) and 0 <= j < 6 for i, j in pivots)
    A, rhs = vt.equations(V, pivots)
    delta = A.solve(rhs)
    for k, (i, j) in enumerate(pivots):
        assert abs(delta[k, 0]) < arb("1e-8")
        V[i][j] += delta[k, 0]
    print("33 primitive corrections < 1e-8")
    # Only the real-space sign test uses the two packing inequalities.
    # The Fourier residual uses V without those adjustments.
    lam = data["corner"]
    assert lam >= 0
    W = [row[:] for row in V]
    for d, col, weight in [((0, 0, 2), 2, 3), ((2, 2, 2), 2, arb(1)/2),
                           ((0, 0, 4), 5, -3), ((0, 2, 2), 5, -15),
                           ((2, 2, 4), 5, -3)]:
        W[vt.classes.index(d)][col] += weight*lam
    vt.check_weights(W, data["packing"], "0.00368", "0.08", paired=True)
    return dict(zip(vt.classes, V, strict=True))


if __name__ == "__main__":
    V = weights(sys.argv[1])
    vp.bounds()
    vp.B, *vp.split = vp.transforms()
    total = 0
    print("fixed index in units pi/4, x tile, y tile, subtiles for each minor")
    for i in range(5):
        W = vp.direct(i, V)
        count = 0
        for a, b in combinations_with_replacement(range(6), 2):
            rows = vp.check(i/2, a, b, W)
            count += sum(rows)
            print(i, a, b, *rows, flush=True)
        print("plane", i, count)
        total += count
    print("PASS", total, "Bernstein subtiles")

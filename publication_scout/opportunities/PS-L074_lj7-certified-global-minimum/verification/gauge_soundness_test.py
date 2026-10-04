#!/usr/bin/env python3
"""Soundness test of the gauge argument (SPEC.md §2) against a committed-format certificate (independent of ljbb.c).

For many sampled configurations x of N = 5 points (perturbed putative minima, local minima from random starts,
random clouds), apply the gauge map of SPEC.md §2 in float64, locate the leaf of the certificate tree that contains
the gauge-fixed point, and assert:
  (i)  the point lies in the root box whenever diam(x) < D (otherwise skipped: the diameter lemma only covers minimisers),
  (ii) the leaf is NOT a gauge-infeasible leaf (254) - every gauge-fixed point satisfies F1-F4,
  (iii) if the leaf is a bound leaf (255), E(x) >= T - 1e-9 (float tolerance; E is evaluated at the point itself).
A failure of (ii) or (iii) would mean the certificate logic or the gauge argument is unsound.
usage: gauge_soundness_test.py certfile T [samples]
"""
import sys
import numpy as np

N, D = 5, 3.0


def E(x):
    e = 0.0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            s = ((x[i] - x[j]) ** 2).sum()
            e += s ** -6 - 2 * s ** -3
    return e


def gauge(x):
    n = len(x)
    d = lambda i, j: np.linalg.norm(x[i] - x[j])
    _, i1, i2 = min((d(i, j), i, j) for i in range(n) for j in range(n) if i != j)
    rest = [k for k in range(n) if k not in (i1, i2)]
    i3 = min(rest, key=lambda k: d(i1, k))
    y = x - x[i1]
    e1 = y[i2] / np.linalg.norm(y[i2])
    v = y[i3] - np.dot(y[i3], e1) * e1
    if np.linalg.norm(v) < 1e-12:
        return None
    e2 = v / np.linalg.norm(v)
    e3 = np.cross(e1, e2)
    z = y @ np.array([e1, e2, e3]).T
    others = sorted([k for k in rest if k != i3], key=lambda k: z[k][0])
    z = z[[i1, i2, i3] + others]
    if z[3][2] < 0:
        z[:, 2] *= -1
    return np.array([z[1][0], z[2][0], z[2][1]] + [c for a in range(3, n) for c in z[a]])


def parse_tree(data, nd):
    """Return arrays kind[node], dim[node], lo_child, hi_child for the preorder stream."""
    kind = np.empty(len(data), dtype=np.int16)
    lo_c = np.full(len(data), -1, dtype=np.int64)
    hi_c = np.full(len(data), -1, dtype=np.int64)
    stack = []  # (node, state) ; state 0 = awaiting lower child, 1 = awaiting upper child
    for p, c in enumerate(data):
        kind[p] = c
        if stack:
            par, st = stack[-1]
            if st == 0:
                lo_c[par] = p
                stack[-1] = (par, 1)
            else:
                hi_c[par] = p
                stack.pop()
        if c < nd:
            stack.append((p, 0))
    return kind, lo_c, hi_c


def main():
    cert, T = sys.argv[1], float(sys.argv[2])
    S = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    data = open(cert, "rb").read()
    nd = 3 * N - 6
    kind, lo_c, hi_c = parse_tree(data, nd)
    rng = np.random.default_rng(7)
    base = np.array([[0, 0, 0], [0.997907, 0, 0], [0.495401, 0.866254, 0], [0.495401, 0.287377, 0.817197],
                     [1.325805, 0.769088, 0.544798]])
    tested = in_bound = in_inf = skipped = bad = 0
    for t in range(S):
        r = t % 3
        if r == 0:
            x = base + rng.normal(0, 0.05, base.shape)
        elif r == 1:
            x = base + rng.normal(0, 0.25, base.shape)
        else:
            x = rng.uniform(0, 1.8, (N, 3))
        x = x[rng.permutation(N)]
        diam = max(np.linalg.norm(x[i] - x[j]) for i in range(N) for j in range(N))
        g = gauge(x)
        if g is None or diam >= D:
            skipped += 1
            continue
        lo = np.full(nd, -D); hi = np.full(nd, D); lo[0] = 0; lo[2] = 0; lo[5] = 0
        if np.any(g < lo) or np.any(g > hi):
            print("FAIL root box", g); bad += 1; continue
        node = 0
        while kind[node] < nd:
            k = kind[node]
            mid = 0.5 * (lo[k] + hi[k])
            if g[k] <= mid:
                hi[k] = mid; node = lo_c[node]
            else:
                lo[k] = mid; node = hi_c[node]
        tested += 1
        if kind[node] == 254:
            in_inf += 1
            print("FAIL: gauge-fixed point in an infeasible leaf", g); bad += 1
        elif kind[node] == 255:
            in_bound += 1
            if E(x) < T - 1e-9:
                print("FAIL: point with E < T inside a bound leaf", E(x)); bad += 1
        else:
            print("FAIL: unexpected leaf kind", kind[node]); bad += 1
    print(f"samples={S} tested={tested} in_bound_leaves={in_bound} in_infeasible_leaves={in_inf} skipped(diam>=D or degenerate)={skipped} failures={bad}")
    assert tested > 0
    print("PASS" if bad == 0 else "FAIL")
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()

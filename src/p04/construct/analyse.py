#!/usr/bin/env python3
"""Structure report for a cover certificate {"n":..,"classes":[[a,m],..]} (P04 construction line).
Prints per class: a, m, hits, first/last point, m/n, and a summary (hit histogram, modulus bands,
short (2-hit) classes and their positions, backbone = classes with m <= n/5, point share, pairwise
Z-disjointness of the backbone, heft sum 1/m)."""
import json, sys
from fractions import Fraction
from math import gcd

def report(n, classes, out=print):
    rows = []
    for a, m in classes:
        a = (a - 1) % m + 1
        pts = list(range(a, n + 1, m))
        rows.append((m, a, len(pts), pts[0], pts[-1]))
    rows.sort()
    cov = sorted(x for m, a, k, s, e in rows for x in range(a, n + 1, m))
    assert cov == list(range(1, n + 1)), "not an exact cover"
    assert len({r[0] for r in rows}) == len(rows), "repeated modulus"
    hist = {}
    for r in rows:
        hist[r[2]] = hist.get(r[2], 0) + 1
    heft = sum(Fraction(1, r[0]) for r in rows)
    out(f"n={n} classes={len(rows)} hits-histogram={dict(sorted(hist.items()))} heft={float(heft):.4f}")
    out("  m    a  k  first last  m/n")
    for m, a, k, s, e in rows:
        tag = " <-- 2-hit" if k == 2 else ""
        out(f"{m:3d} {a:4d} {k:2d} {s:5d} {e:4d}  {m/n:.3f}{tag}")
    bb = [r for r in rows if r[0] <= n / 5]
    out(f"backbone (m<=n/5): {[(r[1], r[0]) for r in bb]} points={sum(r[2] for r in bb)} (n/10-5.5={n/10-5.5:.1f})")
    bad = []
    for i in range(len(bb)):
        for j in range(i + 1, len(bb)):
            (m1, a1, *_), (m2, a2, *_) = bb[i], bb[j]
            g = gcd(m1, m2)
            if (a1 - a2) % g == 0:
                bad.append(((a1, m1), (a2, m2)))
    out(f"backbone pairs meeting in Z (lcm>n necessarily): {bad}")
    bands = {}
    for m, a, k, s, e in rows:
        b = min(int(m / n * 12), 11)
        bands.setdefault(b, []).append(m)
    out("modulus bands (m/n in [b/12,(b+1)/12)): " + ", ".join(f"{b}/12:{len(v)}" for b, v in sorted(bands.items())))
    short = [(a, m, s, e) for m, a, k, s, e in rows if k == 2]
    for a, m, s, e in short:
        pos = "start-in-middle" if 3 * s > n else ("end-in-middle" if 3 * e < 2 * n + 3 else "crossing")
        out(f"  2-hit class ({a},{m}) = {{{s},{e}}}: {pos}; a+2m-n={a+2*m-n}")

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        d = json.load(open(fn))
        report(d["n"], d["classes"])
        print()

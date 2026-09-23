#!/usr/bin/env python3
"""Pencil structure of a cover of [1,n]: every class (a,m) has a right neighbour R = e+m in [n+1, n+m]
(e = last point) and a left neighbour Lf = a-m in [1-m, 0].  Classes sharing R (resp. Lf) form a right
(resp. left) pencil: they are the classes x == R (mod m).  Prints pencils with >= 2 classes and the
fraction of points they carry."""
import json, sys
from collections import defaultdict

def pencils(n, cls):
    R, L = defaultdict(list), defaultdict(list)
    for a, m in cls:
        a = (a - 1) % m + 1
        e = a + ((n - a) // m) * m
        k = (n - a) // m + 1
        R[e + m].append((m, k))
        L[a - m].append((m, k))
    return R, L

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        d = json.load(open(fn))
        n, cls = d["n"], d["classes"]
        R, L = pencils(n, cls)
        print(f"{fn.split('/')[-1]} n={n} classes={len(cls)}")
        for name, P, off in (("right", R, n), ("left", L, 0)):
            big = sorted(P.items(), key=lambda t: -sum(k for m, k in t[1]))
            s = [f"c={c}({'n+' if name=='right' else ''}{c-off}): moduli {sorted(m for m,k in v)} pts={sum(k for m,k in v)}" for c, v in big if len(v) >= 2]
            print(f"  {name} pencils:", "; ".join(s[:5]))

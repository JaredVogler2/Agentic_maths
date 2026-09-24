#!/usr/bin/env python3
"""Sextuples of the form (regular quintuple) + f, f found by the triple-curve coset
search (the structure observed in Gibbs's 1999 sextuple and in the almost-septuple
seeds).  Reproduction of a known mechanism, used to measure search rate and to feed
flipbfs.py.

Pipeline: low-height triples (grid |p|,q <= H) -> regular quadruples -> regular
quintuples R -> extensions_of_quintuple(R, B) -> sextuples; then every quintuple
with >= 2 distinct extensions is an almost-septuple; its pair(s) are tested.

Usage: python3 regquint_ext.py --H 30 --B 1 --budget 120 --out res.json
"""

import argparse
import json
import sys
import time
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt

try:
    from .regular import triple_ext, quad_ext
    from .extsearch import extensions_of_quintuple, compatible
    from .verify_frac import check_tuple
    from . import verify_int
except ImportError:
    from regular import triple_ext, quad_ext
    from extsearch import extensions_of_quintuple, compatible
    from verify_frac import check_tuple
    import verify_int


def s(x):
    return "%d/%d" % (x.numerator, x.denominator) if x.denominator != 1 else str(x.numerator)


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def triples_grid(H):
    V = []
    for q in range(1, H + 1):
        for p in range(1, H + 1):
            if gcd(p, q) == 1:
                V += [(p, q), (-p, q)]
    n = len(V)
    adj = [set() for _ in range(n)]
    for i in range(n):
        p1, q1 = V[i]
        for j in range(i + 1, n):
            p2, q2 = V[j]
            if is_sq((p1 * p2 + q1 * q2) * q1 * q2):
                adj[i].add(j)
                adj[j].add(i)
    fr = [Fraction(p, q) for p, q in V]
    out = []
    for i in range(n):
        for j in adj[i]:
            if j > i:
                for k in adj[i] & adj[j]:
                    if k > j:
                        out.append((fr[i], fr[j], fr[k]))
    # low height first
    out.sort(key=lambda t: max(max(abs(x.numerator), x.denominator) for x in t))
    return out


def regular_quintuples(triples):
    seen = set()
    for (a, b, c) in triples:
        for d in triple_ext(a, b, c):
            if d in (0, a, b, c) or a * b * c * d == 1:
                continue
            for e in quad_ext(a, b, c, d):
                if e in (0, a, b, c, d):
                    continue
                k = tuple(sorted((a, b, c, d, e)))
                if k not in seen:
                    seen.add(k)
                    yield list(k)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--H", type=int, default=30)
    ap.add_argument("--B", type=int, default=1)
    ap.add_argument("--budget", type=float, default=120)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    c0 = time.process_time()
    t_end = time.time() + a.budget
    tr = triples_grid(a.H)
    stats = {"H": a.H, "B": a.B, "triples": len(tr), "quintuples_searched": 0, "points": 0}
    ext_of = {}
    for R in regular_quintuples(tr):
        if time.time() > t_end:
            break
        stats["quintuples_searched"] += 1
        exts = extensions_of_quintuple(R, B=a.B, stats=stats, deadline=t_end)
        if exts:
            ext_of[tuple(R)] = exts
    sexts = set()
    for R, exts in ext_of.items():
        for z in exts:
            sx = tuple(sorted(list(R) + [z]))
            ok1, _ = check_tuple(list(sx))
            ok2, _ = verify_int.verify_strings([s(x) for x in sx])
            assert ok1 and ok2
            sexts.add(sx)
    almost = {R: e for R, e in ext_of.items() if len(e) >= 2}
    sept = []
    for R, e in almost.items():
        for z1, z2 in combinations(sorted(e), 2):
            if compatible(z1, z2):
                sept.append([s(x) for x in list(R) + [z1, z2]])
    stats.update({"quintuples_with_ext": len(ext_of), "sextuples": len(sexts),
                  "almost_septuples(quintuples with >=2 ext)": len(almost),
                  "max_ext_per_quintuple": max([len(e) for e in ext_of.values()] or [0]),
                  "septuples": len(sept), "cpu_s": round(time.process_time() - c0, 1)})
    print(json.dumps(stats, indent=1))
    if a.out:
        json.dump({"stats": stats,
                   "sextuples": [[s(x) for x in sx] for sx in sorted(sexts)],
                   "almost_septuples": [{"quintuple": [s(x) for x in R], "extensions": [s(z) for z in sorted(e)]}
                                        for R, e in almost.items()],
                   "septuples": sept}, open(a.out, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

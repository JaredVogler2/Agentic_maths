#!/usr/bin/env python3
"""Low-height sextuple generator (reproduces the KNOWN Gibbs / Dujella-Kazalicki-
Mikic-Szikszai mechanism; not new mathematics).

1. V = rationals p/q with 1 <= |p| <= H, 1 <= q <= H, gcd = 1 (both signs unless --positive).
2. Compatibility graph on V; enumerate triangles {a,b,c} (Diophantine triples).
3. For each triple, regular quadruples U = {a,b,c,d+-}; for each U the two regular
   quintuple extensions e+, e-.  If e+ e- + 1 is a square, {a,b,c,d,e+,e-} is a
   sextuple (it contains two regular quintuples).
Every sextuple is checked by both verifiers before output.

Usage: python3 gensext.py --H 12 --budget 60 --out sext.json
"""

import argparse
import json
import sys
import time
from fractions import Fraction
from math import gcd, isqrt

try:
    from .regular import triple_ext, quad_ext
    from .verify_frac import check_tuple, rational_sqrt
    from . import verify_int
except ImportError:
    from regular import triple_ext, quad_ext
    from verify_frac import check_tuple, rational_sqrt
    import verify_int


def s(x):
    return "%d/%d" % (x.numerator, x.denominator) if x.denominator != 1 else str(x.numerator)


def is_sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def gen(H, budget, positive=False):
    t_end = time.time() + budget
    V = []
    for q in range(1, H + 1):
        for p in range(1, H + 1):
            if gcd(p, q) == 1:
                V.append((p, q))
                if not positive:
                    V.append((-p, q))
    n = len(V)
    # adjacency via integer criterion (p1p2+q1q2)*q1q2 square
    adj = [set() for _ in range(n)]
    for i in range(n):
        p1, q1 = V[i]
        for j in range(i + 1, n):
            p2, q2 = V[j]
            if is_sq((p1 * p2 + q1 * q2) * q1 * q2):
                adj[i].add(j)
                adj[j].add(i)
    triples = []
    for i in range(n):
        for j in adj[i]:
            if j > i:
                for k in adj[i] & adj[j]:
                    if k > j:
                        triples.append((i, j, k))
    fr = [Fraction(p, q) for p, q in V]
    sexts = set()
    nquad = 0
    done_triples = 0
    for (i, j, k) in triples:
        if time.time() > t_end:
            break
        done_triples += 1
        a, b, c = fr[i], fr[j], fr[k]
        for d in triple_ext(a, b, c):
            if d in (0, a, b, c) or a * b * c * d == 1:
                continue
            nquad += 1
            ep, em = quad_ext(a, b, c, d)
            if ep == em or 0 in (ep, em) or ep in (a, b, c, d) or em in (a, b, c, d):
                continue
            if rational_sqrt(ep * em + 1) is not None:
                cand = tuple(sorted((a, b, c, d, ep, em)))
                if cand not in sexts:
                    ok1, _ = check_tuple(list(cand))
                    ok2, _ = verify_int.verify_strings([s(x) for x in cand])
                    assert ok1 == ok2
                    if ok1:
                        sexts.add(cand)
    return {"H": H, "V": n, "triples": len(triples), "triples_done": done_triples,
            "regular_quadruples": nquad, "sextuples": len(sexts)}, sexts


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--H", type=int, default=12)
    ap.add_argument("--budget", type=float, default=60)
    ap.add_argument("--positive", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    t0 = time.process_time()
    st, sexts = gen(a.H, a.budget, a.positive)
    st["cpu_s"] = round(time.process_time() - t0, 1)
    print(json.dumps(st))
    if a.out:
        json.dump({"stats": st, "sextuples": [{"elems": [s(x) for x in sx]} for sx in sorted(sexts)]},
                  open(a.out, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

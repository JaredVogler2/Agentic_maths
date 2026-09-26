#!/usr/bin/env python3
"""R3 step 1: (s,t) fibre tables for (m,n,k) Gog and Magog trapezoids in F1, by enumeration,
plus the recursion identities of research/P06_FROZEN_STATEMENT.md sec. 7.2 checked on the tables.

Usage: python3 fibres.py K NMAX [MMAX] > out.json
"""
import json
import sys
import time
from collections import Counter, defaultdict

import common as C


def table(fam, n, k, m):
    cnt = Counter()
    for X in C.gen(fam, n, k, m):
        cnt[C.st(fam, X, m)] += 1
    return cnt


def main():
    k = int(sys.argv[1])
    nmax = int(sys.argv[2])
    mmax = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    out = {"k": k, "tables": {}, "checks": []}
    T = {}
    for m in range(mmax + 1):
        for n in range(k, nmax + 1 - (2 if m >= 2 else 0) - (1 if m == 1 else 0)):
            t0 = time.time()
            g = table('G', n, k, m)
            mg = table('M', n, k, m)
            T[(m, n, 'G')] = g
            T[(m, n, 'M')] = mg
            eq = (g == mg)
            out["tables"][f"m{m}_n{n}"] = {
                "gog": sorted([list(key) + [v] for key, v in g.items()]),
                "magog": sorted([list(key) + [v] for key, v in mg.items()]),
                "equal": eq, "total": sum(g.values()), "sec": round(time.time() - t0, 2)}
            print(f"m={m} n={n} k={k} total={sum(g.values())} joint (s,t) equal: {eq}  "
                  f"({time.time() - t0:.1f}s)", file=sys.stderr, flush=True)
    # recursion identities for m = 0 (frozen 7.2 and the t = 1 analogue)
    for n in range(k + 1, nmax + 1):
        for fam in 'GM':
            cur = T.get((0, n, fam))
            prev = T.get((0, n - 1, fam))
            if cur is None or prev is None:
                continue
            tmarg = Counter()
            smarg = Counter()
            for (s, t), v in prev.items():
                tmarg[t] += v
                smarg[s] += v
            s1 = {t: v for (s, t), v in cur.items() if s == 1}
            t1 = {s: v for (s, t), v in cur.items() if t == 1}
            ok_s1 = s1 == {t + 1: v for t, v in tmarg.items()}
            ok_t1 = t1 == {s + 1: v for s, v in smarg.items()}
            out["checks"].append({"n": n, "fam": fam, "s=1 fibre = (n-1) t-marginal shifted": ok_s1,
                                  "t=1 fibre = (n-1) s-marginal shifted": ok_t1})
            print(n, fam, "s=1:", ok_s1, " t=1:", ok_t1, file=sys.stderr)
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()

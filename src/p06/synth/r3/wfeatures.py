#!/usr/bin/env python3
"""R3 step 4 in the W-frame: statistics given by ONE formula on W(n,k) that are jointly
equidistributed with (s,t) on Gog and on Mo (the Magog image).  Such statistics are automatically
preserved by the identity on the intersection Gog & Mo, so they are the natural refinement for
an "identity on the intersection + exchange on the rest" bijection.

Usage: python3 wfeatures.py K NMIN NMAX
"""
import itertools
import sys
from collections import Counter

import wframe as W


def wfeats(R):
    k = len(R)
    f = {}
    for r in range(k):
        row = R[r]
        L = len(row)
        p = f"R{r + 1}."
        f[p + "ones"] = sum(1 for v in row if v == 1)
        f[p + "max"] = sum(1 for i, v in enumerate(row) if v == i + 1)
        f[p + "flat"] = sum(1 for i in range(L - 1) if row[i + 1] == row[i])
        f[p + "up1"] = sum(1 for i in range(L - 1) if row[i + 1] == row[i] + 1)
        f[p + "last"] = row[-1]
        f[p + "twos"] = sum(1 for v in row if v == 2)
        f[p + "maxm1"] = sum(1 for i, v in enumerate(row) if v == i)
        f[p + "sum"] = sum(row)
    for r in range(k - 1):
        up, lo = R[r], R[r + 1]
        L = len(lo)
        p = f"R{r + 1}{r + 2}."
        f[p + "eq"] = sum(1 for i in range(L) if up[i] == lo[i])
        f[p + "osc"] = sum(1 for i in range(L) if up[i + 1] == lo[i] + 1)
        f[p + "eqsh"] = sum(1 for i in range(L) if up[i + 1] == lo[i])
        f[p + "diff1"] = sum(1 for i in range(L) if lo[i] == up[i] + 1)
        f[p + "lastdiff"] = up[-1] - lo[-1]
    return f


def main():
    K, nmin, nmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    for n in range(nmin, nmax + 1):
        G = [(W.st_w(R), wfeats(R)) for R in W.gen_gog_w(n, K)]
        M = [(W.st_w(R), wfeats(R)) for R in W.gen_mo_w(n, K)]
        names = sorted(G[0][1].keys())
        single = []
        for u in names:
            if Counter((st, f[u]) for st, f in G) == Counter((st, f[u]) for st, f in M):
                single.append(u)
        print(f"k={K} n={n}: same-formula stats jointly equidistributed with (s,t): {single}", flush=True)
        # maximal joint sets among the single survivors (greedy + pairs)
        best = []
        for r in range(2, min(6, len(single)) + 1):
            for sub in itertools.combinations(single, r):
                cg = Counter((st,) + tuple(f[u] for u in sub) for st, f in G)
                cm = Counter((st,) + tuple(f[u] for u in sub) for st, f in M)
                if cg == cm:
                    best.append(sub)
        maxr = max((len(b) for b in best), default=1)
        print(f"   joint subsets of max size {maxr}: {[b for b in best if len(b) == maxr][:10]}", flush=True)


if __name__ == "__main__":
    main()

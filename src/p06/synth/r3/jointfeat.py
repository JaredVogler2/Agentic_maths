#!/usr/bin/env python3
"""R3 step 4: joint equidistribution tests for tuples of (Gog stat, Magog stat) pairs on (n,2),
frame F1 (rows A = row 1 of length n, B = row 2 of length n-1).  EXPERIMENTAL.
Usage: python3 jointfeat.py NMIN NMAX
"""
import itertools
import sys
from collections import Counter

import common as C
from features import feats


def main():
    nmin, nmax = int(sys.argv[1]), int(sys.argv[2])
    pairs_all = None
    for n in range(nmin, nmax + 1):
        FG = [(C.st('G', X), feats('G', X)) for X in C.gen('G', n, 2)]
        FM = [(C.st('M', X), feats('M', X)) for X in C.gen('M', n, 2)]
        names = sorted(FG[0][1].keys())
        dg = {u: Counter((st, f[u]) for st, f in FG) for u in names}
        dm = {u: Counter((st, f[u]) for st, f in FM) for u in names}
        pairs = [(u, v) for u in names for v in names if dg[u] == dm[v]]
        # drop trivial pairs (functions of (s,t))
        triv = {('A.ones', 'A.max'), ('A.lastonepos', 'A.max'), ('B.max', 'B.ones'), ('B.max', 'B.lastonepos')}
        pairs = [p for p in pairs if p not in triv]
        pairs_all = pairs if pairs_all is None else [p for p in pairs_all if p in pairs]
        print(f"n={n} nontrivial single pairs: {pairs}", flush=True)
        best = []
        for r in range(2, len(pairs) + 1):
            for sub in itertools.combinations(pairs, r):
                if len(set(u for u, v in sub)) < r or len(set(v for u, v in sub)) < r:
                    continue
                cg = Counter((st,) + tuple(f[u] for u, v in sub) for st, f in FG)
                cm = Counter((st,) + tuple(f[v] for u, v in sub) for st, f in FM)
                if cg == cm:
                    best.append(sub)
        print(f"   jointly equidistributed tuples (size>=2): {best}", flush=True)
        # fibre sizes of the maximal tuple
        if best:
            mx = max(best, key=len)
            cg = Counter((st,) + tuple(f[u] for u, v in mx) for st, f in FG)
            print(f"   max tuple {mx}: #classes {len(cg)}, max class size {max(cg.values())}, "
                  f"mean {sum(cg.values())/len(cg):.2f}", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""R3: the W-frame peeling map Delta = "drop position 1 of every row and lower every entry >= 2 by one".
Delta maps Gog(n,k) -> Gog(n-1,k) and Mo(n,k) -> Mo(n-1,k) (W-frame, see wframe.py).
Test: do the fibre-size multisets agree (necessary for a Delta-compatible bijection)?  Also with (s,t).
EXPERIMENTAL / VERIFIED_FINITE_RESULT for the stated n.
"""
import sys
from collections import Counter, defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W


def delta(R):
    return tuple(tuple(v - 1 if v >= 2 else 1 for v in row[1:]) for row in R)


if __name__ == "__main__":
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for n in range(K + 1, int(sys.argv[1]) + 1):
        res = {}
        for fam, gen, chk in (('G', W.gen_gog_w, W.is_gog_w), ('M', W.gen_mo_w, W.is_mo_w)):
            fib = defaultdict(list)
            for R in gen(n, K):
                D = delta(R)
                assert chk(D, n - 1, K), (fam, R, D)
                fib[D].append(W.st_w(R))
            res[fam] = fib
        sizesG = Counter(len(v) for v in res['G'].values())
        sizesM = Counter(len(v) for v in res['M'].values())
        stG = Counter(tuple(sorted(Counter(v).items())) for v in res['G'].values())
        stM = Counter(tuple(sorted(Counter(v).items())) for v in res['M'].values())
        # with the base (s,t) as well
        stG2 = Counter((W.st_w(D), tuple(sorted(Counter(v).items()))) for D, v in res['G'].items())
        stM2 = Counter((W.st_w(D), tuple(sorted(Counter(v).items()))) for D, v in res['M'].items())
        print(f"k={K} n={n}: fibre-size multisets equal: {sizesG == sizesM}; "
              f"fibre (s,t)-multiset multisets equal: {stG == stM}; with base (s,t): {stG2 == stM2}", flush=True)

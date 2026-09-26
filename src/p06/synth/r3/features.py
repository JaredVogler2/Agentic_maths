#!/usr/bin/env python3
"""R3 step 4: a small statistic library on (m,n,2) Gog and Magog trapezoids in F1, and a search for
statistics u (Gog) / u' (Magog) such that (s,t,u) and (s',t',u') are jointly equidistributed.

Rows (0-based position i, bound i+1+m): A = row 1 (length n), B = row 2 (length n-1).
Usage: python3 features.py NMIN NMAX [M] > out.json
"""
import json
import sys
from collections import Counter, defaultdict

import common as C


def row_feats(R, m, pre):
    L = len(R)
    f = {}
    f[pre + "ones"] = sum(1 for v in R if v == 1)
    f[pre + "twos"] = sum(1 for v in R if v == 2)
    f[pre + "max"] = sum(1 for i, v in enumerate(R) if v == i + 1 + m)
    f[pre + "max-1"] = sum(1 for i, v in enumerate(R) if v == i + m)
    f[pre + "last"] = R[-1] if L else 0
    f[pre + "lastslack"] = (L + m - R[-1]) if L else 0
    f[pre + "sum"] = sum(R)
    f[pre + "area"] = sum(i + 1 + m - v for i, v in enumerate(R))
    f[pre + "distinct"] = len(set(R))
    f[pre + "plateaus"] = sum(1 for i in range(1, L) if R[i] == R[i - 1])
    f[pre + "jumps>1"] = sum(1 for i in range(1, L) if R[i] > R[i - 1] + 1)
    f[pre + "steps1"] = sum(1 for i in range(1, L) if R[i] == R[i - 1] + 1)
    # first return: smallest i >= 2 (1-based) with R_i = i + m
    fr = 0
    for i in range(1, L):
        if R[i] == i + 1 + m:
            fr = i + 1
            break
    f[pre + "firstmax>1"] = fr
    lr = 0
    for i in range(L):
        if R[i] == i + 1 + m:
            lr = i + 1
    f[pre + "lastmaxpos"] = lr
    # initial run of ones
    f[pre + "lastonepos"] = max([i + 1 for i, v in enumerate(R) if v == 1] or [0])
    f[pre + "valleys"] = sum(1 for i in range(1, L) if R[i] > R[i - 1])
    return f


def feats(fam, X, m=0):
    A, B = X[0], X[1]
    n = len(A)
    f = {}
    f.update(row_feats(A, m, "A."))
    f.update(row_feats(B, m, "B."))
    f["eq"] = sum(1 for i in range(n - 1) if A[i] == B[i])
    f["eq+1"] = sum(1 for i in range(n - 1) if A[i + 1] == B[i] + 1)   # Gog shifted contact
    f["eqsh"] = sum(1 for i in range(n - 1) if A[i + 1] == B[i])
    f["diff1"] = sum(1 for i in range(n - 1) if abs(A[i] - B[i]) == 1)
    f["sumdiff"] = sum(abs(A[i] - B[i]) for i in range(n - 1))
    f["AN-BN1"] = A[-1] - B[-1]
    f["AN1-BN1"] = A[-2] - B[-1]
    f["tot"] = sum(A) + sum(B)
    # BC apex statistic (research/P06_FROZEN_STATEMENT.md sec. 4.3), m = 0 only
    if fam == 'G':
        f["beta"] = n + 1 - A[-1]
    else:
        f["beta"] = 1 + (A[-1] - A[-2]) + ((B[-1] - B[-2]) if n >= 3 else B[-1])
    return f


def main():
    nmin, nmax = int(sys.argv[1]), int(sys.argv[2])
    m = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    result = {}
    for n in range(nmin, nmax + 1):
        FG = [(C.st('G', X, m), feats('G', X, m)) for X in C.gen('G', n, 2, m)]
        FM = [(C.st('M', X, m), feats('M', X, m)) for X in C.gen('M', n, 2, m)]
        names = sorted(FG[0][1].keys())
        dg = {u: Counter((st, f[u]) for st, f in FG) for u in names}
        dm = {u: Counter((st, f[u]) for st, f in FM) for u in names}
        good = []
        for u in names:
            for v in names:
                if dg[u] == dm[v]:
                    good.append((u, v))
        # trivial pairs are those where the statistic is a function of (s,t) on both sides
        result[n] = good
        print(n, len(good), good, file=sys.stderr, flush=True)
    json.dump(result, sys.stdout, indent=1)


if __name__ == "__main__":
    main()

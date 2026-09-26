#!/usr/bin/env python3
"""R3: exhaustive check of the five-statistic joint equidistribution (sec. 3) and of the Magog (s,t,e) symmetry,
for one n (k = 2), streaming over the W-frame generators.  Usage: python3 check5.py N"""
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import common as C


def gstats(A, B):
    n = len(A)
    s = sum(1 for i, v in enumerate(B) if v == i + 1)
    t = sum(1 for v in A if v == 1)
    u1 = sum(1 for i in range(n - 1) if A[i + 1] <= A[i])
    u2 = sum(1 for i in range(n - 2) if B[i + 1] <= B[i])
    u3 = sum(1 for i in range(n - 1) if A[i + 1] == B[i] + 1)
    return (s, t, u1, u2, u3)


def mstats(A, B):
    n = len(A)
    s = sum(1 for i, v in enumerate(B) if v == i + 1)
    t = sum(1 for v in A if v == 1)
    u1 = sum(1 for i in range(n - 1) if A[i + 1] <= A[i])
    u2 = sum(1 for i in range(n - 2) if B[i + 1] <= B[i])
    return (s, t, u1, u2, A[-1] - 1)


if __name__ == "__main__":
    n = int(sys.argv[1])
    cg = Counter()
    for X in C.gen('G', n, 2):
        cg[gstats(X[0], X[1])] += 1
    cm = Counter()
    sym = Counter()
    for X in C.gen('M', n, 2):
        A = tuple(i + 2 - v for i, v in enumerate(X[0]))
        B = tuple(i + 2 - v for i, v in enumerate(X[1]))
        st5 = mstats(A, B)
        cm[st5] += 1
        e = sum(1 for i in range(n - 1) if A[i] == B[i])
        sym[(st5[0], st5[1], e)] += 1
    symok = sym == Counter({(e, t, s): v for (s, t, e), v in sym.items()})
    print(f"n={n}: |Gog|={sum(cg.values())} |Mo|={sum(cm.values())}  5-statistic joint distributions equal: "
          f"{cg == cm}  (#classes {len(cg)}, max {max(cg.values())});  Magog (s,t,e) symmetric in s<->e: {symok}",
          flush=True)

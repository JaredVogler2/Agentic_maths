#!/usr/bin/env python3
"""R3: search for a Gog-side realisation of the s = 2 identity  #{s=2,t} = (k-1)T_{n-1}(t-1) + T_{n-1}(t), k = 2.
Candidate operations on the s = 2 fibre (i0 = the unique i >= 2 with B(i) = i, 1-based):
  delete position jA of A and jB of B, jA, jB in {1, 2, i0-1, i0, i0+1, n-ish}, then optionally subtract dA from
  A's entries at positions >= pA and dB from B's entries at positions >= pB (pA, pB in {1, 2, i0-1, i0, i0+1, none}).
Accept an operation if every image lies in Gog(n-1,2), every (n-1)-object has exactly 2 preimages, and the two
preimages have t-values {t', t'+1}.  EXPERIMENTAL.
"""
import itertools
import sys
from collections import Counter, defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W

POSN = ['1', '2', 'i0-1', 'i0', 'i0+1']
SUBP = ['none', '1', '2', 'i0-1', 'i0', 'i0+1']


def resolve(tag, i0):
    return {'1': 1, '2': 2, 'i0-1': i0 - 1, 'i0': i0, 'i0+1': i0 + 1}[tag]


def apply(R, op):
    jA, jB, dA, pA, dB, pB = op
    A, B = list(R[0]), list(R[1])
    i0 = [i + 1 for i in range(1, len(B)) if B[i] == i + 1][0]
    a, b = resolve(jA, i0), resolve(jB, i0)
    if not (1 <= a <= len(A) and 1 <= b <= len(B)):
        return None
    del A[a - 1]
    del B[b - 1]
    if pA != 'none':
        p = resolve(pA, i0)
        A = [v - dA if i + 1 >= p else v for i, v in enumerate(A)]
    if pB != 'none':
        p = resolve(pB, i0)
        B = [v - dB if i + 1 >= p else v for i, v in enumerate(B)]
    return (tuple(A), tuple(B))


if __name__ == "__main__":
    NS = [int(x) for x in sys.argv[1:]] or [4, 5, 6]
    data = {}
    for n in NS:
        fib = [R for R in W.gen_gog_w(n, 2) if W.st_w(R)[0] == 2]
        small = set(W.gen_gog_w(n - 1, 2))
        data[n] = (fib, small)
    ops = [(jA, jB, dA, pA, dB, pB) for jA in POSN for jB in POSN for dA in (1,) for pA in SUBP
           for dB in (1,) for pB in SUBP]
    good = []
    for op in ops:
        ok = True
        for n in NS:
            fib, small = data[n]
            pre = defaultdict(list)
            for R in fib:
                X = apply(R, op)
                if X is None or X not in small:
                    ok = False
                    break
                pre[X].append(W.st_w(R)[1])
            if not ok:
                break
            if len(pre) != len(small) or any(len(v) != 2 for v in pre.values()):
                ok = False
                break
            if any(sorted(v) != [W.st_w(X)[1], W.st_w(X)[1] + 1] for X, v in pre.items()):
                ok = False
                break
        if ok:
            good.append(op)
    print("operations tested:", len(ops), " realising the s=2 identity:", good)

#!/usr/bin/env python3
"""R3: cross-family joint-equidistribution search in the W-frame for general k.
For each Gog statistic u and Mo statistic v (from one library, applied to W-arrays), test whether
(s,t,u) on Gog(n,k) and (s,t,v) on Mo(n,k) are equidistributed, then grow a maximal tuple greedily.
EXPERIMENTAL.  Usage: python3 wjoint.py K NMIN NMAX
"""
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W


def lib(R):
    k = len(R)
    f = {}
    for r in range(k):
        row = R[r]
        L = len(row)
        p = f"R{r+1}."
        f[p + "ones"] = sum(1 for v in row if v == 1)
        f[p + "max"] = sum(1 for i, v in enumerate(row) if v == i + 1)
        f[p + "flat"] = sum(1 for i in range(L - 1) if row[i + 1] == row[i])
        f[p + "nonup"] = sum(1 for i in range(L - 1) if row[i + 1] <= row[i])
        f[p + "up1"] = sum(1 for i in range(L - 1) if row[i + 1] == row[i] + 1)
        f[p + "up>=1"] = sum(1 for i in range(L - 1) if row[i + 1] >= row[i] + 1)
        f[p + "last-1"] = row[-1] - 1
        f[p + "L-last"] = L - row[-1]
        f[p + "down"] = sum(1 for i in range(L - 1) if row[i + 1] < row[i])
    for r in range(k - 1):
        up, lo = R[r], R[r + 1]
        L = len(lo)
        p = f"X{r+1}{r+2}."
        f[p + "eq"] = sum(1 for i in range(L) if up[i] == lo[i])
        f[p + "osc"] = sum(1 for i in range(L) if up[i + 1] == lo[i] + 1)
        f[p + "eqsh"] = sum(1 for i in range(L) if up[i + 1] == lo[i])
        f[p + "d1"] = sum(1 for i in range(L) if lo[i] == up[i] + 1)
    return f


def arr(objs):
    F = [lib(R) for R in objs]
    names = sorted(F[0])
    return names, np.array([[f[x] for x in names] for f in F], dtype=np.int64), np.array([W.st_w(R) for R in objs])


def key(A, S, cols):
    k = S[:, 0] * 64 + S[:, 1]
    for c in cols:
        k = k * 61 + A[:, c] + 1
    return np.sort(k)


def main():
    K, nmin, nmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    data = {}
    for n in range(nmin, nmax + 1):
        names, AG, SG = arr(list(W.gen_gog_w(n, K)))
        _, AM, SM = arr(list(W.gen_mo_w(n, K)))
        data[n] = (AG, SG, AM, SM)
    base = []
    while True:
        cands = []
        for iu, u in enumerate(names):
            for iv, v in enumerate(names):
                if (iu, iv) in base:
                    continue
                ok = True
                for n in range(nmin, nmax + 1):
                    AG, SG, AM, SM = data[n]
                    if not np.array_equal(key(AG, SG, [x for x, y in base] + [iu]),
                                          key(AM, SM, [y for x, y in base] + [iv])):
                        ok = False
                        break
                if ok:
                    AG, SG, AM, SM = data[nmax]
                    ncls = len(np.unique(key(AG, SG, [x for x, y in base] + [iu])))
                    nb = len(np.unique(key(AG, SG, [x for x, y in base])))
                    if ncls > nb:
                        cands.append((-ncls, u, v, iu, iv))
        cands.sort()
        print(f"k={K} base {[(names[x], names[y]) for x, y in base]}: improving pairs "
              f"{[(c[1], c[2], -c[0]) for c in cands[:12]]}", flush=True)
        if not cands:
            break
        base.append((cands[0][3], cands[0][4]))
    AG, SG, AM, SM = data[nmax]
    _, cnt = np.unique(key(AG, SG, [x for x, y in base]), return_counts=True)
    print(f"final: {len(cnt)} classes at n={nmax}, max class {cnt.max()}, total {cnt.sum()}")


if __name__ == "__main__":
    main()

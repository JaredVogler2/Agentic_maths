#!/usr/bin/env python3
"""R3 step 4: statistic library in the HEIGHT picture and greedy search for statistics jointly
equidistributed with Krattenthaler's (s,t) on (n,2).  EXPERIMENTAL.

Height picture (derived from the W-frame, wframe.py; 1-based i):
  Gog (W-rows A, B = F1 rows):  q_i = i - A(i)  (long, i=1..n),  p_i = i - B(i)  (short, i=1..n-1)
      conditions: q, p Dyck height sequences (h_1=0, h_{i+1} <= h_i+1, h >= 0),
                  p_i <= q_i and p_i <= q_{i+1}.
      s = #{p_i = 0} (returns of p),  t = #{q_i = i-1} (first-peak height of q)
  Mo  (W-rows A, B):             a_i = A(i) - 1 (long),  b_i = B(i) - 1 (short)
      conditions: a, b Dyck height sequences, a_i <= b_i (i <= n-1).
      s = #{b_i = i-1} (first-peak height of b),  t = #{a_i = 0} (returns of a)
Natural row correspondence suggested by the data: Gog q <-> Mo a (long), Gog p <-> Mo b (short).
"""
import sys
from collections import Counter

import numpy as np

import wframe as W


def gog_heights(R):
    A, B = R
    q = tuple(i + 1 - v for i, v in enumerate(A))
    p = tuple(i + 1 - v for i, v in enumerate(B))
    return p, q          # (short, long)


def mo_heights(R):
    A, B = R
    a = tuple(v - 1 for v in A)
    b = tuple(v - 1 for v in B)
    return b, a          # (short, long)


def pathstats(h, pre):
    L = len(h)
    f = {}
    f[pre + "ret"] = sum(1 for v in h if v == 0)
    fph = 0
    for i, v in enumerate(h):
        if v == i:
            fph = i + 1
        else:
            break
    f[pre + "fph"] = fph
    f[pre + "last"] = h[-1]
    f[pre + "dr"] = sum(1 for i in range(L - 1) if h[i + 1] == h[i] + 1)
    f[pre + "flat"] = sum(1 for i in range(L - 1) if h[i + 1] == h[i])
    f[pre + "val"] = L - 1 - f[pre + "dr"]
    f[pre + "dd"] = sum(1 for i in range(L - 1) if h[i + 1] <= h[i] - 1)
    f[pre + "nonpeakret"] = sum(1 for i in range(1, L) if h[i] == 0 and h[i - 1] > 0)
    f[pre + "runs"] = 1 + sum(1 for i in range(1, L - 1) if (h[i + 1] == h[i] + 1) != (h[i] == h[i - 1] + 1))
    f[pre + "down"] = sum(1 for i in range(L - 1) if h[i + 1] < h[i])
    f[pre + "maxh"] = max(h)
    f[pre + "area"] = sum(h)
    f[pre + "hills"] = sum(1 for i in range(L) if h[i] == 0 and (i == L - 1 or h[i + 1] == 0))
    fr = L + 1
    for i in range(1, L):
        if h[i] == 0:
            fr = i + 1
            break
    f[pre + "firstret"] = fr
    f[pre + "lastret"] = max(i + 1 for i in range(L) if h[i] == 0)
    f[pre + "ones"] = sum(1 for v in h if v == 1)
    f[pre + "nlast"] = sum(1 for v in h if v == h[-1])
    f[pre + "dropsum"] = sum(h[i] - h[i + 1] for i in range(L - 1) if h[i + 1] < h[i])
    f[pre + "peaks1"] = sum(1 for i in range(L) if (i == L - 1 or h[i + 1] <= h[i]) and h[i] == 0)
    f[pre + "lastpeakpos"] = max([i + 1 for i in range(L - 1) if h[i + 1] <= h[i]] + [0])
    f[pre + "sub1"] = sum(1 for i, v in enumerate(h) if v == i - 1)   # one below the diagonal
    return f


def crossstats(lo, hi, pre):
    """lo short (length L), hi long (length L+1) or both; generic contacts."""
    L = len(lo)
    f = {}
    f[pre + "eq0"] = sum(1 for i in range(L) if lo[i] == hi[i])
    f[pre + "eq1"] = sum(1 for i in range(L) if lo[i] == hi[i + 1])
    f[pre + "eqboth"] = sum(1 for i in range(L) if lo[i] == hi[i] == hi[i + 1])
    f[pre + "d1"] = sum(1 for i in range(L) if hi[i] - lo[i] == 1)
    f[pre + "dsum"] = sum(hi[i] - lo[i] for i in range(L))
    f[pre + "dlast"] = hi[L - 1] - lo[L - 1]
    f[pre + "hlast-lolast"] = hi[L] - lo[L - 1]
    f[pre + "eqm1"] = sum(1 for i in range(1, L) if lo[i] == hi[i - 1])
    f[pre + "lo>hi1"] = sum(1 for i in range(L) if lo[i] > hi[i + 1])
    f[pre + "lo<hi1-1"] = sum(1 for i in range(L) if lo[i] < hi[i + 1] - 1)
    f[pre + "hi1eqlo+1"] = sum(1 for i in range(L) if hi[i + 1] == lo[i] + 1)
    return f


def feats(short, long_):
    f = {}
    f.update(pathstats(short, "S."))
    f.update(pathstats(long_, "L."))
    f.update(crossstats(short, long_, "X."))
    return f


def build(n):
    G = [gog_heights(R) for R in W.gen_gog_w(n, 2)]
    M = [mo_heights(R) for R in W.gen_mo_w(n, 2)]
    FG = [feats(p, q) for p, q in G]
    FM = [feats(b, a) for b, a in M]
    names = sorted(FG[0].keys())
    AG = np.array([[f[k] for k in names] for f in FG], dtype=np.int64)
    AM = np.array([[f[k] for k in names] for f in FM], dtype=np.int64)
    return names, AG, AM, G, M


def key(A, cols):
    if not cols:
        return np.zeros(A.shape[0], dtype=np.int64)
    sub = A[:, cols] + 1
    k = np.zeros(A.shape[0], dtype=np.int64)
    for c in range(sub.shape[1]):
        k = k * 97 + sub[:, c]
    return k


def same(AG, AM, cg, cm):
    kg = np.sort(key(AG, cg))
    km = np.sort(key(AM, cm))
    return np.array_equal(kg, km)


def classes(AG, cg):
    _, cnt = np.unique(key(AG, cg), return_counts=True)
    return len(cnt), int(cnt.max()), float(cnt.mean())


def main():
    nmin, nmax = int(sys.argv[1]), int(sys.argv[2])
    data = {n: build(n) for n in range(nmin, nmax + 1)}
    names = data[nmin][0]
    ix = {k: i for i, k in enumerate(names)}
    # base: (s,t) = Gog (S.ret, L.fph) ; Mo (S.fph, L.ret)
    base = [("S.ret", "S.fph"), ("L.fph", "L.ret")]
    while True:
        cands = []
        for u in names:
            for v in names:
                if (u, v) in base:
                    continue
                ok = True
                for n in range(nmin, nmax + 1):
                    _, AG, AM, _, _ = data[n]
                    cg = [ix[x] for x, y in base] + [ix[u]]
                    cm = [ix[y] for x, y in base] + [ix[v]]
                    if not same(AG, AM, cg, cm):
                        ok = False
                        break
                if ok:
                    _, AG, AM, _, _ = data[nmax]
                    cg = [ix[x] for x, y in base] + [ix[u]]
                    nc, mx, mean = classes(AG, cg)
                    if nc > classes(AG, [ix[x] for x, y in base])[0]:
                        cands.append((mx, -nc, u, v))
        cands.sort()
        print("base", base, "->", classes(data[nmax][1], [ix[x] for x, y in base]), flush=True)
        print("  improving candidates (maxclass, -#classes, u, v):", cands[:25], flush=True)
        if not cands:
            break
        base.append((cands[0][2], cands[0][3]))


if __name__ == "__main__":
    main()

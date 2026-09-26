#!/usr/bin/env python3
"""Correlation between the Magog fibre size f_M(m) (# third rows) and the Gog fibre size
f_G(Phi_n(m)) (# third columns) under Bettinelli's Phi_n, over all m in Magog(n,2).
  nice -n 5 python3 src/p06/explore/bettinelli_fibre_corr.py [NMAX=9]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *


def ranks(v):
    N = len(v); idx = sorted(range(N), key=lambda i: v[i]); r = [0.0] * N; i = 0
    while i < N:
        j = i
        while j + 1 < N and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for t in range(i, j + 1):
            r[idx[t]] = (i + j) / 2
        i = j + 1
    return r


def corr(a, b):
    N = len(a); ma = sum(a) / N; mb = sum(b) / N
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return cov / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
for n in range(4, nmax + 1):
    M = list(gen_magog(n, 2))
    a = [fM_last(c, n, 3) for c in M]
    b = [fG_last(bett_phi(c, n), n, 3) for c in M]
    print(n, 'pearson', round(corr(a, b), 4), 'spearman', round(corr(ranks(a), ranks(b)), 4), flush=True)

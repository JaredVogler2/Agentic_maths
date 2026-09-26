#!/usr/bin/env python3
"""Line structure of Bettinelli's Phi_n on (n,2), against the (n,1) level.

For every m in Magog(n,2) with g = Phi_n(m), record the Magog lines a = c_1 (row 1), b = c_2
(row 2), the S-conjugated (GOGAm) restriction piM_S(m) in Magog(n,1), and the Gog lines
x = column 1, y = column 2.  Prints, for each ordered pair (u -> v), whether v is a function of
u, the number of distinct u and of distinct (u,v), and whether (u,v) determines the object
(transversality: every u-class meets every v-class at most once).

  nice -n 5 python3 src/p06/explore/bettinelli_lines.py [NMAX=8]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *

nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
for n in range(3, nmax + 1):
    M = list(gen_magog(n, 2))
    G = [bett_phi(c, n) for c in M]
    L = {
        'a=Magog row1': [c[0] for c in M],
        'b=Magog row2': [c[1] for c in M],
        'S=GOGAm restr.': [piM_S(c, n, 2) for c in M],
        'x=Gog col1': [tuple(r[0] for r in g) for g in G],
        'y=Gog col2': [tuple(r[1] for r in g[:-1]) for g in G],
    }
    N = len(M)
    print(f'n={n}  #(n,2)={N}')
    for u in ('a=Magog row1', 'b=Magog row2', 'S=GOGAm restr.'):
        for v in ('x=Gog col1', 'y=Gog col2'):
            for (p, q) in ((u, v), (v, u)):
                pairs = set(zip(L[p], L[q]))
                nu = len(set(L[p]))
                print(f'   {q:15s} | {p:15s}: #u={nu:6d} #(u,v)={len(pairs):7d} '
                      f'function={len(pairs) == nu}  transversal={len(pairs) == N}')

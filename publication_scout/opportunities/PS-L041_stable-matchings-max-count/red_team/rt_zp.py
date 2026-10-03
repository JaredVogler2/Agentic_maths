#!/usr/bin/env python3
"""Spot-check of F05 (Z_p-invariant profiles have at most p stable matchings) for p=3,5.
Z_p acts by m->m+g, w->w+g (mod p); invariance means list of man m is man 0's list shifted
by m, and likewise for women. All p!*p! such profiles are enumerated."""
import itertools, sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_count import count_stable
for p in (3, 5):
    hist = Counter(); tot = 0
    for a in itertools.permutations(range(p)):
        for b in itertools.permutations(range(p)):
            men = [[(x + m) % p for x in a] for m in range(p)]
            wom = [[(x + w) % p for x in b] for w in range(p)]
            mr = [[0]*p for _ in range(p)]; wr = [[0]*p for _ in range(p)]
            for m in range(p):
                for k, w in enumerate(men[m]): mr[m][w] = k
            for w in range(p):
                for k, m in enumerate(wom[w]): wr[w][m] = k
            hist[count_stable(p, mr, wr)[0]] += 1; tot += 1
    print('p=%d profiles=%d max=%d hist=%s' % (p, tot, max(hist), dict(sorted(hist.items()))))

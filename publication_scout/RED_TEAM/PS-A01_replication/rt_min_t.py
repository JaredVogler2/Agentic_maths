#!/usr/bin/env python3
"""Smallest t occurring in ANY violation of (2.34) (reading n >= 2i), for k = 3..12 and n <= NMAX.
Relevant to the interpretation risk 'what if the original conjecture was meant only for small t'."""
import sys
from rt_bi import N_table
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 1200
for k in range(3, 13):
    N = N_table(k, NMAX + 2)
    tmin = None; where = None
    for n in range(4 * k + 4, NMAX + 1):
        h = n // 2
        P = [None] + [N[i - 1] * N[n - i] for i in range(1, h + 1)]
        # suffix minima
        suf = [None] * (h + 2); cur = None
        for i in range(h, 0, -1):
            cur = P[i] if cur is None or P[i] < cur else cur
            suf[i] = cur
        t = 2
        while t * k + 2 <= h and (tmin is None or t < tmin):
            j = t * k + 1
            if suf[j + 1] <= P[j]:
                tmin, where = t, n
                break
            t += 1
    print(f"k={k}: smallest t in any violation for n <= {NMAX}: {tmin} (first seen at n={where})", flush=True)

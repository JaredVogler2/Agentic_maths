#!/usr/bin/env python3
"""Extended hole scan for selected k (floor reading): list n in (n_min, n_min+extra] with NO violation of (2.34)."""
import sys
from rt_bi import N_table, has_violation_fast
extra = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
for k in [int(x) for x in sys.argv[2:]] or [13, 20, 30, 40]:
    N = N_table(k, 20000)
    n = 1
    while not has_violation_fast(n, k, N):
        n += 1
    nmin = n
    holes = [m for m in range(nmin + 1, nmin + extra + 1) if not has_violation_fast(m, k, N)]
    print(f"k={k}: n_min={nmin}; non-failing n in (n_min, n_min+{extra}]: {holes}", flush=True)

#!/usr/bin/env python3
"""LP threshold: the least n at which the LP relaxation of "IRDCS of [1,n] with all moduli >= M" is feasible
(GLOP, floating point; exploratory).  Usage: lp_threshold.py M [M ...]"""
import math, sys
from least_length import lp_feasible
LAM = (2 * math.sqrt(10) - 4) / 9
for M in map(int, sys.argv[1:]):
    lo = max(2, math.ceil((M - 2.16) / LAM - 1)) - 1     # Theorem LB: infeasible (no IRDCS) below lo+1
    hi = 4 * M - 3
    assert lp_feasible(hi, M)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if lp_feasible(mid, M): hi = mid
        else: lo = mid
    print(M, "LP threshold", hi, "4M-threshold", 4 * M - hi, "ratio", round(hi / M, 4), flush=True)

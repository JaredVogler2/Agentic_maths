#!/usr/bin/env python3
"""Calibration: exhaustive max over all order-3 instances (men's lists fixed WLOG up to
relabelling is NOT assumed; we enumerate all 6^6 profiles). Expected M(3)=3 (A357269)."""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_count import lists_to_ranks, count_stable
perms = list(itertools.permutations([1,2,3]))
best = 0; cnt = 0
for men in itertools.product(perms, repeat=3):
    for wom in itertools.product(perms, repeat=3):
        mr, wr = lists_to_ranks(3, men, wom); cnt += 1
        best = max(best, count_stable(3, mr, wr)[0])
print('order 3: profiles checked', cnt, 'max stable', best)
assert cnt == 6**6 and best == 3

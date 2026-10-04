#!/usr/bin/env python3
"""Re-evaluate the final instances printed in work/A1_soft_annealing/runs/*.out with the red-team numpy verifier."""
import glob, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_verify import solve
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work', 'A1_soft_annealing', 'runs')
for f in sorted(glob.glob(os.path.join(base, '*.out'))):
    L = open(f).read().split('\n')
    hdr = L[0]; kind = 'chores' if 'chores' in hdr else 'goods'
    V = [[int(x) for x in l.split()] for l in L[1:4]]
    mms, best, w = solve(V, kind)
    print(os.path.basename(f), hdr.split('best=')[1], '| red-team:', mms, best)

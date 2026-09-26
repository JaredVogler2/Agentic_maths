#!/usr/bin/env python3
"""R2 (resumed run): re-test at n = 5, 6, 7 all 11 single-pair scan-statistic coincidences that
scanstats.py found for k = 3 at n = 5, 6 (the original run re-tested only the first one).
Output: results/P06/synth/r2/scanstats_single_recheck_n5-7.log
(n, Magog stat, Gog stat, shift, EQUAL/DIFF, mass of the most frequent value, first values).
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f1, scanstats as S
pairs = [((1,2,1,2,'gt','first'),(2,1,2,3,'gt','first'),0),
((1,2,1,2,'gt','first'),(2,1,2,3,'le','last'),-1),
((1,2,1,2,'gt','first'),(2,1,2,3,'le','count'),0),
((1,2,1,2,'gt','last'),(2,1,2,3,'gt','last'),0),
((1,2,1,2,'gt','count'),(2,1,2,3,'gt','count'),0),
((1,2,1,2,'le','last'),(2,1,2,3,'gt','first'),1),
((1,2,1,2,'le','last'),(2,1,2,3,'le','last'),0),
((1,2,1,2,'le','last'),(2,1,2,3,'le','count'),1),
((1,2,1,2,'le','count'),(2,1,2,3,'gt','first'),0),
((1,2,1,2,'le','count'),(2,1,2,3,'le','last'),-1),
((1,2,1,2,'le','count'),(2,1,2,3,'le','count'),0)]
for n in (5,6,7):
    M = list(f1.gen_f1(n,3,'M')); G = list(f1.gen_f1(n,3,'G'))
    for sm, sg, sh in pairs:
        dm = Counter(S.eval_stat(R, sm)+sh for R in M); dg = Counter(S.eval_stat(R, sg) for R in G)
        top = max(dm.values())/len(M)
        print(n, sm, sg, sh, "EQUAL" if dm==dg else "DIFF", "mode-mass %.3f"%top, sorted(dm.items())[:4], sorted(dg.items())[:4])

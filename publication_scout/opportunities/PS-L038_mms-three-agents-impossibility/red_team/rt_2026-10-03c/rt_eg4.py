#!/usr/bin/env python3
"""Red-team check of Ezra-Garbuz arXiv:2609.15085v1 4-agent 11-item instances (tables transcribed from the PDF,
Sec. 3 and Sec. 5: two agents of each of two types). Vectorised numpy over all 4^11 assignments."""
import numpy as np
from fractions import Fraction
def run(V, kind, n=4):
    V = np.array(V, dtype=np.int32); m = V.shape[1]
    idx = np.arange(n**m, dtype=np.int64)
    A = np.stack([(idx // n**j) % n for j in range(m)], axis=1).astype(np.int8)
    mms = []
    for i in range(n):
        S = np.stack([((A == b) * V[i]).sum(axis=1) for b in range(n)], axis=1)
        mms.append(int(S.min(axis=1).max()) if kind == 'goods' else int(S.max(axis=1).min()))
    own = np.stack([((A == i) * V[i]).sum(axis=1) for i in range(n)], axis=1)
    L = int(np.lcm.reduce(mms)); sc = own * np.array([L // x for x in mms])
    agg = sc.min(axis=1) if kind == 'goods' else sc.max(axis=1)
    best = Fraction(int(agg.max() if kind == 'goods' else agg.min()), L)
    return mms, best
v1 = [1,17,3,10,1,10,7,7,7,3,18]; v2 = [1,14,5,10,1,9,6,7,7,5,19]
c1 = [19,40,31,37,16,37,25,40,25,31,59]; c2 = [21,45,27,39,15,39,24,45,24,27,54]
print("EG goods :", run([v1, v1, v2, v2], 'goods'), "claimed 20/21")
print("EG chores:", run([c1, c1, c2, c2], 'chores'), "claimed 31/30")

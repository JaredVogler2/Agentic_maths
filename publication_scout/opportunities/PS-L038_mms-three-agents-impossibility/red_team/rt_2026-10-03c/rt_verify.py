#!/usr/bin/env python3
"""Red-team independent verifier (numpy vectorised, base-3 digit table; no import of project code).
Values transcribed directly from FST arXiv:2104.04977v2 pdftotext (Sec. 2 and Sec. 6), not from instances_fst.json.
best ratio computed exactly: for goods max_A min_i v_i(A_i)/MMS_i by comparing fractions via integer cross-multiplication
over the full set of 3^m allocations; MMS via the same table (partition = allocation with all bundles to one agent)."""
import numpy as np, itertools, sys
from fractions import Fraction
GOODS = [[1,16,23,26,4,10,12,19,9],[1,16,22,26,4,9,13,20,9],[1,15,23,25,4,10,13,20,9]]
CHORES= [[6,15,22,26,10,7,12,19,12],[6,15,23,26,10,8,11,18,12],[6,16,22,27,10,7,11,18,12]]
def table(m, n=3):
    idx = np.arange(n**m)
    return np.stack([(idx // n**j) % n for j in range(m)], axis=1)  # shape (n^m, m), item j -> bundle
T = {}
def solve(V, kind):
    V = np.array(V, dtype=np.int64); n, m = V.shape
    if m not in T: T[m] = table(m, n)
    A = T[m]
    onehot = np.stack([(A == b) for b in range(n)], axis=2).astype(np.int64)  # (N,m,n)
    # S[a, i, b] = value of bundle b under agent i in assignment a
    S = np.einsum('amb,im->aib', onehot, V)
    if kind == 'goods': mms = S.min(axis=2).max(axis=0)
    else: mms = S.max(axis=2).min(axis=0)
    own = np.stack([S[:, i, i] for i in range(n)], axis=1)  # agent i gets bundle i
    L = int(np.lcm.reduce(mms))
    scaled = own * (L // mms)   # ratio_i * L, integer
    agg = scaled.min(axis=1) if kind == 'goods' else scaled.max(axis=1)
    k = int(agg.argmax() if kind == 'goods' else agg.argmin())
    best = Fraction(int(agg[k]), L)
    return [int(x) for x in mms], best, tuple(int(x) for x in A[k])
if __name__ == '__main__':
    for nm, V, kind in [('goods', GOODS, 'goods'), ('chores', CHORES, 'chores')]:
        mms, best, w = solve(V, kind)
        print(f"FST {nm}: MMS={mms} best={best} witness={w}")
        # exhaustive single-entry mutation scan: all 3*9*4 = 108 (+-1,+-2) mutations
        res = {}
        for i, j, d in itertools.product(range(3), range(9), [-2, -1, 1, 2]):
            W = [r[:] for r in V]; W[i][j] = max(0, W[i][j] + d)
            mm, b, _ = solve(W, kind)
            res[(i, j, d)] = (mm, b)
        vals = [b for (_, b) in res.values()]
        neg = [(k, v) for k, v in res.items() if v[1] != 1]
        print(f"  mutations: {len(res)}; ratio==1 for {sum(1 for b in vals if b==1)}; non-MMS (negative) for {len(neg)}")
        for k, v in neg: print("   NEG", k, v)
    # wrong-claim sanity: a verifier fed a perturbed claim must disagree (trivial) -> not counted as a control

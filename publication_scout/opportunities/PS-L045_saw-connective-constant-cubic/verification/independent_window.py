#!/usr/bin/env python3
"""Independent second implementation (PS-L045): walks on Z^d with no loop of length <= k, i.e. w_i != w_j whenever
0 < j-i <= k.  Algorithm deliberately different from work/A1_pt_automaton/build.cpp: NO trimming, NO symmetry
reduction; the state is the full window of the last min(n,k) vertices (as absolute offsets relative to the current
endpoint); a step is allowed iff the new endpoint is not in the window.  Counts f_k(n) by dynamic programming over
windows (exact Python ints) and the growth rate by power iteration on the window graph (float, for comparison only).
usage: independent_window.py d k nmax
"""
import sys
from collections import defaultdict
d, k, nmax = map(int, sys.argv[1:4])
dirs = []
for a in range(d):
    for s in (1, -1):
        v = [0] * d; v[a] = s; dirs.append(tuple(v))
def step(win, e):
    # win: tuple of vertices (offsets relative to current endpoint, current endpoint excluded), oldest first
    if e in win or all(x == 0 for x in e):
        pass
    # new endpoint is e (relative to old endpoint); old endpoint is (0,..,0)
    if e in win:
        return None
    full = win + (tuple([0] * d),)          # old window plus old endpoint
    full = full[-k:]                        # keep last k vertices (positions n-k+1..n) ; new endpoint is n+1
    return tuple(tuple(p[i] - e[i] for i in range(d)) for p in full)
cnt = {(): 1}
counts = [1]
graph = {}
for n in range(1, nmax + 1):
    new = defaultdict(int)
    for w, c in cnt.items():
        for e in dirs:
            t = step(w, e)
            if t is not None:
                new[t] += c
    cnt = new
    counts.append(sum(cnt.values()))
print("d", d, "k", k, "counts", counts)
# growth rate on the window graph of full windows (length k): power iteration
states = list(cnt.keys())  # windows of length k reachable (all full after n>=k)
index = {s: i for i, s in enumerate(states)}
succ = []
for s in states:
    row = []
    for e in dirs:
        t = step(s, e)
        if t is not None:
            if t not in index:
                index[t] = len(states); states.append(t)
            row.append(index[t])
    succ.append(row)
i = len(succ)
while i < len(states):
    s = states[i]; row = []
    for e in dirs:
        t = step(s, e)
        if t is not None:
            if t not in index:
                index[t] = len(states); states.append(t)
            row.append(index[t])
    succ.append(row); i += 1
import numpy as np
N = len(states)
src = np.array([i for i, r in enumerate(succ) for _ in r]); dst = np.array([j for r in succ for j in r])
v = np.ones(N); lam = 0
for it in range(20000):
    w = np.bincount(src, weights=v[dst], minlength=N)
    lam_new = w.max() / v.max()
    v = v / v.max() + w / w.max()
    v /= v.max()
    if it > 50 and abs(lam_new - lam) < 1e-13: break
    lam = lam_new
print(f"window_states={N} rho_float={lam_new:.12f} iterations={it}")

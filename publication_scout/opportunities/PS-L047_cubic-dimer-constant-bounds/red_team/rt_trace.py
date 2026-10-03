#!/usr/bin/env python3
"""Red-team check: tr B~(a,b)^L == #perfect matchings of the 3D torus multigraph T(a)xT(b)xT(L)
(periodic dimer covers of Z^3; for period 2 the +e and -e bonds are distinct edges), counted by an
independent memoised DFS (lowest uncovered vertex first, edge multiplicities). B~ is formed explicitly from
rt_beta.make_matvec in exact integer arithmetic (object dtype). Negative control: simple-graph convention."""
import numpy as np, itertools, sys
from functools import lru_cache
sys.path.insert(0, '.')
from rt_beta import make_matvec, torus_edges

def pm_torus3(dims, simple=False):
    a, b, c = dims; idx = lambda i, j, k: (i * b + j) * c + k; n = a * b * c
    E = {}
    for i in range(a):
        for j in range(b):
            for k in range(c):
                for (di, dj, dk), m in (((1, 0, 0), a), ((0, 1, 0), b), ((0, 0, 1), c)):
                    if m < 2: continue
                    u, v = idx(i, j, k), idx((i + di) % a, (j + dj) % b, (k + dk) % c)
                    key = (min(u, v), max(u, v)); E[key] = E.get(key, 0) + 1
    if simple: E = {k: 1 for k in E}
    adj = [[] for _ in range(n)]
    for (u, v), mult in E.items(): adj[u].append((v, mult)); adj[v].append((u, mult))
    @lru_cache(None)
    def f(mask):
        if mask == (1 << n) - 1: return 1
        u = (~mask & -~mask).bit_length() - 1
        u = 0
        while mask >> u & 1: u += 1
        return sum(mult * f(mask | 1 << u | 1 << v) for v, mult in adj[u] if not mask >> v & 1)
    return f(0)

def Bmat(a, b, simple=False):
    n = a * b; N = 2 ** n; mv, _ = make_matvec(n, torus_edges(a, b), simple)
    M = np.zeros((N, N), dtype=object)
    for t in range(N):
        e = np.zeros(N); e[t] = 1; M[:, t] = [int(round(v)) for v in mv(e)]   # entries are small integers (< 2^53)
    return M

ok = True
for (a, b) in [(2, 2), (2, 3), (3, 3), (2, 4)]:
    M = Bmat(a, b); assert (M == M.T).all()
    P = np.identity(M.shape[0], dtype=object)
    for L in range(1, 6):
        P = P.dot(M)
        if a * b * L > 36: break
        tr = sum(P[i, i] for i in range(P.shape[0])); pm = pm_torus3((a, b, L))
        flag = tr == pm; ok &= flag
        print(f"tr B~({a},{b})^{L} = {tr}   #PM T({a},{b},{L}) = {pm}   {'OK' if flag else 'FAIL'}", flush=True)
# negative control: the simple-edge convention must break the identity
Ms = Bmat(2, 2, simple=True); tr = sum((Ms.dot(Ms))[i, i] for i in range(16)); pm = pm_torus3((2, 2, 2))
print(f"NEG simple-edge: tr B_simple(2,2)^2 = {tr} vs #PM T(2,2,2) = {pm} -> {'rejected (good)' if tr != pm else 'NOT rejected'}")
ok &= tr != pm
print("ALL TRACE CHECKS PASSED" if ok else "TRACE CHECK FAILURE")

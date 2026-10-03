#!/usr/bin/env python3
"""Build numerical start solutions (all 20) at the MNMH Table I parameters (P=0) from exact multiplication matrices."""
import sys, os, json, random
import numpy as np, sympy as sp
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'verification'))
import exact_count as ec

b0, P = ec.mnmh_table1()
mp = {1: 4, 2: 1, 3: 2, 4: 3}
b = {}
for (i, k), v in b0.items():
    a, c = mp[i], mp[k]; b[(min(a, c), max(a, c))] = v
X = ec.X
G = sp.groebner(ec.system(b, P), *X, order='grevlex', domain='QQ')
lead = [sp.Poly(g, *X).monoms(order='grevlex')[0] for g in G.exprs]
div = lambda m: any(all(m[j] >= l[j] for j in range(6)) for l in lead)
std = []; fr = [(0,)*6]; seen = set(fr)
while fr:
    m = fr.pop()
    if div(m): continue
    std.append(m)
    for j in range(6):
        mm = tuple(m[t] + (j == t) for t in range(6))
        if mm not in seen: seen.add(mm); fr.append(mm)
D = len(std); idx = {m: i for i, m in enumerate(std)}
def mult(f):
    M = np.zeros((D, D))
    for j, m in enumerate(std):
        mono = sp.Mul(*[v**e for v, e in zip(X, m)])
        r = G.reduce(sp.expand(f*mono))[1]
        for mon, c in sp.Poly(r, *X, domain='QQ').terms():
            M[idx[mon], j] = float(c)
    return M
Ms = [mult(v) for v in X]
rng = np.random.default_rng(0)
cu = rng.normal(size=6)
Mu = sum(c*M for c, M in zip(cu, Ms))
w, V = np.linalg.eig(Mu.T)
sols = []
for k in range(D):
    vv = V[:, k]; r = np.argmax(np.abs(vv))
    sols.append([ (vv @ Ms[j])[r] / vv[r] for j in range(6)])
Z = np.array(sols)
sys.path.insert(0, os.path.dirname(__file__))
import homotopy as h
p0 = np.array([float(b[pq]) for pq in h.PAIRS] + [0, 0, 0], dtype=complex)
Z = h.newton(Z, p0, 5)
F, _, _ = h.F_and_J(Z, p0)
print('D', D, 'max residual', np.abs(F).max(), 'nreal', h.count_real(Z)[0])
json.dump({'p0': [[v.real, v.imag] for v in p0], 'Z0': [[[c.real, c.imag] for c in row] for row in Z]},
          open(os.path.join(os.path.dirname(__file__), 'start_solutions.json'), 'w'))

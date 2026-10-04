#!/usr/bin/env python3
"""Red team: complex multistart Newton (angles, complex theta) for F08 N=17; numerical (not certified) evidence that
the 2 remaining of D=20 solutions are non-real."""
import random, json, sys
from mpmath import mp, mpc, mpf
sys.argv = [sys.argv[0], 'N=17']
mp.dps = 30
N = 17; beta = dict(zip(['12','13','14','23','24','34'], [-7,7,-8,7,-7,8]))
b = {k: N**3+N*v for k,v in beta.items()}; P = [6,9,-27]
B = lambda i,k: b[f'{min(i,k)}{max(i,k)}']
def F(t):
    t = list(t)+[0]
    return [sum(B(i+1,k+1)*mp.sin(t[i]-t[k]) for k in range(4) if k!=i) - P[i] for i in range(3)]
def J(t):
    t = list(t)+[0]; M = mp.zeros(3,3)
    for i in range(3):
        for k in range(4):
            if k==i: continue
            w = B(i+1,k+1)*mp.cos(t[i]-t[k]); M[i,i] += w
            if k<3: M[i,k] -= w
    return M
random.seed(1); roots = []
for _ in range(800):
    x = [mpc(random.uniform(-3.2,3.2), random.uniform(-1.5,1.5)) for _ in range(3)]
    ok = False
    for it in range(60):
        try: dx = mp.lu_solve(J(x), mp.matrix(F(x)))
        except ZeroDivisionError: break
        x = [x[j]-dx[j] for j in range(3)]
        if mp.norm(dx) < 1e-22: ok = True; break
    if not ok or max(abs(v.imag) for v in x) > 20: continue
    p = [(mp.cos(v), mp.sin(v)) for v in x]   # (c,s) point: identifies theta mod 2pi
    if all(max(abs(p[j][0]-q[j][0])+abs(p[j][1]-q[j][1]) for j in range(3)) > 1e-12 for q in roots): roots.append(p)
nonreal = [r for r in roots if max(abs(c.imag)+abs(s.imag) for c,s in r) > 1e-15]
print(json.dumps({'N':17,'distinct_points':len(roots),'nonreal':len(nonreal)}))

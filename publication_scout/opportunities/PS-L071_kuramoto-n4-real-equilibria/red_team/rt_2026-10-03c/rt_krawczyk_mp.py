#!/usr/bin/env python3
"""Red team 2026-10-03c: lower bound. Fresh implementation (no project code): random multistart Newton in angle
variables at 60 digits, then interval Krawczyk test with mpmath.iv for each root (existence + uniqueness in its
box), and pairwise disjointness of the boxes mod 2*pi. Each certified box => one real, nondegenerate equilibrium."""
import json, sys, random
from fractions import Fraction
import mpmath
from mpmath import mp, iv, mpf

mp.dps = 60; iv.dps = 60
def load(arg):
    if arg.startswith('N='):
        N = int(arg[2:]); beta = dict(zip(['12','13','14','23','24','34'], [-7,7,-8,7,-7,8]))
        return {k: Fraction(N**3+N*v) for k,v in beta.items()}, [Fraction(6),Fraction(9),Fraction(-27)]
    d = json.load(open(arg)); return {k: Fraction(v) for k,v in d['b'].items()}, [Fraction(x) for x in d['P']]
arg = sys.argv[1]; b, P = load(arg)
def B(i,k): return b[f'{min(i,k)}{max(i,k)}']
def F(th, M):  # th[0..2] = theta1..3, theta4=0; M = mp or iv
    t = list(th) + [M.mpf(0)]
    out = []
    for i in range(3):
        s = -M.mpf(P[i].numerator)/P[i].denominator
        for k in range(4):
            if k != i:
                bb = B(i+1,k+1); s += M.mpf(bb.numerator)/bb.denominator * M.sin(t[i]-t[k])
        out.append(s)
    return out
def J(th, M):
    t = list(th) + [M.mpf(0)]
    Jm = [[M.mpf(0)]*3 for _ in range(3)]
    for i in range(3):
        for k in range(4):
            if k == i: continue
            bb = B(i+1,k+1); w = M.mpf(bb.numerator)/bb.denominator * M.cos(t[i]-t[k])
            Jm[i][i] += w
            if k < 3: Jm[i][k] -= w
    return Jm
def newton(x):
    for _ in range(80):
        f = mp.matrix(F(x, mp)); Jm = mp.matrix(J(x, mp))
        try: dx = mp.lu_solve(Jm, f)
        except ZeroDivisionError: return None
        x = [x[j]-dx[j] for j in range(3)]
        if mp.norm(dx) < mpf(10)**(-(mp.dps-8)): return [((xx+mp.pi) % (2*mp.pi)) - mp.pi for xx in x]
    return None
random.seed(20261003)
roots = []
mp.dps = 20
for trial in range(int(sys.argv[2]) if len(sys.argv) > 2 else 3000):
    x0 = [mpf(random.uniform(-3.14159, 3.14159)) for _ in range(3)]
    r = newton(x0)
    if r is None: continue
    if all(max(abs(r[j]-q[j]) for j in range(3)) > 1e-12 for q in roots): roots.append(r)
mp.dps = 60
roots = [newton(r) for r in roots]
roots = [r for r in roots if r is not None]
uniq = []
for r in roots:
    if all(max(abs(r[j]-q[j]) for j in range(3)) > mpf(10)**-30 for q in uniq): uniq.append(r)
# Krawczyk
cert = []
for r in uniq:
    Jm = mp.matrix(J(r, mp)); Y = mp.inverse(Jm)
    smin = min(mp.svd_r(Jm, compute_uv=False))
    rad = mpf(10)**-25
    X = [iv.mpf([r[j]-rad, r[j]+rad]) for j in range(3)]
    xt = [iv.mpf(r[j]) for j in range(3)]
    fx = F(xt, iv); JX = J(X, iv)
    Yi = [[iv.mpf(Y[i,j]) for j in range(3)] for i in range(3)]
    K = []
    for i in range(3):
        v = xt[i] - sum(Yi[i][j]*fx[j] for j in range(3))
        for j in range(3):
            m = (iv.mpf(1) if i==j else iv.mpf(0)) - sum(Yi[i][l]*JX[l][j] for l in range(3))
            v += m*(X[j]-xt[j])
        K.append(v)
    ok = all(K[j].a > X[j].a and K[j].b < X[j].b for j in range(3))
    cert.append((ok, r, float(smin)))
# disjointness mod 2pi: centres differ by >> 2*rad in some coordinate (taken mod 2pi)
def d(a, c): 
    x = abs(a-c) % (2*mp.pi); return min(x, 2*mp.pi-x)
disj = all(max(d(cert[i][1][j], cert[k][1][j]) for j in range(3)) > mpf(10)**-20 for i in range(len(cert)) for k in range(i))
print(json.dumps({'input': arg, 'distinct_real_roots_found': len(uniq), 'krawczyk_certified': sum(c[0] for c in cert),
  'boxes_disjoint': disj, 'min_jac_sv': min(c[2] for c in cert) if cert else None,
  'roots_deg': [[round(float(x)*180/3.141592653589793, 4) for x in c[1]] for c in cert]}))

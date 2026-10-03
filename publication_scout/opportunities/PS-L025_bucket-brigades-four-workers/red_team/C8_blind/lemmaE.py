"""Symbolic checks of the expansion lemma (all eigenvalues |lam|>1) for the four n=4 rotation classes."""
import sympy as sp
from faces import composite, reduced, classes
r1, r2, r3 = sp.symbols('r1 r2 r3', positive=True); lam, mu = sp.symbols('lam mu')
cps = {}
for name, Z0 in classes.items():
    M, p, seq = composite(Z0)
    cps[name] = sp.expand(reduced(M, Z0).charpoly(lam).as_expr())
print(cps)
# empty: lam^3 + r3 lam^2 + r2 lam + r1 ; Enestrom-Kakeya identity on reciprocal q(mu)=1+r3 mu+r2 mu^2+r1 mu^3
q = 1 + r3*mu + r2*mu**2 + r1*mu**3
assert sp.expand(cps['empty'] - (lam**3 + r3*lam**2 + r2*lam + r1)) == 0
assert sp.expand((1-mu)*q - (1 + (r3-1)*mu + (r2-r3)*mu**2 + (r1-r2)*mu**3 - r1*mu**4)) == 0
# one-zero: lam^2 - b lam + P
P = r1**2*r2; b = 2*r1*r3 + r2**2 - r2*r3**2
assert sp.expand(cps['one'] - (lam**2 - b*lam + P)) == 0
assert sp.expand((1 + P - b) - ((r2-1)*(2*r1*r3 - r2 - 1) + r2*(r1-r3)**2)) == 0
assert sp.expand((1 + P + b) - (1 + 2*r1*r3 + r2**2 + r2*(r1**2 - r3**2))) == 0
assert sp.expand(cps['adjacent'] - (lam - r1*r3)) == 0
assert sp.expand(cps['opposite'] - (lam + r2)) == 0
print('all symbolic identities OK')
# random numeric spot check of root moduli (floats; EXPERIMENTAL only, the proof is the identities above)
import random, cmath
def roots(co):  # Durand-Kerner, monic normalise
    co = [c/co[0] for c in co]; m = len(co)-1
    if m == 1: return [-co[1]]
    z = [(0.4+0.9j)**k for k in range(m)]
    for _ in range(500):
        z = [zi - sum(c*zi**(m-j) for j, c in enumerate(co)) / 
             __import__('functools').reduce(lambda a, b: a*b, [zi-zj for zj in z if zj is not zi], 1) for zi in z]
    return z
random.seed(1)
mn = 10
f = {k: sp.lambdify((r1, r2, r3), sp.Poly(cp, lam).all_coeffs()) for k, cp in cps.items()}
for _ in range(5000):
    a = sorted([1 + random.random()**3 * 20 for _ in range(3)], reverse=True)
    for k, fn in f.items():
        co = [float(c) for c in fn(*a)]
        mn = min(mn, min(abs(z) for z in roots(co)))
print('min |eigenvalue| over 5000 random float speed triples (r1>r2>r3>1):', mn)

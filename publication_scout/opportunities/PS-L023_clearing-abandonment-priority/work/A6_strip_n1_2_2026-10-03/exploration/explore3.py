import sympy as sp, itertools
from derive import B_affine, Lseq, a, b, n, X
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2)
c0 = b/a; c1 = (b+1)/(a+1)
m = n-1
lam = m*(Dm + c0)/(b+m)
F = b*(a-b)/a
D1 = (a-b)/(a*(a+1))
Dstar = F/(a*(m+b-1)+b)
H0 = sp.together(c0*L2 - R - S*lam); H1 = sp.together(c1*L2 - R - S*lam)
fs = {}
for nm, H in (('H0', H0), ('H1', H1)):
    for en, E in (('D1', D1), ('Dstar', Dstar)):
        fs[nm+'@'+en] = sp.lambdify((a, b, n), H.subs(Dm, E), 'mpmath')
import mpmath
mpmath.mp.dps = 40
vals = [mpmath.mpf(x) for x in ('0.01','0.05','0.2','0.5','0.9','1','1.5','2.5','3.7','7','20','100')]
ns = [2,3,4,5,8,13,30,100,1000,10**5]
fails = {k: [] for k in fs}
for av, bv in itertools.product(vals, vals):
    if av == bv or av-bv in (1,2): continue
    for nn in ns:
        for k, f in fs.items():
            if (av < bv) != k.startswith('H0'): continue
            v = f(av, bv, nn)
            if v < 0: fails[k].append((float(av), float(bv), nn, float(v)))
for k, v in fails.items(): print(k, len(v), v[:8])

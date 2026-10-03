import sympy as sp, itertools, random
from derive import B_affine, Lseq, a, b, n, X
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a; c1=(b+1)/(a+1)
kt = sp.numer(sp.together(S))
m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
lam = m*(Dm + c0)/(b+m)
H0 = sp.together(c0*L2 - R - S*lam); H1 = sp.together(c1*L2 - R - S*lam)
beta = sp.factor(sp.diff(H0, Dm))
sig0 = 2*b*(a-b)*(a**2*b + a**2*n + a**2 - a*b**2 - a*b*n - 2*a*b - a*n + a - 2*b - 2*n)
# sigma1 from explore4 recomputed
Zn, Zp = sp.symbols('Zn Zp')
def sigma(c):
    Lp = (Zp - R.subs(n, n-1) + c*L2)/S.subs(n, n-1)
    Lc = (n-1)/(n-1+a)*(Lp + b/(b+n-2))
    rhs = sp.together(R + S*Lc - c*L2)
    return sp.factor(rhs.subs(Zp, 0)*(n+a+1)*(n+b+1)*kt.subs(n, n-1))
sig1 = sigma(c1)
f = {k: sp.lambdify((a,b,n), e) for k, e in dict(kt=kt, beta=beta, sig0=sig0, sig1=sig1,
      H0s=H0.subs(Dm, Dstar), H1s=H1.subs(Dm, Dstar)).items()}
from fractions import Fraction as Fr
random.seed(3)
stats = dict(aff=0, step=0, both=0, none=0, affneg=0)
nonelist=[]
pairs=[]
for _ in range(400):
    av = Fr(random.randint(1,300), random.randint(1,60)); bv = Fr(random.randint(1,300), random.randint(1,60))
    if av == bv or av-bv in (1,2): continue
    pairs.append((av,bv))
for d in (Fr(1,1000), Fr(-1,1000)):
    for bv in (Fr(1,10), Fr(1), Fr(5)):
        pairs += [(bv+1+d, bv), (bv+2+d, bv)]
for av, bv in pairs:
    up = av < bv
    for nn in list(range(2, 60)) + [100, 300, 1000]:
        k0, k1 = f['kt'](av,bv,nn-1), f['kt'](av,bv,nn)
        s = f['sig0'](av,bv,nn) if up else f['sig1'](av,bv,nn)
        step = (k0 != 0) and k0*k1 >= 0 and s*k0 <= 0
        be = f['beta'](av,bv,nn)
        affok = (be <= 0) if up else (be >= 0)
        Hs = f['H0s'](av,bv,nn) if up else f['H1s'](av,bv,nn)
        aff = affok and Hs >= 0
        if affok and Hs < 0: stats['affneg'] += 1
        if aff and step: stats['both'] += 1
        elif aff: stats['aff'] += 1
        elif step: stats['step'] += 1
        else:
            stats['none'] += 1; nonelist.append((float(av), float(bv), nn))
print(len(pairs), stats); print(nonelist[:20])
print('diagnose')
for (x,y,nn) in nonelist:
    av=Fr(x).limit_denominator(1000); bv=Fr(y).limit_denominator(1000)
    print((av,bv,nn), 'a-b=%.3f'%float(av-bv), 'k(n-1)=%.3g k(n)=%.3g sig1=%.3g beta=%.3g H1s=%.3g'%tuple(float(v) for v in (f['kt'](av,bv,nn-1), f['kt'](av,bv,nn), f['sig1'](av,bv,nn), f['beta'](av,bv,nn), f['H1s'](av,bv,nn))))

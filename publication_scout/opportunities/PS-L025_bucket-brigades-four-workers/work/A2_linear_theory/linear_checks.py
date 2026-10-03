"""(a) Char poly of the no-blocking piece J (state x2..xn, r = v/vn):
      det(lam I - J) = lam^{n-1} + r_{n-1} lam^{n-2} + ... + r_2 lam + r_1   (sympy, n=2..7)
   (b) Enestrom-Kakeya consequence: strictly decreasing speeds => all |lam| > 1 (random tests)
   (c) n=4 Jury region for |lam|<1 vs numerical spectral radius (random tests)."""
import sympy as sp, random, numpy as np
random.seed(1)
for n in range(2,8):
    r=sp.symbols('r1:%d'%(n+1)); lam=sp.Symbol('lam'); m=n-1
    J=sp.zeros(m,m)
    for i in range(m):           # new coordinate i  <-> worker i+1 (0-based) ; x'_{i+1}=x_i + r_i (1-x_n)
        if i>=1: J[i,i-1]+=1     # x_i is state index i-1 (worker i, 0-based i)
        J[i,m-1]-=r[i]
    cp=sp.expand((lam*sp.eye(m)-J).det())
    target=sp.expand(lam**m+sum(r[k]*lam**(k) for k in range(m)))
    # r[k] multiplies lam^k  (r_1 constant term, r_{n-1} lam^{n-2})
    assert sp.simplify(cp-target)==0, (n,cp)
print('(a) char poly identity verified symbolically for n=2..7')
bad=0;N=0
for _ in range(20000):
    n=random.randint(3,8)
    rr=sorted([1+random.random()*5 for _ in range(n-1)],reverse=True)  # r1>...>r_{n-1}>1
    roots=np.roots([1]+rr[::-1][:0]+list(reversed(rr))[::-1][::-1] if False else [1]+[rr[k] for k in range(n-2,-1,-1)])
    N+=1; bad+= min(abs(roots))<=1
print('(b) decreasing speeds: min|lam|<=1 in',bad,'of',N,'random cases')
agree=0;N=0
for _ in range(20000):
    r1,r2,r3=[random.random()*3 for _ in range(3)]
    rho=max(abs(np.roots([1,r3,r2,r1])))
    jury = (r1<1) and (1+r2>r1+r3) and (1-r1**2>abs(r1*r3-r2))
    N+=1; agree+= (rho<1)==jury
print('(c) n=4 Jury conditions agree with spectral radius<1 in',agree,'of',N)

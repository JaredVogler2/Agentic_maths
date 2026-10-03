"""Symbolic (a,b) SP1 coefficients and the first-order n2-recurrence structure for fixed n1."""
import sys, time
import sympy as sp
from sympy.polys.fields import field
from sympy import QQ
K, a, b = field("a,b", QQ)

def sp1_coeffs_sym(N1, N2):
    def ev(w1, w2):
        Z=lambda: [[K(0)]*(N2+1) for _ in range(N1+1)]
        V,W1,W2=Z(),Z(),Z(); G={}
        for s in range(1,N1+N2+1):
            lo,hi=max(0,s-N2),min(N1,s)
            for m1 in range(lo,hi+1):
                m2=s-m1
                o1=w1+W1[m1-1][m2] if m1>0 else None
                o2=w2+W2[m1][m2-1] if m2>0 else None
                V[m1][m2]=o1 if o1 is not None else o2
                if o1 is not None and o2 is not None: G[(m1,m2)]=o1-o2
            for m1 in range(lo,hi+1):
                m2=s-m1
                for (W,mu) in ((W1,a),(W2,b)):
                    num=mu*V[m1][m2]
                    if m1>0: num+=m1*W[m1-1][m2]
                    if m2>0: num+=m2*W[m1][m2-1]
                    W[m1][m2]=num/(mu+m1+m2)
        return G
    GA=ev(K(1),K(0)); GB=ev(K(0),K(1))
    return {m:(GA[m],-GB[m]) for m in GA}

if __name__=='__main__':
    n1=int(sys.argv[1]); N2=int(sys.argv[2]) if len(sys.argv)>2 else 2*n1+5
    t=time.time()
    C=sp1_coeffs_sym(n1,N2)
    print('computed',time.time()-t)
    L=C[(n1,1)][0]; c0=b/a
    Zs=[None]+[C[(n1,n)][1]-c0*L for n in range(1,N2+1)]
    # unknowns k0..k_{n1}, s0..s_{n1-1}; k0 = 1 normalisation (checked a posteriori)
    ks=sp.symbols('k0:%d'%(n1+1)); ss=sp.symbols('s0:%d'%n1)
    A_,B_=sp.symbols('A B')
    def kap(x): return sum(ks[i]*x**i for i in range(n1+1))
    def sig(x): return sum(ss[i]*x**i for i in range(n1))
    eqs=[]
    for n in range(1,N2+1):
        zn=Zs[n].as_expr().subs({sp.Symbol('a'):A_,sp.Symbol('b'):B_}) if False else None
    # build linear equations in field K via sympy linear solve with expr
    aa,bb=sp.symbols('a b')
    eqs=[]
    for n in range(1,N2+1):
        zn=sp.sympify(Zs[n].as_expr())
        zp=sp.sympify(Zs[n-1].as_expr()) if n>1 else 0
        e=(n+aa+n1-1)*(n+bb+n1-1)*kap(n-1)*zn-(n-1)*(n+bb+n1-1)*kap(n)*zp-sig(n)
        eqs.append(sp.together(e))
    unknowns=list(ks)+list(ss)
    # numerators linear in unknowns
    nums=[sp.numer(e) for e in eqs]
    sol=sp.solve(nums[:2*n1+1]+[ks[0]-aa*bb],unknowns,dict=True)
    print('solutions',len(sol))
    s=sol[0]
    res=[sp.simplify(x.subs(s)) for x in nums]
    print('all residuals zero:',all(r==0 for r in res), 'eqs',len(res))
    kp=sp.factor(sp.expand(kap(sp.Symbol('n')).subs(s)))
    sg=sp.factor(sp.expand(sig(sp.Symbol('n')).subs(s)))
    print('kappa(n) =',kp)
    print('kappa coeffs in n:',[sp.factor(c) for c in sp.Poly(sp.expand(kap(sp.Symbol('n')).subs(s)),sp.Symbol('n')).all_coeffs()])
    print('sigma(n) =',sg)
    print('sigma coeffs in n:',[sp.factor(c) for c in sp.Poly(sp.expand(sig(sp.Symbol('n')).subs(s)),sp.Symbol('n')).all_coeffs()])
    print('L(n1)=',sp.factor(L.as_expr()))

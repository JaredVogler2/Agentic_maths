# For general n1: check the a<b proof scheme ingredients symbolically.
import sympy as sp, sys, time
from derive import B_affine, Lseq, a, b, n, X
t,k=sp.symbols('t k',positive=True)
Dm,Zp=sp.symbols('Dm Zp')
for n1 in range(1,int(sys.argv[1])+1):
    t0=time.time()
    R,S,_,_=B_affine(n1); Ln=Lseq(n1); c0=b/a
    kt=sp.factor(sp.numer(sp.together(S))); Sden=sp.factor(sp.denom(sp.together(S)))
    m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
    H0s=sp.factor(sp.together((c0*Ln-R-S*(m*(Dm+c0)/(b+m))).subs(Dm,Dstar)))
    num=sp.numer(H0s); den=sp.denom(H0s)
    # recurrence forcing for Z0
    Lp=(Zp-R.subs(n,n-1)+c0*Ln)/S.subs(n,n-1); Lc=(n-1)/(n-1+a)*(Lp+b/(b+n-2))
    rhs=sp.together(R+S*Lc-c0*Ln)
    coefZ=sp.factor(sp.diff(rhs,Zp)); forcing=sp.factor(rhs.subs(Zp,0))
    print('n1=%d (%.1fs)'%(n1,time.time()-t0))
    print('  S denominator:', Sden)
    print('  kt degree in n:', sp.degree(kt,n))
    print('  coef of Z(n-1):', coefZ)
    print('  forcing:', forcing)
    print('  H0@D* denominator:', den)
    for nm,e,sub in (('num H0@D* (b=a+t,n=k+2)',num,{b:a+t,n:k+2}),('-num',-num,{b:a+t,n:k+2})):
        p=sp.Poly(sp.expand(e.subs(sub)),a,t,k); neg=sum(1 for mm,c in p.terms() if c<0)
        print('  ',nm,'terms',len(p.terms()),'neg',neg)

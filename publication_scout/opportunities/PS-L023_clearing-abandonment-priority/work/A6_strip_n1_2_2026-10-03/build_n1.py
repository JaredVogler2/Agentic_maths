# Build and pickle the symbolic ingredients for a given n1 (gamma common): R,S,kt,Pi, H0@D*, H1@D*, recurrence coef/forcing for Z0,Z1.
import sympy as sp, sys, pickle, time
from derive import B_affine, Lseq, a, b, n, X
Dm,Zp=sp.symbols('Dm Zp')
def build(n1):
    R,S,_,_=B_affine(n1); Ln=Lseq(n1); c0=b/a; c1=(b+1)/(a+1)
    kt=sp.factor(sp.numer(sp.together(S)))
    Pi=sp.prod([a-b-i for i in range(1,n1+1)])
    m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
    out=dict(R=R,S=S,L=Ln,kt=kt,Pi=Pi)
    for nm,c in (('0',c0),('1',c1)):
        H=sp.together(c*Ln-R-S*(m*(Dm+c0)/(b+m)))
        out['Hs'+nm]=sp.factor(H.subs(Dm,Dstar))
        out['beta']=sp.factor(sp.diff(H,Dm))
        Lp=(Zp-R.subs(n,n-1)+c*Ln)/S.subs(n,n-1); Lc=(n-1)/(n-1+a)*(Lp+b/(b+n-2))
        rhs=sp.together(R+S*Lc-c*Ln)
        out['coef'+nm]=sp.factor(sp.diff(rhs,Zp)); out['forc'+nm]=sp.factor(rhs.subs(Zp,0))
    return out
if __name__=='__main__':
    for n1 in map(int,sys.argv[1:]):
        t0=time.time(); o=build(n1); pickle.dump(o,open('sym_n1_%d.pkl'%n1,'wb')); print(n1,'built %.1fs'%(time.time()-t0))

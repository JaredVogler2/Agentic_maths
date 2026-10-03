import sys, sympy as sp
from gmpy2 import mpq
from sp1_coeffs import coeffs, Lseq
n=sp.symbols('n')
def rec(u, deg, start):
    unknowns=3*(deg+1)
    rows=[]
    for m in range(start+1,len(u)):
        row=[sp.Rational(m)**k*sp.Rational(int(u[m].numerator),int(u[m].denominator)) for k in range(deg+1)]
        row+=[-sp.Rational(m)**k*sp.Rational(int(u[m-1].numerator),int(u[m-1].denominator)) for k in range(deg+1)]
        row+=[-sp.Rational(m)**k for k in range(deg+1)]
        rows.append(row)
    M=sp.Matrix(rows[:unknowns+6])
    ns=M.nullspace()
    assert len(ns)==1
    v=ns[0]; v=v/v[deg]  if v[deg]!=0 else v
    P=sum(v[k]*n**k for k in range(deg+1)); Q=sum(v[deg+1+k]*n**k for k in range(deg+1)); S=sum(v[2*deg+2+k]*n**k for k in range(deg+1))
    # verify on all
    for m in range(start+1,len(u)):
        mm=sp.Rational(m)
        assert P.subs(n,mm)*sp.Rational(int(u[m].numerator),int(u[m].denominator))==Q.subs(n,mm)*sp.Rational(int(u[m-1].numerator),int(u[m-1].denominator))+S.subs(n,mm)
    return sp.factor(P),sp.factor(Q),sp.factor(S)
a,b=[mpq(x) for x in (sys.argv[1],sys.argv[2])] if len(sys.argv)>2 else (mpq(7,3),mpq(2,5))
N=40
C=coeffs(a,b,5,N); L=Lseq(a,b,6)
print('a,b=',a,b)
for n1 in range(1,5):
    u=[None]+[C[(n1,n2)][1] for n2 in range(1,N+1)]
    P,Q,S=rec(u,n1+2,1)
    print('n1=%d'%n1); print('  P =',P); print('  Q =',Q); print('  S =',S)
    # recurrence for Z = B - c0 L(n1)
    c0=sp.Rational(int((b/a).numerator),int((b/a).denominator)); Ln=sp.Rational(int(L[n1].numerator),int(L[n1].denominator))
    print('  S_Z = S - c0 L (P-Q) =',sp.factor(S-c0*Ln*(P-Q)))

import sympy as sp
from fractions import Fraction as Fr
def sp1_tables(a,b,w1,w2,N1,N2):
    V=[[Fr(0)]*(N2+1) for _ in range(N1+1)]; W1=[[Fr(0)]*(N2+1) for _ in range(N1+1)]; W2=[[Fr(0)]*(N2+1) for _ in range(N1+1)]
    for s in range(1,N1+N2+1):
        for m1 in range(max(0,s-N2),min(N1,s)+1):
            m2=s-m1
            V[m1][m2] = w1+W1[m1-1][m2] if m1>0 else w2+W2[m1][m2-1]
        for m1 in range(max(0,s-N2),min(N1,s)+1):
            m2=s-m1
            for W,mu in ((W1,a),(W2,b)):
                num=mu*V[m1][m2]
                if m1>0: num+=m1*W[m1-1][m2]
                if m2>0: num+=m2*W[m1][m2-1]
                W[m1][m2]=num/(mu+m1+m2)
    return V,W1,W2
def d12(a,b,w1,w2,N):
    V,W1,W2=sp1_tables(a,b,w1,w2,2,N)
    Vp=[[ (w2+W2[k1][k2-1]) if k2>=1 else V[k1][k2] for k2 in range(N+1)] for k1 in range(3)]
    Y=[[Fr(0)]*(N+1) for _ in range(3)]
    for s in range(0,2+N+1):
        for m1 in range(0,2):
            m2=s-m1
            if m2<0 or m2>N: continue
            num=a*Vp[m1][m2]
            if m1>0: num+=m1*Y[m1-1][m2]
            if m2>0: num+=m2*Y[m1][m2-1]
            Y[m1][m2]=num/(a+m1+m2)
    out={}
    for nn in range(1,N+1):
        out[nn]=(w1+Y[1][nn]) - (w2+W2[2][nn-1])
    return out
a,b=Fr(7,2),Fr(1,3)
N=30
A=d12(a,b,Fr(1),Fr(0),N); B={k:-v for k,v in d12(a,b,Fr(0),Fr(1),N).items()}
n=sp.symbols('n')
for nm,seq in (('A12',A),('B12',B)):
    pts=[(k,sp.Rational(seq[k].numerator,seq[k].denominator)) for k in range(1,N+1)]
    for deg in range(1,9):
        f=sp.rational_interpolate(pts[:2*deg+1],deg,X=n)
        if all(f.subs(n,k)==v for k,v in pts):
            print(nm,'rational deg',deg,sp.factor(f)); break
    else: print(nm,'not rational up to deg 8', [float(v) for k,v in pts[:6]])

"""Long strips n1 <= 6, n2 <= N2 in arb ball arithmetic (rigorous enclosures; a comparison counts only if certified).
Checks Lemma M (T(n1,.) strictly monotone in n2, direction sign(b-a)), strict betweenness c0<T<c1, and reports
|T(n1,N2) - c0| (limit Lemma Lim, observed only)."""
import sys, flint
from gmpy2 import mpq
flint.ctx.prec=int(sys.argv[3]) if len(sys.argv)>3 else 400
def q(x): return flint.arb(flint.fmpq(int(x.numerator),int(x.denominator)))
def ev(a,b,w1,w2,N1,N2):
    Z=lambda: [[flint.arb(0)]*(N2+1) for _ in range(N1+1)]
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
N1=6; N2=int(sys.argv[1]) if len(sys.argv)>1 else 400
pairs=[(mpq(2),mpq(1)),(mpq(1,2),mpq(3)),(mpq(3),mpq(1,3)),(mpq(1,4),mpq(1,5)),(mpq(5),mpq(7)),(mpq(1,50),mpq(2)),(mpq(40),mpq(1,10)),(mpq(11,10),mpq(1)),(mpq(1),mpq(11,10)),(mpq(1,10),mpq(1,2)),(mpq(3),mpq(2)),(mpq(7,3),mpq(2,5))]
tot=0; badM=0; badB=0; unc=0
for a,b in pairs:
    A=ev(q(a),q(b),flint.arb(1),flint.arb(0),N1,N2); B=ev(q(a),q(b),flint.arb(0),flint.arb(1),N1,N2)
    c0=q(b/a); c1=q((b+1)/(a+1)); s=1 if a>b else -1
    T={m:(-B[m])/A[m] for m in A}
    row=[]
    for n1 in range(1,N1+1):
        for n2 in range(1,N2+1):
            tot+=1
            t=T[(n1,n2)]
            if (n1,n2)!=(1,1):
                lo,hi=(c0,c1) if a>b else (c1,c0)
                okb=(t>lo) and (t<hi)
                if not okb:
                    if (t<=lo) or (t>=hi): badB+=1
                    else: unc+=1
            if n2<N2:
                d=s*(T[(n1,n2+1)]-t)
                if not (d<0):
                    if d>=0: badM+=1
                    else: unc+=1
        row.append(float((T[(n1,N2)]-c0).mid()))
    print('a=%s b=%s c0=%.5f c1=%.5f  T(n1,%d)-c0 for n1=1..6:'%(a,b,float(b/a),float((b+1)/(a+1)),N2),' '.join('%.2e'%x for x in row))
print('states',tot,'betweenness failures',badB,'monotone-n2 failures',badM,'uncertified',unc)

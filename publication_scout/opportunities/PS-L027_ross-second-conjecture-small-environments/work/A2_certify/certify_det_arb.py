"""Certificate for a light-traffic (second-order) workload reversal with DETERMINISTIC unit service,
using arb ball arithmetic (python-flint) for the matrix exponential and exact rationals elsewhere.
Environment: m-state cycle Q = (P - I) + eta (Pi - I), P(j -> j+1 mod m) rate 1, all rates rational;
f_j = 2 + round(10^6 cos(2 pi j/m + pi/(2m)))/10^6 (rational, distinct, in (1,3)).
Quantity (Shmalo 2026, eq. (2.6)/(1.8) with B=1):  A(c) = int_0^1 (1-u) E[F(0)F(cu)] du
   = a^2/2 + pi D_g Z^{-2}(Z - I + e^{-Z}) g,  Z = -cQ,  g = f - a.
Then Shmalo Cor. 2.4: w_eps(c2)-w_eps(c1) >= eps^2 (Delta - eps M^3 /(2(1-eps M))) with Delta=A(c2)-A(c1), b1=b2=1."""
import json, sys
from fractions import Fraction as Fr
from flint import arb, arb_mat, fmpq, fmpq_mat, ctx
ctx.prec = 256
import mpmath
def build(m, eta, digits=6):
    Q=[[Fr(0)]*m for _ in range(m)]
    for j in range(m):
        for k in range(m):
            if k!=j: Q[j][k]+=eta/m
        Q[j][(j+1)%m]+=1
        Q[j][j]=-sum(Q[j][k] for k in range(m) if k!=j)
    mpmath.mp.dps=40
    f=[2+Fr(int(mpmath.nint(10**digits*mpmath.cos(2*mpmath.pi*j/m+mpmath.pi/(2*m)))),10**digits) for j in range(m)]
    return Q,f
def stationary(Q):
    m=len(Q)  # solve pi Q = 0, sum pi = 1 exactly
    A=fmpq_mat(m,m,[fmpq(Q[k][j].numerator,Q[k][j].denominator) if j<m-1 else 1 for j in range(m) for k in range(m)])
    # rows j: sum_k pi_k Q[k][j] = 0 for j<m-1 ; last row: sum pi = 1
    A=fmpq_mat([[ (fmpq(Q[k][j].numerator,Q[k][j].denominator) if j<m-1 else fmpq(1)) for k in range(m)] for j in range(m)])
    b=fmpq_mat([[0]]*(m-1)+[[1]])
    x=A.solve(b); return [Fr(int(x[i,0].p),int(x[i,0].q)) for i in range(m)]
def A_ball(Q,f,pi,c):
    m=len(Q); a=sum(p*x for p,x in zip(pi,f)); g=[x-a for x in f]
    toarb=lambda q: arb(fmpq(q.numerator,q.denominator))
    Z=arb_mat([[toarb(-c*Q[i][j]) for j in range(m)] for i in range(m)])
    E=arb_mat([[toarb(c*Q[i][j]) for j in range(m)] for i in range(m)]).exp()   # e^{-Z}=e^{cQ}
    I=arb_mat([[arb(1) if i==j else arb(0) for j in range(m)] for i in range(m)])
    G=arb_mat([[toarb(x)] for x in g])
    h=(Z-I+E)*G
    Fm=Z+arb_mat([[toarb(pi[j]) for j in range(m)] for i in range(m)])   # Z + 1 pi, invertible
    y=Fm.solve(Fm.solve(h))            # valid since pi h = 0 and pi y1 = 0 (exact identities)
    val=sum((toarb(pi[i]*g[i])*y[i,0] for i in range(m)),arb(0))
    return toarb(a*a/2)+val, a
if __name__=="__main__":
    m=int(sys.argv[1]); eta=Fr(sys.argv[2]); c1=Fr(sys.argv[3]); c2=Fr(sys.argv[4])
    Q,f=build(m,eta); pi=stationary(Q)
    assert all(sum(pi[k]*Q[k][j] for k in range(m))==0 for j in range(m)) and sum(pi)==1
    assert len(set(f))==m and min(f)>1 and max(f)<3
    A1,a=A_ball(Q,f,pi,c1); A2,_=A_ball(Q,f,pi,c2); D=A2-A1
    lo=D.lower() if hasattr(D,'lower') else D.mid()-D.rad()
    print("A(c1) =",A1.str(20,radius=True)); print("A(c2) =",A2.str(20,radius=True)); print("Delta =",D.str(20,radius=True))
    Dlo=Fr(str(fmpq.__new__ and D.mid().str(30,radius=False)).replace('[','').replace(']','')) if False else None
    # rigorous rational lower bound: mid - rad, via exact man/exp conversion
    mid=D.mid().man_exp(); rad=D.rad().man_exp()
    tofr=lambda me: Fr(int(me[0]))*(Fr(2)**int(me[1])) if int(me[1])>=0 else Fr(int(me[0]),2**(-int(me[1])))
    Delta_lo=tofr(mid)-tofr(rad)
    assert Delta_lo>0, "Delta not certified positive"
    M=max(f); eps=Fr(1)
    # choose eps = 2^-k largest with eps*M^3/(2(1-eps*M)) < Delta_lo/2
    k=0
    while not (eps*M < 1 and eps*M**3/(2*(1-eps*M)) < Delta_lo/2): eps/=2; k+=1
    gap=eps**2*(Delta_lo-eps*M**3/(2*(1-eps*M)))
    assert gap>0
    cert={"m":m,"eta":str(eta),"c1":str(c1),"c2":str(c2),"f":[str(x) for x in f],"pi_uniform":all(p==Fr(1,m) for p in pi),
          "Delta_ball":D.str(25,radius=True),"Delta_lower_rational":str(Delta_lo),"M":str(M),
          "eps_max_certified":f"2^-{k}","w_gap_lower_bound_at_eps":str(gap),"w_gap_lower_bound_float":float(gap),
          "service":"deterministic B=1 (b1=b2=1)","prec_bits":ctx.prec}
    print(json.dumps(cert,indent=1))
    print("CHECKED: 1 environment, 2 speeds; certified Delta>0 and w(c2)-w(c1)>0 for all 0<eps<=",f"2^-{k}")

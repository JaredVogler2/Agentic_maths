"""Fully rational certificate of a light-traffic workload reversal with ERLANG-k service (mean 1).
A_B(c) = b1 [ a^2 b2/2 + pi D_g M g ],  M = int_0^inf k_B(u) e^{cQu} du = Z^{-2}(b1 Z - I + Bhat(Z)) on mean-zero
vectors, Z=-cQ, Bhat(Z) = (I + Z/k)^{-k}  (Erlang-k Laplace transform), b1 = 1, b2 = 1 + 1/k.
All in exact rationals (python-flint fmpq_mat). Then Shmalo Cor 2.4 gives a rational eps range.
Environment: directed m-cycle rate 1 + uniform refresh eta, f_j = 2 + round(1e6 cos(2 pi j/m + pi/(2m)))/1e6."""
import sys, json, time
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
from flint import fmpq, fmpq_mat
import mpmath
def Fq(x): return fmpq(x.numerator, x.denominator)
def build(m, eta):
    Q=[[Fr(0)]*m for _ in range(m)]
    for j in range(m):
        for k in range(m):
            if k!=j: Q[j][k]+=eta/m
        Q[j][(j+1)%m]+=1; Q[j][j]=-sum(Q[j][k] for k in range(m) if k!=j)
    mpmath.mp.dps=40
    f=[2+Fr(int(mpmath.nint(10**6*mpmath.cos(2*mpmath.pi*j/m+mpmath.pi/(2*m)))),10**6) for j in range(m)]
    return Q,f
def coef(Q,f,c,k):
    m=len(Q); pi=[Fr(1,m)]*m
    assert all(sum(Q[i][j] for i in range(m))==0 for j in range(m))   # doubly stochastic -> uniform pi
    a=sum(p*x for p,x in zip(pi,f)); g=[x-a for x in f]
    Z=fmpq_mat([[Fq(-c*Q[i][j]) for j in range(m)] for i in range(m)])
    I=fmpq_mat([[1 if i==j else 0 for j in range(m)] for i in range(m)])
    G=fmpq_mat([[Fq(x)] for x in g])
    Rinv=(I+Z*fmpq(1,k)).inv()
    # (I+Z/k)^{-k} g : apply Rinv k times to the vector (cheaper than matrix power)
    v=G
    for _ in range(k): v=Rinv*v
    b1=Fr(1); b2=Fr(1)+Fr(1,k)
    h=Z*G - G + v                       # (b1 Z - I + Bhat(Z)) g
    Fm=Z+fmpq_mat([[Fq(pi[j]) for j in range(m)] for i in range(m)])
    y=Fm.solve(Fm.solve(h))
    s=sum((Fr(int(y[i,0].p),int(y[i,0].q))*pi[i]*g[i] for i in range(m)),Fr(0))
    return b1*(a*a*b2/2+s), a, b2
if __name__=="__main__":
    m=int(sys.argv[1]); eta=Fr(sys.argv[2]); c1=Fr(sys.argv[3]); c2=Fr(sys.argv[4]); k=int(sys.argv[5])
    t0=time.time(); Q,f=build(m,eta)
    assert len(set(f))==m and min(f)>1 and max(f)<3
    A1,a,b2=coef(Q,f,c1,k); A2,_,_=coef(Q,f,c2,k); D=A2-A1
    print("A_B(c1) ~",float(A1)," A_B(c2) ~",float(A2)," Delta ~",float(D)," (exact rational, digits of denominator:",len(str(D.denominator)),")")
    assert D>0, "Delta not positive"
    M=max(f); b1=Fr(1); eps=Fr(1); e=0
    while not (eps*M*b1<1 and eps*M**3*b1**2*b2/(2*(1-eps*M*b1)) < D/2): eps/=2; e+=1
    gap=eps**2*(D-eps*M**3*b1**2*b2/(2*(1-eps*M*b1))); assert gap>0
    out={"m":m,"eta":str(eta),"c1":str(c1),"c2":str(c2),"service":f"Erlang-{k}, mean 1","b2":str(b2),"M":str(M),
         "Delta_float":float(D),"Delta_exact_sha_hint":str(D)[:60]+"...","eps_certified":f"all 0<eps<=2^-{e}",
         "w_gap_lower_bound_at_2^-e_float":float(gap),"secs":round(time.time()-t0,1)}
    print(json.dumps(out,indent=1))
    open(f"Delta_exact_m{m}_k{k}.txt","w").write(str(D)+"\n")
    print("CHECKED: 1 environment, 2 speeds, exact rational Delta > 0; Cor 2.4 inequality exact")

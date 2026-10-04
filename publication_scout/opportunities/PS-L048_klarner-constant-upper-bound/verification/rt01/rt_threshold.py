"""RT01 float threshold + exact certificate attempt for the 'exact initial terms' system, own code.
usage: rt_threshold.py hist_files N [Bcert]"""
import sys
from fractions import Fraction as Fr
sys.argv_saved=list(sys.argv)
import rt_check as R
K='CDEFGHPQRSTUVWXYZ'
def counts(files,NM):
    A,W=R.load(files.split(','))
    c={}
    for k in K:
        mm,fm=R.masks(R.GR[k]); c[k]=[0]+[sum(v for m,v in W[n].items() if m&mm==mm and m&fm==0) for n in range(1,NM+1)]
    return c
def lemQ(cnt,N):  # coefficients of [Phi(P)]_{n}, n=1..N, as dict of lists
    def cv(a,b,m): return sum(a[i]*b[m-i] for i in range(1,m)) if m>=2 else 0
    def cv3(a,b,c,m): return sum(a[i]*b[j]*c[m-i-j] for i in range(1,m) for j in range(1,m-i)) if m>=3 else 0
    def at(a,m): return a[m] if 1<=m<len(a) else 0
    s={k:cnt[k][:N+1]+[0]*(N+3) for k in K}
    Q={k:[0]*(N+1) for k in K}
    for k in 'CDE': Q[k][1]=1
    for k,a in {'F':'GP','G':'EQ','H':'DS','T':'XV','R':'YW'}.items(): Q[k][1]=s[a[0]][1]+s[a[1]][1]
    C,D,E,F,G,H,P,Qs,Rr,S,T,U,V,Wq,X,Y,Z=[s[k] for k in K]
    for n in range(2,N+1):
        r={'C':at(E,n-1),'D':at(G,n-1),'E':at(F,n-1),'F':at(G,n)+at(P,n),'G':at(E,n)+at(Qs,n),'H':at(D,n)+at(S,n),
           'U':cv(D,H,n)+cv(S,D,n)+cv(Y,Rr,n)+cv(Wq,Y,n)+cv3(U,Z,Z,n),'T':at(X,n)+at(V,n),
           'P':cv(E,H,n)+cv(Qs,D,n)+cv(X,Rr,n)+cv(V,Y,n)+cv3(U,Y,Z,n),
           'Q':at(G,n-1)+cv(G,E,n-1)+at(U,n-2)+cv(T,G,n-2)+cv(Rr,U,n-2),'R':at(Y,n)+at(Wq,n),
           'S':at(G,n-1)+cv(E,E,n-1)+at(T,n-2)+cv(X,G,n-2)+cv(Y,U,n-2),
           'V':at(S,n-1)+cv(G,G,n-2)+cv(T,E,n-2)+cv(Rr,T,n-2),'W':at(S,n-1)+cv(E,G,n-2)+cv(X,E,n-2)+cv(Y,T,n-2),
           'X':at(D,n-1)+at(G,n-2)+at(U,n-2),'Y':at(C,n-1)+at(G,n-2)+at(T,n-2),'Z':at(C,n-1)+at(E,n-2)+at(X,n-2)}
        for k in K: Q[k][n]=r[k]
    return Q
def const(cnt,Q,N,z):  # P(z)-Q(z) per type
    return {k:sum((cnt[k][n]-Q[k][n])*z**n for n in range(1,N+1)) for k in K}, {k:sum(cnt[k][n]*z**n for n in range(1,N+1)) for k in K}
def iterate(cnt,Q,N,z,its=20000):
    c,Pz=const(cnt,Q,N,z); v=dict(Pz)
    for it in range(its):
        ph=R_phi(v,z); nv={k:c[k]+ph[k] for k in K}
        if max(nv.values())>1e6: return None
        if max(abs(nv[k]-v[k]) for k in K)<1e-15: return nv
        v=nv
    return None
def R_phi(s,z):
    C,D,E,F,G,H,P,Q,Rr,S,T,U,V,Wq,X,Y,Z=[s[k] for k in K]
    return {'C':z+z*E,'D':z+z*G,'E':z+z*F,'F':G+P,'G':E+Q,'H':D+S,'P':E*H+Q*D+X*Rr+V*Y+U*Y*Z,
      'Q':z*G+z*G*E+z*z*(U+T*G+Rr*U),'R':Y+Wq,'S':z*G+z*E*E+z*z*T+z*z*X*G+z*z*Y*U,'T':X+V,
      'U':D*H+S*D+Y*Rr+Wq*Y+U*Z*Z,'V':z*S+z*z*(G*G+T*E+Rr*T),'W':z*S+z*z*(E*G+X*E+Y*T),
      'X':z*D+z*z*(G+U),'Y':z*C+z*z*(G+T),'Z':z*C+z*z*(E+X)}
def threshold(cnt,N):
    Q=lemQ(cnt,N); lo,hi=1/5.0,1/4.0   # lo converges
    for _ in range(45):
        mid=(lo+hi)/2
        if iterate(cnt,Q,N,mid) is not None: lo=mid
        else: hi=mid
    return 1/lo
if __name__=='__main__':
    files=sys.argv[1]; NM=int(sys.argv[2])
    cnt=counts(files,NM)
    for N in [1,6,10,14,18,19,20]:
        if N<=NM: print("N=%d float threshold %.6f"%(N,threshold(cnt,N)),flush=True)

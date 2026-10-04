"""Float exploration (NOT a proof): growth threshold of a system = 1/zeta* where zeta* is the sup of zeta for which
the monotone fixed-point iteration from 0 stays bounded. Optional exact initial terms (dict var->list of counts
for n=1..N) implement the 'deeper initial terms' variant: v = P(zeta) - Q(zeta) + Phi(v)."""
import sys, math
from systems import SYS17, SYS6, SYS2
def polymul(a,b,N):
    r=[0]*(N+1)
    for i,x in enumerate(a):
        if x==0: continue
        for j,y in enumerate(b):
            if i+j>N: break
            r[i+j]+=x*y
    return r
def term_poly(sys,init,N,term):
    co,k,vs=term
    p=[0]*(N+1)
    if not vs:
        if k<=N: p[k]=co
        return p
    p=[0]+init[vs[0]][:N]  # index n -> count
    for v in vs[1:]: p=polymul(p,[0]+init[v][:N],N)
    q=[0]*(N+1)
    for i in range(N+1-k): q[i+k]=co*p[i]
    return q
def correction(sys,init,N):
    """c_S(zeta) = P_S(zeta) - [Phi_S(P)]_{<=N}(zeta) as coefficient lists."""
    cor={}
    for S,terms in sys.items():
        c=[0]+list(init[S][:N])
        for t in terms:
            tp=term_poly(sys,init,N,t)
            c=[a-b for a,b in zip(c,tp)]
        cor[S]=c
    return cor
def evalp(c,z): return sum(a*z**i for i,a in enumerate(c))
def iterate(sys,z,cor=None,it=20000,cap=1e6):
    v={S:0.0 for S in sys}
    cz={S:(evalp(cor[S],z) if cor else 0.0) for S in sys}
    for _ in range(it):
        nv={}
        for S,terms in sys.items():
            tot=cz[S]
            for co,k,vs in terms:
                p=co*z**k
                for x in vs: p*=v[x]
                tot+=p
            nv[S]=max(tot,0.0) if not cor else tot
        diff=max(abs(nv[S]-v[S]) for S in sys); v=nv
        if max(v.values())>cap: return None
        if diff<1e-15: return v
    return None
def threshold(sys,cor=None,lo=0.15,hi=0.35):
    for _ in range(50):
        mid=(lo+hi)/2
        if iterate(sys,mid,cor) is None: hi=mid
        else: lo=mid
    return lo
if __name__=="__main__":
    for name,sy in (("SYS2",SYS2),("SYS6",SYS6),("SYS17",SYS17)):
        z=threshold(sy); print(name,"zeta*~",z,"growth bound ~",1/z)

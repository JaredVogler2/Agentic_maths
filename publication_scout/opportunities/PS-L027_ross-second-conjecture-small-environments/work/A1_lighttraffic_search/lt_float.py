"""Float exploration: second-order (light-traffic) coefficient for unit deterministic service.
A_1(c) = a^2/2 + int_0^1 (1-u) K(cu) du, K(s)=Cov(F(0),F(s)) for F=f(X), X CTMC generator Q.
We look for c1<c2 with A_1(c2) > A_1(c1)  (second-order reversal; Shmalo Cor 2.4 / Prop 7.1)."""
import numpy as np, scipy.linalg as sl, scipy.optimize as so, sys
def stat(Q):
    n=len(Q); A=np.vstack([Q.T,np.ones(n)]); b=np.zeros(n+1); b[-1]=1
    return np.linalg.lstsq(A,b,rcond=None)[0]
def Acoef(Q,f,cs):
    pi=stat(Q); a=pi@f; g=f-a
    lam,V=np.linalg.eig(Q); Vi=np.linalg.inv(V)
    # K(s)=sum_j (pi*g) V_j  (Vi g)_j e^{lam_j s}
    beta=((pi*g)@V)*(Vi@g)
    out=[]
    for c in cs:
        z=lam*c; val=0
        for bj,zj in zip(beta,z):
            if abs(zj)<1e-12: val+=bj*0.5
            else: val+=bj*(np.exp(zj)-1-zj)/zj**2
        out.append(val.real)
    return np.array(out), pi@(g*g)
def build(x,n):
    Q=np.zeros((n,n)); k=0
    for i in range(n):
        for j in range(n):
            if i!=j: Q[i,j]=np.exp(x[k]); k+=1
    Q-=np.diag(Q.sum(1)); f=x[k:k+n]; return Q,f
cs=np.exp(np.linspace(np.log(0.05),np.log(200),600))
def obj(x,n):
    Q,f=build(x,n); A,v=Acoef(Q,f,cs)
    if v<1e-9: return 0
    A=A/v
    # max over c1<c2 of A(c2)-A(c1): running min
    rm=np.minimum.accumulate(A); return -np.max(A-rm)
if __name__=="__main__":
    n=int(sys.argv[1]); trials=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3]))
    best=(0,None)
    for t in range(trials):
        x0=np.concatenate([rng.normal(0,2,n*(n-1)),rng.normal(0,1,n)])
        r=so.minimize(obj,x0,args=(n,),method='Nelder-Mead',options={'maxiter':4000,'xatol':1e-8,'fatol':1e-12})
        if r.fun<best[0]: best=(r.fun,r.x); print(t,-r.fun,flush=True)
    print("n",n,"best normalized second-order rise",-best[0])
    if best[1] is not None:
        Q,f=build(best[1],n); np.set_printoptions(precision=5,suppress=True); print(Q); print(f); print(np.linalg.eigvals(Q))

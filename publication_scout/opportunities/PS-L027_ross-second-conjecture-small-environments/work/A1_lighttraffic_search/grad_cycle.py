"""Variant of grad_search.py restricted to directed cycles with NON-uniform forward rates r_j and
general f (2n+2 params): non-normal generators whose least-damped mode can carry a phase.
float64 exploration only."""
import numpy as np, scipy.optimize as so, sys, json, time
from grad_search import Aval
def unpack(p,n):
    Q=np.zeros((n,n)); r=np.exp(np.clip(p[:n],-20,6))
    for j in range(n): Q[j,(j+1)%n]=r[j]
    Q-=np.diag(Q.sum(1)); f=p[n:2*n]; c1=np.exp(p[-2]); c2=c1*(1+np.exp(p[-1])); return Q,f,c1,c2
def obj(p,n):
    Q,f,c1,c2=unpack(p,n)
    try: A1,v=Aval(Q,f,c1); A2,_=Aval(Q,f,c2)
    except Exception: return 1.0
    if not np.isfinite(A1+A2) or v<1e-9: return 1.0
    return -(A2-A1)/v
ns=[int(a) for a in sys.argv[1].split(',')]; R=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3]))
for n in ns:
    best=(np.inf,None)
    for t in range(R):
        th=2*np.pi/n; sc=rng.choice([0.05,0.3,0.8])
        p0=np.concatenate([rng.normal(0,sc,n), np.cos(th*np.arange(n)+rng.uniform(0,6.3))+rng.normal(0,sc/2,n),
                           [np.log(2*np.pi/np.sin(th)*rng.uniform(0.8,1.3)),np.log(rng.uniform(0.02,0.5))]])
        r=so.minimize(obj,p0,args=(n,),method='L-BFGS-B',options={'maxiter':5000})
        r=so.minimize(obj,r.x,args=(n,),method='Nelder-Mead',options={'maxiter':20000,'xatol':1e-10,'fatol':1e-15})
        if r.fun<best[0]: best=(r.fun,r.x)
    Q,f,c1,c2=unpack(best[1],n)
    print(json.dumps({"n":n,"restarts":R,"best_normalized_Delta":-best[0],"c1":c1,"c2":c2,"p":list(map(float,best[1]))}),flush=True)

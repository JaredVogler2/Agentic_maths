"""Search n-state CTMC environments (general generator, arbitrary f) for a second-order
(light-traffic, unit deterministic service) reversal: max_{c1<c2} [A_1(c2)-A_1(c1)]/Var f > 0.
Starts: perturbed directed cycles and random generators. Optimiser: Powell then Nelder-Mead. float64 exploration only."""
import numpy as np, scipy.optimize as so, sys, json, time
from lt_float import Acoef, build
cs=np.exp(np.linspace(np.log(0.02),np.log(500),900))
def obj(x,n):
    Q,f=build(np.clip(x,-25,25),n)
    try: A,v=Acoef(Q,f,cs)
    except Exception: return 0.0
    if not np.isfinite(A).all() or v<1e-12: return 0.0
    A=A/v; rm=np.minimum.accumulate(A); return -float(np.max(A-rm))
n=int(sys.argv[1]); trials=int(sys.argv[2]); seed=int(sys.argv[3]); tlim=float(sys.argv[4])
rng=np.random.default_rng(seed); best=(0.0,None); t0=time.time()
for t in range(trials):
    if time.time()-t0>tlim: break
    if t%2==0:   # perturbed cycle start
        x=np.full(n*(n-1),-8.0); k=0
        for i in range(n):
            for j in range(n):
                if i!=j:
                    if j==(i+1)%n: x[k]=rng.normal(0,0.3)
                    else: x[k]=rng.normal(-6,2)
                    k+=1
        f=np.cos(2*np.pi*np.arange(n)/n+rng.uniform(0,2*np.pi))+rng.normal(0,0.2,n)
        x0=np.concatenate([x,f])
    else:
        x0=np.concatenate([rng.normal(0,2.5,n*(n-1)),rng.normal(0,1,n)])
    r=so.minimize(obj,x0,args=(n,),method='Powell',options={'maxiter':20000,'xtol':1e-6,'ftol':1e-12})
    r=so.minimize(obj,r.x,args=(n,),method='Nelder-Mead',options={'maxiter':20000,'xatol':1e-9,'fatol':1e-14})
    if r.fun<best[0]:
        best=(r.fun,r.x); print(f"trial {t} rise {-r.fun:.6e}",flush=True)
print(json.dumps({"n":n,"trials_done":t+1,"best_rise":-best[0],"x":None if best[1] is None else list(map(float,best[1]))}))

"""Structured search: n-state 'cycle' environments, forward rate r_j=exp(x_j) (j->j+1), backward
rate s_j=exp(y_j) (j->j-1), plus a uniform refresh eta=exp(z)/n to every other state; f arbitrary.
Objective: normalized second-order rise max_{c1<c2}[A_1(c2)-A_1(c1)]/Var f (unit deterministic service).
float64 exploration only; candidates must be certified separately."""
import numpy as np, scipy.optimize as so, sys, json, time
from lt_float import Acoef
cs=np.exp(np.linspace(np.log(0.5),np.log(400),1500))
def buildc(p,n):
    x=np.clip(p[:n],-20,8); y=np.clip(p[n:2*n],-30,8); z=np.clip(p[2*n],-30,3); f=p[2*n+1:]
    Q=np.full((n,n),np.exp(z)/n)
    for j in range(n):
        Q[j,(j+1)%n]+=np.exp(x[j]); Q[j,(j-1)%n]+=np.exp(y[j])
    np.fill_diagonal(Q,0); Q-=np.diag(Q.sum(1)); return Q,f
def obj(p,n):
    Q,f=buildc(p,n)
    try: A,v=Acoef(Q,f,cs)
    except Exception: return 0.0
    if not np.isfinite(A).all() or v<1e-12: return 0.0
    A=A/v; rm=np.minimum.accumulate(A); return -float(np.max(A-rm))
if __name__=="__main__":
    ns=[int(a) for a in sys.argv[1].split(',')]; restarts=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3]))
    for n in ns:
        best=(0.0,None); t0=time.time()
        for t in range(restarts):
            ph=rng.uniform(0,2*np.pi)
            p0=np.concatenate([rng.normal(0,0.1,n),rng.normal(-12,1,n),[rng.normal(-12,1)],
                               np.cos(2*np.pi*np.arange(n)/n+ph)+rng.normal(0,0.05*(t>0),n)])
            r=so.minimize(obj,p0,args=(n,),method='Powell',options={'maxiter':30000,'xtol':1e-7,'ftol':1e-13})
            if r.fun<best[0]: best=(r.fun,r.x)
        Q,f=buildc(best[1],n) if best[1] is not None else (None,None)
        ev=None if Q is None else sorted(np.linalg.eigvals(Q),key=lambda l:-abs(l.imag)/max(1e-300,-l.real))[0]
        print(json.dumps({"n":n,"restarts":restarts,"best_rise":-best[0],"secs":round(time.time()-t0,1),
              "least_damped_eig":None if ev is None else [ev.real,ev.imag],
              "p":None if best[1] is None else list(map(float,best[1]))}),flush=True)

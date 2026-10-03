"""A3 pilot: random sweep (float) for strict violations of the monotonicity conjecture on the inner box."""
import sys, json, time, random
import numpy as np
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve, delta_grid, violations
seed=int(sys.argv[1]); nsamp=int(sys.argv[2]); L=int(sys.argv[3]); M=int(sys.argv[4]); alpha=None if sys.argv[5]=="avg" else float(sys.argv[5])
out=open(sys.argv[6],"a")
rng=random.Random(seed)
def lu(a,b): return float(np.exp(rng.uniform(np.log(a),np.log(b))))
found=0
for s in range(nsamp):
    par=dict(lam1=lu(0.2,10),lam2=lu(0.01,5),mu1=lu(0.2,20),mu2=lu(0.2,20),b1=lu(0.01,10),b2=lu(0.01,10),
             h1=lu(0.01,10),h2=lu(0.01,10),K1=lu(0.01,30),K2=lu(0.01,30),p=rng.choice([0,0.25,0.5,0.75,1,rng.random()]))
    par={k:round(v,3) for k,v in par.items()}
    try:
        r=solve(par,L,alpha=alpha)
    except Exception as e:
        continue
    Dg=delta_grid(r); tol=1e-9*(1+np.abs(r['w']).max())
    v1,v2=violations(Dg,M,tol)
    rec=dict(seed=seed,s=s,par=par,L=L,M=M,alpha=alpha,v1=v1,v2=v2,n1=int((Dg[1:M+1,1:M+1]<0).sum()))
    if v1 or v2:
        found+=1; out.write(json.dumps(rec)+"\n"); out.flush()
print("seed",seed,"samples",nsamp,"with violations",found)

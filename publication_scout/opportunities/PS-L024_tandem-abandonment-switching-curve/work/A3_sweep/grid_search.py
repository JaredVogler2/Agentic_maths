"""A3: search over 'nice' rational parameters for strict violations at small interior states (float, L=30).
Records margin = min(|Delta(x)|, |Delta(x')|) / (1 + max|w|) for the best violating pair with x, x' in [1,8]^2."""
import sys, json, random
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve, delta_grid
seed=int(sys.argv[1]); nsamp=int(sys.argv[2]); crit=sys.argv[3]; outf=sys.argv[4]
alpha=None if crit=="avg" else float(F(crit))
rng=random.Random(seed)
G=dict(lam1=["1","2","3"],lam2=["1/2","1"],mu1=["1","2","4","8"],mu2=["1","2","4","8"],b1=["1/4","1/2","1","2","4"],
       b2=["1/4","1/2","1","2","4"],h1=["1","2","4"],h2=["1","2","4"],K1=["0","1","4"],K2=["0","1","4"],p=["0","1/2","1"])
L=30; M=8
out=open(outf,"a"); seen=0; hits=0
for s in range(nsamp):
    ps={k:rng.choice(v) for k,v in G.items()}
    par={k:float(F(v)) for k,v in ps.items()}
    r=solve(par,L,alpha=alpha); Dg=delta_grid(r); sc=1+np.abs(r['w']).max()
    best=None
    for a in range(1,M+1):
        for b in range(1,M+1):
            if Dg[a,b]<0 and Dg[a+1,b]>0:
                m=min(-Dg[a,b],Dg[a+1,b])/sc
                if best is None or m>best[0]: best=(m,"x1",[a,b])
            if Dg[a,b]>0 and Dg[a,b+1]<0:
                m=min(Dg[a,b],-Dg[a,b+1])/sc
                if best is None or m>best[0]: best=(m,"x2",[a,b])
    seen+=1
    if best and best[0]>1e-6:
        hits+=1
        out.write(json.dumps(dict(par=ps,crit=crit,margin=best[0],half=best[1],state=best[2]))+"\n")
print("seed",seed,"crit",crit,"samples",seen,"hits(margin>1e-6)",hits)

import sys,json,numpy as np
sys.path.insert(0,"../A1_float_policy_iteration")
from mdp import *
par=json.loads(sys.argv[1]); M=int(sys.argv[2])
for L,rule in ((40,"block"),(80,"block"),(80,"srt")):
    r=solve(par,L,rule=rule); Dg=delta_grid(r); tol=1e-9*(1+np.abs(r['w']).max())
    print(L,rule,"g=%.12f"%r['g'],violations(Dg,M,tol))
    if L==80 and rule=="block": print(policy_picture(r,M)); 
    if L==80 and rule=="block": np.set_printoptions(precision=4,linewidth=200,suppress=False); print(Dg[1:6,1:6].T[::-1])

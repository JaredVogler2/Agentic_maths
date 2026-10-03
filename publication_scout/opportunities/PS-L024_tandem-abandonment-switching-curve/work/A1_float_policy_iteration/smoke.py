import time, numpy as np
from mdp import *
base=dict(lam1=3,lam2=1)
P2=dict(base,mu1=4,mu2=4,b1=6,b2=1,h1=1,K1=0.1,h2=1,K2=1,p=0.5)   # Thm 4.5 cond 2 -> prioritise station 2
P1=dict(base,mu1=4,mu2=4,b1=1,b2=2,h1=3,K1=1,h2=0.5,K2=0.25,p=0.5) # Thm 4.6 cond 2 -> prioritise station 1
for name,par in (("Thm4.5c2",P2),("Thm4.6c2",P1)):
  for alpha in (None,0.1):
    t=time.time(); r=solve(par,30,alpha=alpha); 
    Dg=delta_grid(r)
    inner=Dg[1:16,1:16]
    print(name,"alpha",alpha,"g",r['g'],"it",r['it'],"serve1 interior count",(inner<0).sum(),"of",inner.size,"time %.2f"%(time.time()-t))
r=solve(P2,30); print(policy_picture(r,12))

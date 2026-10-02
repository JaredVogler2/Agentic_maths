"""LP relaxation of the {2,3}-class IRDCS model (points exactly once, moduli at most once)."""
import sys, numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
def lp(n, hs=(2,3)):
    cls=[]
    for d in range(2,n):
        for a in range(1,d+1):
            pts=list(range(a,n+1,d))
            if len(pts) in hs: cls.append((d,a,pts))
    ds=sorted(set(c[0] for c in cls)); di={d:i for i,d in enumerate(ds)}
    Aeq=lil_matrix((n,len(cls))); Aub=lil_matrix((len(ds),len(cls)))
    for j,(d,a,pts) in enumerate(cls):
        for x in pts: Aeq[x-1,j]=1
        Aub[di[d],j]=1
    r=linprog(np.zeros(len(cls)),A_ub=Aub.tocsr(),b_ub=np.ones(len(ds)),A_eq=Aeq.tocsr(),b_eq=np.ones(n),bounds=(0,1),method='highs')
    return r.status
for n in map(int,sys.argv[1:]): print(n, lp(n))

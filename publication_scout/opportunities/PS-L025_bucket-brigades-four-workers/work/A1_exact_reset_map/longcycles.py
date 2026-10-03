from fractions import Fraction as Fr
from cyc import float_period
import random
random.seed(3)
for r,target in [((Fr(13,10),Fr(3,4),Fr(1)),20345),((Fr(2),Fr(3,4),Fr(1)),18761),((Fr(6,5),Fr(3),Fr(1)),63667)]:
    res=[]
    for s in [(0.0,0.0),(1/3,2/3),(0.5,0.5),(0.1,0.9)]+[tuple(sorted((random.random(),random.random()))) for _ in range(4)]:
        p,_=float_period(s,r,burn=400000,pmax=150000,tol=1e-9); res.append(p)
    print([str(c) for c in r],'published',target,'ours',res,'MATCH' if target in res else '',flush=True)

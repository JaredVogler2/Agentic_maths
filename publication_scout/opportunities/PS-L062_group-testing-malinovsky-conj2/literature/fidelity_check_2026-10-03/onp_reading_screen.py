#!/usr/bin/env python3
"""Float screen (2026-10-03): under the non-literal reading 'comparator = best order-preserving (Kurtz-Sidi)
nested procedure over all orders', does GPTA* ever lose? Random p in the R-range, N = 3..7, seed fixed.
Reuses the exact routines of onp_reading_check.py but with floats for speed."""
import random, math, sys
from functools import lru_cache
from itertools import permutations
def onp(p):
    n=len(p); q=[1-x for x in p]
    pre=[1.0]
    for x in q: pre.append(pre[-1]*x)
    Q=lambda i,x: pre[i+x]/pre[i]
    @lru_cache(None)
    def G(i):
        if i>=n: return 0.0
        if i==n-1: return 1.0
        return min(1+Q(i,x)*G(i+x)+(1-Q(i,x))*H(i,x) for x in range(1,n-i+1))
    @lru_cache(None)
    def H(i,m):
        if m==1: return G(i+1)
        qm=Q(i,m)
        return min(1+(1-Q(i,y))/(1-qm)*H(i,y)+(1-(1-Q(i,y))/(1-qm))*H(i+y,m-y) for y in range(1,m))
    return G(0)
@lru_cache(None)
def gpta(seq):
    if len(seq)==0: return 0.0
    if len(seq)==1: return 1.0
    a,b,rest=seq[0],seq[1],seq[2:]
    t,o=(a,b) if a<=b else (b,a)
    qa,qb,qt=1-a,1-b,1-t
    return qa*qb*(1+gpta(rest))+(qt-qa*qb)*(2+gpta(rest))+(1-qt)*(2+gpta((o,)+rest))
lo,hi=1-1/math.sqrt(2),(3-math.sqrt(5))/2
rng=random.Random(20261003)
tot=viol=0; mingap=1e9
for N,reps in ((3,200),(4,200),(5,100),(6,40),(7,12)):
    for _ in range(reps):
        p=tuple(round(rng.uniform(lo+1e-6,hi-1e-6),6) for _ in range(N))
        ords=set(permutations(p))
        g=min(gpta(o) for o in ords); s=min(onp(o) for o in ords)
        tot+=1; mingap=min(mingap,s-g)
        if g>s+1e-12: viol+=1; print("VIOLATION (ONP reading)",N,p,g,s)
    print(f"N={N}: {reps} instances screened")
print(f"instances screened: {tot}; GPTA* > ONP* in {viol}; min(ONP*-GPTA*) = {mingap:.3e}")
assert tot==552

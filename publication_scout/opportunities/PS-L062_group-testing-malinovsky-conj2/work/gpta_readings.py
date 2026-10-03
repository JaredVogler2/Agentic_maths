"""Robustness of the N=7 counterexample to the reading of GPTA's 'return the other unit to the binomial set'.
R1: returned unit goes to the front (= fixed priority list; used in main computation).
R2: returned unit goes to the END of the remaining order.
R3: returned unit is inserted at position k (k = 0..len) by a fixed per-order rule 'always position k' (k fixed).
Exact Fractions, direct simulation over all 2^N defect vectors."""
from fractions import Fraction as F
from itertools import permutations, product
import sys
p=[F(3,10)]*4+[F(3,8)]*3; q=[1-x for x in p]; N=len(p)
OPT=F(33126821,5120000)
configs=list(product((0,1),repeat=N))
def pr(x):
    r=F(1)
    for xi,pi in zip(x,p): r*= pi if xi else 1-pi
    return r
P={x:pr(x) for x in configs}
def run(order,x,ins):
    seq=list(order); n=0
    while seq:
        if len(seq)==1: return n+1
        a,b=seq[0],seq[1]; rest=seq[2:]; n+=1
        if not(x[a] or x[b]): seq=rest; continue
        hi,lo=(a,b) if q[a]>=q[b] else (b,a); n+=1
        if x[hi]==0: seq=rest
        else:
            k=ins(len(rest)); seq=rest[:k]+[lo]+rest[k:]
    return n
rules={'R1_front':lambda L:0,'R2_end':lambda L:L,'R3_pos1':lambda L:min(1,L),'R3_pos2':lambda L:min(2,L)}
# distinct orders up to equal-p units: use multiset permutations of labels
types=['L']*4+['H']*3
seen=set(); orders=[]
for perm in permutations(range(N)):
    key=tuple(types[i] for i in perm)
    if key not in seen: seen.add(key); orders.append(perm)
for name,ins in rules.items():
    best=min(sum(P[x]*run(o,x,ins) for x in configs) for o in orders)
    print(f"{name}: min over {len(orders)} distinct orders E[GPTA] = {best} = {float(best):.10f}; OPT_nested = {float(OPT):.10f}; gap = {float(best-OPT):.6e}", flush=True)

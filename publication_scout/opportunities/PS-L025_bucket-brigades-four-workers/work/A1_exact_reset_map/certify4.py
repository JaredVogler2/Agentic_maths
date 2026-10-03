"""Certify attracting periodic orbits for n=4 (exact): cycle closes exactly, every step has a
strict (tie-free) argmin pattern (so the map is affine on a neighbourhood), and the exact
product Jacobian A satisfies ||A^m||_inf < 1 for some m <= 64 (=> local attractor, basin of
positive measure)."""
import json, random, sys
from fractions import Fraction as Fr
from cyc import float_period, certify_cycle, affine_of_pattern, compose
from bb import reset_pattern
random.seed(11)
def slack(state, r):
    x=(Fr(0),)+tuple(state); n=len(x); s=1-x[-1]
    vals=[x[j]+r[j]*s for j in range(n)]
    m=None
    for i in range(n-1):
        sv=sorted(vals[i:]); 
        if len(sv)>1:
            d=sv[1]-sv[0]; m=d if m is None or d<m else m
    return m
def matmul(A,B):
    k=len(A); return [[sum(A[i][t]*B[t][j] for t in range(k)) for j in range(k)] for i in range(k)]
def norminf(A): return max(sum(abs(a) for a in row) for row in A)
cases=[(4,2,1,3),(2,4,1,3),(Fr(3,2),Fr(5,2),1,2),(4,3,1,2),(Fr(5,2),2,1,Fr(3,2)),(Fr(2),Fr(5,2),Fr(1),Fr(3,2)),(8,1,2,4),(Fr(11,10),Fr(13,10),1,Fr(6,5)),(1,Fr(5,2),Fr(3,2),2),(1,Fr(5,2),2,Fr(3,2)),(27,3,1,9),(4,1,2,3),(9,27,1,3)]
out=[]
for v in cases:
    v=tuple(Fr(c) for c in v); r=tuple(c/v[-1] for c in v)
    found={}
    for t in range(6):
        s=tuple(sorted(random.random() for _ in range(3)))
        p,s0=float_period(s,r,burn=20000,pmax=5000)
        if p is None or p in found: continue
        c=certify_cycle(s0,p,r)
        if not c or not c['ok']: found[p]=None; continue
        cyc=c['cycle']; A=c['A']
        sl=min(slack(st,r) for st in cyc)
        M=A; m=1
        while norminf(M)>=1 and m<64: M=matmul(M,A); m+=1
        att = norminf(M)<1
        found[p]=dict(period=p,start=[str(a) for a in cyc[0]],min_slack=str(sl) if sl is not None else None,
                     strict= sl is not None and sl>0, m=m, norm=float(norminf(M)), attracting_certified= att and sl>0, rho_float=c['rho'])
    for p,d in found.items():
        print([str(a) for a in v], p, None if d is None else {k:d[k] for k in ('strict','m','norm','attracting_certified','rho_float')},flush=True)
        if d: out.append(dict(speeds=[str(a) for a in v],**d))
json.dump(out,open('certified_cycles4.json','w'),indent=1)

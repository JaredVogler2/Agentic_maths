"""n=4 pilot: all 24 orderings of several speed multisets; random initial conditions;
float period detection + exact certification of the cycle (composition of affine pieces)."""
import random, itertools, json, sys
from fractions import Fraction as Fr
from collections import Counter, defaultdict
from cyc import float_period, certify_cycle
from bb import fixed_point
random.seed(4)
speedsets=[(1,2,3,4),(1,Fr(3,2),2,Fr(5,2)),(1,2,4,8),(1,Fr(11,10),Fr(6,5),Fr(13,10)),(1,3,9,27)]
NI=int(sys.argv[1]) if len(sys.argv)>1 else 30
out=[]
for S in speedsets:
    for perm in itertools.permutations(S):
        v=[Fr(c) for c in perm]; r=tuple(c/v[-1] for c in v)
        order=''.join(str(sorted(perm).index(c)+1) for c in perm)  # rank pattern, 1=slowest
        C=Counter()
        for _ in range(NI):
            s=tuple(sorted(random.random() for _ in range(3)))
            p,s0=float_period(s,r,burn=20000,pmax=20000)
            if p is None: C[('none',)]+=1; continue
            c=certify_cycle(s0,p,r) if p<=2000 else None
            if c is None: C[('float',p)]+=1; continue
            if not c['ok']: C[('inconsistent',p)]+=1; continue
            cyc=sorted(c['cycle'])
            tag='FP' if p==1 and tuple(c['cycle'][0])==fixed_point(r) else ''
            C[('cyc',p,tag,round(c['rho'],6),str(cyc[0]) if p<=4 else '')]+=1
        rec=dict(speeds=[str(c) for c in perm],order=order,result={str(k):v for k,v in C.items()})
        out.append(rec)
        print(order,[str(c) for c in perm],dict(C.most_common()),flush=True)
json.dump(out,open('sweep4.json','w'),indent=0)

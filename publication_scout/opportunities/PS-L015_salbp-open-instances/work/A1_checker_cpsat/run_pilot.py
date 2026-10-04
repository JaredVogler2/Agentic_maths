#!/usr/bin/env python3
"""Pilot: CP-SAT (1 worker, 30 s cap) on a fixed sample of Otto instances; every incumbent is re-checked by
check_salbp1.check (independent of the model); compare with the 2013 'Details' xlsx optimum column.
Also negative controls: mutated solutions must be rejected."""
import openpyxl, os, random, json, sys
from alb import read_alb
from check_salbp1 import check
from cpsat_salbp1 import solve
D='../data'
def ref(xlsx):
    ws=openpyxl.load_workbook(xlsx,read_only=True,data_only=True).worksheets[0]
    out={}
    for r in list(ws.iter_rows(values_only=True))[2:]:
        if r[0] is None: continue
        out[r[1].strip()]=(r[6],r[7],r[8])
    return out
R20=ref(f'{D}/Details of the small data set (n=20).xlsx'); R100=ref(f'{D}/Details of the large data set (n=100).xlsx')
rng=random.Random(20261004)
sample=[('20',k) for k in ['instance_n=20_97','instance_n=20_102','instance_n=20_253','instance_n=20_467']]
sample+=[('20',k) for k in rng.sample(sorted(R20),8)]
sample+=[('100',k) for k in rng.sample(sorted(R100),8)]
rows=[]; nchecked=0; negrej=0; negtot=0
for sz,name in sample:
    path=f'{D}/small data set_n=20/small data set_n=20/{name}.alb' if sz=='20' else f'{D}/large data set_n=100/large data set_n=100/{name}.alb'
    sol='/tmp/_pilot_sol.txt'
    if os.path.exists(sol): os.remove(sol)
    res=solve(path,30,sol,workers=1)
    inst=read_alb(path); ok=None
    if os.path.exists(sol):
        a={int(x):int(y) for x,y in (l.split() for l in open(sol))}
        m,used,_=check(inst,a); ok=(m==res['obj']); nchecked+=1
        # negative controls: move a random task one station earlier/later; swap so that capacity breaks
        for trial in range(5):
            b=dict(a); i=rng.randrange(1,inst[0]+1); b[i]=max(1,b[i]+rng.choice([-1,1]))
            try: check(inst,b); valid=True
            except AssertionError: valid=False
            # a mutation can legitimately stay feasible; count only those whose violation we can confirm by brute recompute
            loads={}
            for k,s in b.items(): loads[s]=loads.get(s,0)+inst[2][k-1]
            truly_bad=any(v>inst[1] for v in loads.values()) or any(b[p]>b[q] for p,q in inst[3])
            negtot+=truly_bad; negrej+=(truly_bad and not valid)
            assert valid==(not truly_bad)
    rows.append(dict(set='n='+sz,instance=name,xlsx_opt_LB_UB=R20.get(name) if sz=='20' else R100.get(name),**res,checker_ok=ok))
    print(rows[-1],flush=True)
json.dump(rows,open('pilot_results.json','w'),indent=1,default=str)
print(f"checked {nchecked} CP-SAT solutions with the independent checker; negative controls: {negrej}/{negtot} infeasible mutants rejected")

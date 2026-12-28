"""Conditional capacity certificates. CA-RCPSP by Uddin et al., CC BY 4.0.
Use aftab-fr/carm-plus-dataset at 0f821688f5067e7fa55d26167d9b110803c048bc.
"""
import csv
import json
import math
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import scipy.optimize as so

def solve(data):
    skills={r['resource_id']:set(r['skills']) for r in data['resources']}
    demand=Counter()
    for t in data['tasks']:
        demand[tuple(sorted(t['required_skills']))]+=F(str(t['duration']))
    workers=sorted(skills)
    types=sorted(demand)
    n=len(workers)
    restrictions=[]
    for j,req in enumerate(types):
        assert 1<=len(req)<=2
        for team in product(*[[w for w,s in skills.items() if k in s] for k in req]):
            restrictions.append([-int(w in team) for w in workers]+[int(k==j) for k in range(len(types))])
    # Numerical LP proposes weights. The lower bound is re-derived exactly.
    result=so.linprog([0]*n+[-float(demand[t]) for t in types],A_ub=restrictions,
                      b_ub=[0]*len(restrictions),A_eq=[[1]*n+[0]*len(types)],b_eq=[1])
    assert result.success
    weights=[F(float(z)).limit_denominator(10000) for z in result.x[:n]]
    scale=math.lcm(*(v.denominator for v in weights))
    weights={w:int(v*scale) for w,v in zip(workers,weights)}
    assert min(weights.values())>=0 and sum(weights.values())>0
    # Independent check via exhaustive unordered singles and pairs, with repetition.
    min_cost={t:min(weights[i]+(weights[j] if i!=j else 0)
                    for i in workers for j in workers if i<=j and set(t)<=skills[i]|skills[j])
              for t in types}
    bound=sum(demand[t]*min_cost[t] for t in types)/sum(weights.values())
    assert abs(float(bound)+result.fun)<1e-5
    return bound,' '.join(f'{k}={v}' for k,v in weights.items() if v)

root=Path(sys.argv[1])/'data'
with (root/'results/per_scenario_results.csv').open() as src:
    scores=list(csv.DictReader(src))
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['scenario','bound_minutes_exact','weights','solver','reported_minutes','incompatible_even_with_rounding'])
count=0
for path in sorted((root/'scenarios').glob('*/*.json')):
    data=json.loads(path.read_text(),parse_float=str)
    bound,w=solve(data)
    for row in scores:
        if row['scenario']!=data['scenario_id'] or row['success']!='True':
            continue
        reported=60*F(row['makespan_hours'])
        out.writerow([path.stem,str(bound),w,row['solver'],'%.2f'%float(reported),
                      int(bound>reported+F(3,10))])
        count+=1
assert count==30

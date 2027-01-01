"""Optional independent numerical retest of the 255 certified games.

This implementation uses the full transportation dual for the unknown human
assignment, with an independent variable for every admissible output label.
It does not fix a focal label or use the two-cut representation.
"""
import csv,json
from pathlib import Path
import numpy as np
from scipy.sparse import lil_matrix
from scipy.optimize import linprog
from collections import Counter
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[1]/'evidence'


def solve(cases,demand,k):
    allow=Counter()
    for vector in cases:
        types=tuple(sorted({v for i,v in enumerate(vector) if k&(1<<i)}))
        allow[types]+=1
    # With equal offers, average the mixed choice over permutations of
    # those cases. This preserves eligibility and cannot hurt the minimum.
    groups=list(allow)
    variables=[(s,j) for s in groups for j in s]
    n,m=len(groups),len(variables)
    d=dict(zip(variables,range(m)))
    total=m+n+8
    cost=np.zeros(total)
    cost[m:]=[-allow[s] for s in groups]+[-x for x in demand]
    A=lil_matrix((8*n,total))
    E=lil_matrix((n+8,total))
    for i,s in enumerate(groups):
        for j in range(8):
            A[i*8+j,m+i]=1
            A[i*8+j,m+n+j]=1
            if j in s:
                A[i*8+j,d[s,j]]=-1
                E[i,d[s,j]]=1
                E[n+j,d[s,j]]=allow[s]
    return linprog(cost,A.tocsr(),np.zeros(n*8),E.tocsr(),[1]*n+list(demand),
                   bounds=[(0,None)]*m+[(None,None)]*(n+8),method='highs-ds')


def run():
    with (ROOT/'jb_human_histograms.csv').open() as f:
        totals=list(csv.reader(f))[1:]
        dem=tuple(sum(map(int,col)) for col in list(zip(*totals))[1:])
    cases=[]
    with (ROOT/'jb_triples.csv').open() as f:
        for row in list(csv.reader(f))[1:]:
            cases.extend([tuple(map(int,row[:-1]))]*int(row[-1]))
    assert len(cases)==sum(dem)==510
    table=json.loads((ROOT/'jb_panel_game.json').read_text())['panels']
    failures=0
    errors=[]
    for k in range(255,0,-1):
        result=solve(cases,dem,k)
        if result.success:
            goal=Fraction(table[str(k)]['value'])
            errors.append(abs(float(goal)+result.fun))
        else:
            assert result.status==2 and table[str(k)]['deficit']>0
            failures+=1
    assert failures==97 and len(errors)==158 and max(errors)<1.e-8
    print('PASS 97 infeasible and 158 numerical optima. Maximum deviation',max(errors))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    run()

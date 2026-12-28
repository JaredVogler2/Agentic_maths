"""Retrospective minimax regret on measured systems. No individual predictions."""
from fractions import Fraction as F
from itertools import combinations
import json
import sys
from scipy.optimize import linprog

def solve(A):
    # Float LP identifies supports only. Rebuild and check both bounds exactly.
    rows=len(A)
    cols=len(A[0])
    sol=linprog([0]*cols+[1],A_ub=[[float(v) for v in row]+[-1] for row in A],
                b_ub=[0]*rows,A_eq=[[1]*cols+[0]],b_eq=[1],method='highs')
    assert sol.success
    I=[i for i,x in enumerate(sol.ineqlin.marginals) if x < -1e-8]
    J=[j for j,x in enumerate(sol.x[:-1]) if x>1e-8]
    # A zero game value can have zero LP dual multipliers.
    if not I and all(row[J[0]]==0 for row in A):
        assert min(map(min,A))==0
        return {J[0]:F(1)},{0:F(1)},F(0)
    assert len(I)==len(J)
    def exact(mat):
        n=len(mat)
        M=[row+[F(-1),F(0)] for row in mat]+[[F(1)]*n+[F(0),F(1)]]
        for i in range(n+1):
            j=next(j for j in range(i,n+1) if M[j][i])
            M[i],M[j]=M[j],M[i]
            M[i]=[v/M[i][i] for v in M[i]]
            for j in range(n+1):
                if j!=i:
                    M[j]=[a-M[j][i]*b for a,b in zip(M[j],M[i])]
        return [row[-1] for row in M]
    P=exact([[A[i][j] for j in J] for i in I])
    Q=exact([[A[i][j] for i in I] for j in J])
    v=P.pop()
    assert Q.pop()==v and sum(P)==sum(Q)==1 and min(P+Q)>=0
    p,q=dict(zip(J,P)),dict(zip(I,Q))
    assert max(sum(row[j]*p[j] for j in p) for row in A)==v
    assert min(sum(A[i][j]*q[i] for i in q) for j in range(cols))==v
    return p,q,v

data=json.load(open(sys.argv[1]),parse_float=F)['records']
def support(names,d):
    return '  '.join(names[i]+'='+str(w) for i,w in d.items())

for regime in ('simulated_training','real_finetuning'):
    D=sorted({r['dataset'] for r in data})
    models=sorted({r['model'] for r in data if r['model']!='DMD'})
    R={(r['dataset'],r['model']):r['rmse'] for r in data if r['paradigm']==regime}
    assert len(D)==5 and len(models)==10
    A=[[R[d,m] for m in models] for d in D]
    A=[[(v/min(row)-1)*100 for v in row] for row in A]
    p,q,v=solve(A)
    pure,j=min((max(a),j) for j,a in enumerate(zip(*A)))
    print(regime)
    print('best fixed',models[j], 'worst %.6f'%float(pure))
    print('randomized minimax %.6f'%float(v),v)
    print('model probabilities',support(models,p))
    print('adversarial weights',support(D,q))
    for n in (3,4):
        risk=[]
        for train in combinations(range(len(A)),n):
            B=[A[i] for i in train]
            mix,_,_=solve(B)
            a=min(range(len(models)),key=lambda j:sum(r[j] for r in B))
            b=min(range(len(models)),key=lambda j:max(r[j] for r in B))
            for i,row in enumerate(A):
                if i not in train:
                    risk.append((row[a],row[b],sum(row[j]*w for j,w in mix.items())))
        print('training systems',n,'held-out scores',len(risk))
        for rule,col in zip(('mean','pure minimax','mixed minimax'),zip(*risk)):
            print(rule,'mean %.6f max %.6f'%(float(sum(col)/len(col)),float(max(col))))

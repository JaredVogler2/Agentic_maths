"""Full path-law vertex tests and an independent LP for hidden lotteries.

The numerical solver supplies candidate primal and dual solutions only.
Both optima are checked with integer arithmetic after rational reconstruction.
This file uses no ordered-tree search, first-exit program or tree-flow solver.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog
try:
    from . import protection as theory
except ImportError:
    import protection as theory


def every_tree(k,d,b):
    """Build by adding one word at a time, with sibling choices unrestricted."""
    layer={frozenset()}
    yield from layer
    for i in range(b):
        nxt=set()
        for t in layer:
            for u in [(),*t]:
                if len(u)>=d:continue
                for c in range(k):
                    w=u+(c,)
                    if w not in t:nxt.add(t|{w})
        layer=nxt
        yield from sorted(layer,key=lambda t:sorted(t))


def legal(t):
    return all(w[:-1]+(j,) in t for w in t for j in range(w[-1]))


def extreme(k,d,words):
    """Positive supports of standard-form basic solutions, exact elimination."""
    n=len(words)
    m=1+d*(k-1)
    a=[[1]*n]
    for j in range(d):
        a.extend([[int(w[j]==z) for w in words] for z in range(k-1)])
    rhs=[k]+[1]*(m-1)
    result=set()
    for cols in combinations(range(n),m):
        mat=[[F(row[i]) for i in cols]+[F(v)] for row,v in zip(a,rhs)]
        for r in range(m):
            j=next((j for j in range(r,m) if mat[j][r]),None)
            if j is None:break
            mat[r],mat[j]=mat[j],mat[r]
            z=mat[r][r]
            mat[r]=[v/z for v in mat[r]]
            for i in range(m):
                if i==r:continue
                if mat[i][r]:
                    mat[i]=[u-mat[i][r]*v for u,v in zip(mat[i],mat[r])]
        else:
            p=[F(0)]*n
            for j,col in enumerate(cols):p[col]=mat[j][-1]/k
            if min(p)<0:continue
            assert sum(p)==1
            result.add(tuple(p))
    return sorted(result)


def constant_coverage(k,d,words):
    """Cyclically shift an entire word, starting with first symbol 0."""
    rows=[[F(1,k) if tuple((a-y[0])%k for a in y)==x else F(0)
           for y in words] for x in words if x[0]==0]
    assert len(rows)==k**(d-1)
    return rows


def payoffs(k,d,b,rows,words):
    norm=lcm(*(a.denominator for row in rows for a in row))
    p=np.array([[int(v*norm) for v in row] for row in rows],dtype=np.int64)
    assert norm*max(d,k)<2**48
    assert (p.sum(1)==norm).all() and p.min()>=0
    for j in range(d):
        for i in range(k):
            assert (p[:,[w[j]==i for w in words]].sum(1)*k==norm).all()
    trees=list(every_tree(k,d,b))
    ix={t:i for i,t in enumerate(trees)}
    hits=np.zeros((len(words),len(trees)),dtype=np.int16)
    for c,t in enumerate(trees):
        for i,w in enumerate(words):
            hits[i,c]=sum(w[:j] in t for j in range(1,d+1))
    full=p@hits
    sizes=np.array([len(t) for t in trees])
    obey=np.array([legal(t) for t in trees])
    return norm,ix,full,sizes,obey


def primal_dual(w,base,eps,n):
    """w[a,i] = integer reward under path law a, tree i, scaled by n."""
    na,nt=w.shape
    e=eps.denominator
    # Minimize -v, with v in units of 1/n token.
    rows=np.zeros((2*na,nt+1),dtype=np.int64)
    rows[:na,:nt]=-w
    rows[:na,-1]=1
    rows[na:,:nt]=-e*w
    rhs=np.concatenate([np.zeros(na,dtype=np.int64),eps.numerator*n-e*base])
    obj=np.zeros(nt+1,dtype=np.int64)
    obj[-1]=-1
    ones=np.ones(nt+1,dtype=np.int64)
    ones[-1]=0
    sol=linprog(obj,A_ub=rows,b_ub=rhs,A_eq=[ones],b_eq=[1],method='highs-ds')
    assert sol.success
    def vec(t):
        vals=[F(float(v)).limit_denominator(10**6) for v in t]
        den=lcm(*(v.denominator for v in vals))
        top=[int(u*den) for u in vals]
        assert den<2**46 and max(map(abs,top),default=0)<2**46
        return den,np.array(top,dtype=np.int64)
    den,y=vec(sol.x)
    scale,z=vec([*sol.ineqlin.marginals,*sol.eqlin.marginals])
    bounded=max(den,scale,int(max(map(abs,z))),int(y.max()))
    assert 0<=y.min() and z[:-1].max()<=0
    assert bounded*max(rows.shape)*max(1,int(abs(rows).max()),int(abs(rhs).max()))<2**60
    assert np.all(rows@y<=rhs*den) and ones@y==den
    assert np.all(rows.T@z[:-1]+ones*z[-1]<=obj*scale)
    assert F(int(obj@y),den)==F(int(rhs@z[:-1]+z[-1]),scale)
    return F(int(y[-1]),int(den*n))


def cases(k,d,b,vertices,linear):
    words=list(product(range(k),repeat=d))
    rows=extreme(k,d,words) if vertices else constant_coverage(k,d,words)
    n,ix,A,sizes,obey=payoffs(k,d,b,rows,words)
    floors=A.min(axis=0)
    ctr=lp=mixtures=support=0
    for budget in range(1,b+1):
        chain=frozenset((0,)*i for i in range(1,min(budget,d)+1))
        base=A[:,ix[chain]]
        loss=(base[:,None]-A).max(axis=0)
        for eps in sorted({F(i,2*k) for i in range(2*d+1)}|{F(d)}):
            fixed=theory.optimum(k,d,budget,eps)
            hidden=theory.optimum(k,d,budget,eps,True)
            for ok in [sizes<=budget,(sizes<=budget)&obey]:
                usable=ok & (loss*eps.denominator<=eps.numerator*n)
                assert F(int(floors[usable].max()),n)==fixed
                ctr+=1
                if linear:
                    assert primal_dual(A[:,ok],base,eps,n)==hidden
                    lp+=1
            for random in [False,True]:
                value,mix=theory.construct(k,d,budget,eps,random)
                assert value==(hidden if random else fixed)
                assert sum(mix.values())==1 and min(mix.values())>0
                den=lcm(*(p.denominator for p in mix.values()))
                assert n*d*den<2**51
                acc=np.zeros(len(rows),dtype=np.int64)
                for t,p in mix.items():
                    assert len(t)<=budget and legal(t) and t in ix
                    acc+=int(p*den)*A[:,ix[t]]
                assert F(int(acc.min()),den*n)==value,(k,d,budget,eps,value,mix)
                assert F(int((base*den-acc).max()),den*n)<=eps
                mixtures+=1
                support+=len(mix)
    return dict(k=k,depth=d,max_budget=b,laws=len(rows),all_vertices=vertices,
                trees=len(ix),obey=int(obey.sum()),deterministic=ctr,
                linear_programs=lp,constructions=mixtures,terms=support)


def run():
    settings=[(2,2,6,True,True),(2,3,14,True,True),
              (3,2,12,True,True),(2,4,8,True,False),
              (2,6,10,False,False),(3,3,6,False,False),
              (4,2,6,False,False),(5,2,5,False,False)]
    tests=[cases(*params) for params in settings]
    totals={name:sum(t[name] for t in tests) for name in
            ('trees','obey','deterministic','linear_programs','constructions','terms')}
    return dict(points=theory.points(),tests=tests,totals=totals)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    v=run()
    assert v==json.loads((Path(__file__).resolve().parents[1]/'evidence/protection.json').read_text())
    print('PASS',v['totals'])

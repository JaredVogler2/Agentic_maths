"""Exact identification by capacitated bipartite circulation, standard library."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
from math import lcm,ceil
import csv

HERE=Path(__file__).resolve().parent
LEVELS=('verdict','task','score','run')


def read():
    with (HERE/'pairs.csv').open() as f:
        rows=[(t,int(r),int(a),F(pa),int(b),F(pb),int(n),int(h))
              for t,r,a,pa,b,pb,n,h in list(csv.reader(f))[1:]]
    assert len({x[:-2] for x in rows})==len(rows)
    assert all(a in (0,1) and b in (0,1) and 0<=pa<=1 and 0<=pb<=1
               and 0<=h<=n and n>0 for t,r,a,pa,b,pb,n,h in rows)
    assert sum(x[-2] for x in rows)==1472
    assert sum(x[-1] for x in rows)==1110
    return rows


def groups(rows,level):
    # Outer keys are disconnected strata. In each stratum the two endpoints
    # of a cell index a separate report by A and by B.
    blocks=defaultdict(list)
    for i,(t,r,a,pa,b,pb,n,h) in enumerate(rows):
        g={'verdict':(),'task':(t,),'score':(t,),'run':(t,r)}[level]
        detail=level in ('score','run')
        u=('A',a,pa if detail else None)
        v=('B',b,pb if detail else None)
        blocks[g].append((i,u,v,n,h))
    return blocks


def margins(block,flow):
    d=Counter()
    for i,u,v,n,h in block:
        assert type(flow[i]) is int and 0<=flow[i]<=n
        d[u]+=flow[i]
        d[v]+=flow[i]
    return dict(d)


def optimum(block,cost):
    # Start from a feasible flow and improve by integral residual cycles.
    f={i:h for i,_,_,_,h in block}
    required=margins(block,f)
    while True:
        d=dict.fromkeys(required,0)
        prev={}
        arcs=[]
        for i,u,v,n,_ in block:
            if f[i]<n:
                arcs.append((u,v,cost[i],i,1,n-f[i]))
            if f[i]:
                arcs.append((v,u,-cost[i],i,-1,f[i]))
        for _ in range(len(d)):
            last=None
            for u,v,c,i,s,m in arcs:
                if d[u]+c<d[v]:
                    d[v]=d[u]+c
                    prev[v]=(u,i,s,m)
                    last=v
            if last is None:
                # Independent certificate check by pricing every bounded edge.
                assert required==margins(block,f)
                primal=sum(f[i]*cost[i] for i in f)
                dual=sum((-1 if u[0]=='A' else 1)*d[u]*k for u,k in required.items())
                dual+=sum(n*min(0,cost[i]+d[u]-d[v]) for i,u,v,n,_ in block)
                assert primal==dual
                return f,d
        for _ in d:
            last=prev[last][0]
        path=[]
        x=last
        while True:
            u,i,s,m=prev[x]
            path.append((i,s,m))
            x=u
            if x==last:
                break
        step=min(m for i,s,m in path)
        assert sum(cost[i]*s for i,s,m in path)<0 and step>=1
        for i,s,m in path:
            f[i]+=s*step


def dot(weights,f):
    return sum(w*h for w,h in zip(weights,f,strict=True))


def bound(rows,level,weights,sign=1):
    assert sign in (-1,1) and len(weights)==len(rows)
    mult=lcm(*(x.denominator for x in weights))
    cost=[int(sign*x*mult) for x in weights]
    result=[None]*len(rows)
    for block in groups(rows,level).values():
        f,d=optimum(block,cost)
        for i,h in f.items():
            result[i]=h
    return dot(weights,result),result


def interval(rows,level,weights):
    lo,lf=bound(rows,level,weights)
    hi,hf=bound(rows,level,weights,-1)
    center=dot(weights,[x[-1] for x in rows])
    assert lo<=center<=hi
    return lo,center,hi


def ranked(rows,k,by):
    counts=Counter()
    for x in rows:
        if x[2]:
            counts[x[by]]+=x[-2]
    choices={}
    for value,n in sorted(counts.items()):
        choices[value]=F(min(k,n),n)
        k-=min(k,n)
    assert k==0
    return [choices[x[by]] if x[2] else 0 for x in rows]


def criteria(rows,k):
    a=sum(x[-2] for x in rows if x[2])
    ab=[x[2]*x[4] for x in rows]
    disc=[x[2]*(1-x[4]) for x in rows]
    w_a,w_b=ranked(rows,k,3),ranked(rows,k,5)
    rand=[F(k*x[2],a) for x in rows]
    assert all(dot(w,[x[-2] for x in rows])==k for w in [w_a,w_b,rand])
    return dict(both=ab,disagreement=disc,A=w_a,B=w_b,uniform=rand,
                difference=[v-u for u,v in zip(w_a,w_b,strict=True)])


def analysis(rows):
    for tag,fn in [('all',lambda x:1),('A',lambda x:x[2]),('B',lambda x:x[4]),
                   ('both',lambda x:x[2]*x[4]),('A only',lambda x:x[2]*(1-x[4]))]:
        count,failed=[sum(x[j] for x in rows if fn(x)) for j in [-2,-1]]
        print(tag,count,failed,count-failed)
        if tag=='A':
            a,h=count,failed
    k=ceil(F(a,10))
    print('k',k,'required catches',max(0,ceil(F(10*h-a,9))))
    weights=criteria(rows,k)
    results={}
    for level in LEVELS:
        for name,w in weights.items():
            if level!='score' and name not in ('both','disagreement'):
                continue
            trio=interval(rows,level,w)
            results[level,name]=trio
            print(level,name,*trio)
    return results


if __name__=='__main__':
    rows=read()
    print('tasks, runs, rows',len(groups(rows,'task')),len(groups(rows,'run')),len(rows))
    analysis(rows)

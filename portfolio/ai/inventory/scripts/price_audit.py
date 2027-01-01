"""Separate verifier for the rounded graph inequalities in Theorem 14.

The plane search is shared. Here we reconstruct transitions by state value,
build forecast supports from all suffix maxima, and minimize each affine
residual by point evaluations on the vertices and extreme rays of the domain.
"""
from fractions import Fraction as F
import json
from pathlib import Path
if __package__:
    from . import price_turns as cert
else:
    import price_turns as cert


def audit(record,scale,steps):
    L,m,u,r=[record[key] for key in ('lead','grid','ticks','right')]
    assert L in (1,2) and r in (0,1) and m>0 and m%2==0
    assert scale==cert.Q and u>=0
    data=cert.graph(L,m,u,r)
    labels=cert.propose(data,L,steps)
    nodes={tuple(row[:2]):plane for row,plane in zip(data,labels,strict=True)}
    assert len(nodes)==len(labels)==record['nodes'] and (0,0) in nodes
    demand=[0,m//2,m//2,3*m]
    alphas=[]
    betas=[]
    gammas=[]
    transitions=0
    for (x,v),(a,b,c,e,h) in nodes.items():
        assert 0<=a<=scale and 0<=b<=scale
        if L==1:assert b==v==0
        # For each demand realization take an active affine piece of
        # terminal carry. At ties choose the first or last slope vector.
        choose=max if r else min
        terms=[]
        for d in demand:
            for t in demand:
                options=[(0,0,0)]
                if L==1:options.append((x-d,1,0))
                else:options.extend([(v-t,0,1),(x+v-d-t,1,1)])
                top=max(k for k,_,_ in options)
                terms.append(choose(k for k in options if k[0]==top))
        level,dx,dv=[sum(col) for col in zip(*terms,strict=True)]
        # Enumerate the adjacent order outcomes via distances on the grid.
        order=16*u-level
        lottery=range(order//16,-((-order)//16)+1)
        edges=[]
        hi=4*scale*level-64*h
        for d in demand:
            slope=choose(z for z in (0,1) if z*(x-d)==max(x-d,0))
            for issued in lottery:
                weight=16-abs(order-16*issued)
                assert 0<weight<=16
                child=(max(0,x-d)+issued,0) if L==1 else (max(0,x-d)+v,issued)
                assert child in nodes
                A,B,C,E,H=nodes[child]
                edges.append((d,slope,weight,*child,A,B,C,E))
                hi+=weight*H
        assert sum(edge[2] for edge in edges)==64
        transitions+=len(edges)
        gammas.append(hi)

        def residual(Z,i):
            X=int(i==1)*(L*m+Z)
            V=int(i==2)*(L*m+Z)
            # Direct substitution at a simplex corner. P is stored
            # relative to each node, unlike the first checker's planes.
            g=level+dx*(X-x)+dv*(V-v)
            value=64*g*scale-1024*(c+a*(X-x)+b*(V-v)+e*(Z-u))
            for d,i0,w,x0,v0,A,B,C,E in edges:
                future=16*Z-g
                j=16*i0*(X-d)
                Xnext,Vnext=(j+future,0) if L==1 else (j+16*V,future)
                cont=16*(C+E*(Z-u))+A*(Xnext-16*x0)+B*(Vnext-16*v0)
                value+=w*cont
            return value

        for i in range(L+1):
            intercept=residual(0,i)
            alphas.append(intercept)
            betas.append(residual(1,i)-intercept)
    assert F(min(alphas),1024*scale*m)==F(record['alpha'])
    assert F(min(betas),1024*scale)==F(record['beta'])
    assert F(max(gammas),64*scale*m)==F(record['upper'])
    return len(nodes),transitions,len(alphas)


def run(data):
    rows=[audit(graph,data['scale'],data['passes']) for graph in data['planes']]
    n,t,v=[sum(col) for col in zip(*rows,strict=True)]
    assert n==43981 and len(rows)==13
    return dict(graphs=len(rows),nodes=n,arcs_with_demand_repetition=t,
                vertices=v,recession_rays=v)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    here=Path(__file__).resolve().parents[1]
    data=json.loads((here/'evidence/price_turns.json').read_text())
    print(json.dumps(run(data),indent=2))

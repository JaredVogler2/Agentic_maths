"""Independent two-depth frontier test using integral minimum-cost flow.

The graph has arcs from the source to every row at its center capacity,
plus a bypass of total capacity r1 for positive row deviations. Analogous
arcs at the sink cover the second marginal. For total flow n these are
exactly the two TV restrictions in counts. Integrality of network flow
proves the integer optimum is valid even for arbitrary real joint laws.
"""
from collections import Counter, deque
from fractions import Fraction as F
from itertools import product
from random import Random

def mincost(q,radii,b):
    first,second=q;n=sum(first);k=len(first)
    source,sink,t0,t1=range(2*k,2*k+4)
    size=2*k+4
    G=[[] for i in range(size)]
    def add(u,v,cap,cost=0):
        if not cap:return
        a=[v,cap,cost,None]; c=[u,0,-cost,a]; a[-1]=c
        G[u].append(a);G[v].append(c)
    add(source,t0,radii[0]);add(t1,sink,radii[1])
    for i in range(k):
        add(source,i,first[i]);add(t0,i,n)
        add(k+i,sink,second[i]);add(k+i,t1,n)
        for j in range(k):
            cost=int(i<len(b))+(int(j<b[i]) if i<len(b) else 0)
            add(i,k+j,n,cost)
    # Successive minimum-cost integer augmentations via shortest residual paths.
    mass=value=0
    while mass<n:
        dist=[10**6]*size;dist[source]=0
        prev=[None]*size
        queue=deque([source]);queued={source}
        while queue:
            i=queue.popleft();queued.remove(i)
            for e in G[i]:
                j,cap,cost,_=e
                if cap and dist[j]>dist[i]+cost:
                    dist[j]=dist[i]+cost;prev[j]=e
                    if j not in queued:queued.add(j);queue.append(j)
        assert prev[sink] is not None
        edges=[];j=sink
        while j!=source:
            edges.append(prev[j]);j=prev[j][-1][0]
        push=min(n-mass,*(e[1] for e in edges))
        for e in edges:e[1]-=push;e[-1][1]+=push
        mass+=push;value+=push*dist[sink]
    return F(value,n)

def run():
    if not __debug__:raise RuntimeError("Run without -O.")
    rng=Random(242631)
    totals=Counter()
    for k in range(1,7):
        n=8
        B=k+k*k if k<=4 else 8
        trees=[(t+sum(b),b) for t in range(k+1) for b in product(range(k+1),repeat=t) if t+sum(b)<=B]
        for case in range(8):
            a=[0]*(k+1);b=[0]*(k+1)
            for i in range(n):
                a[rng.randrange(k+1)]+=1;b[rng.randrange(k+1)]+=1
            if case==0:a=[n]+[0]*k;b=[n]+[0]*k
            if case==1:a=[0]*(k-1)+[n,0];b=[n]+[0]*k
            if case==2:a=[n-2,2]+[0]*(k-1);b=[n-1,1]+[0]*(k-1)
            q=(a,b)
            zero={tree:mincost(q,[0,0],tree) for m,tree in trees}
            for rr,ss in ((1,0),(0,1),(2,0),(0,2),(1,1),(3,1),(1,3),(3,3),(7,2),(8,0)):
                x,y=F(rr,n),F(ss,n)
                val={T:mincost(q,[rr,ss],T) for c,T in trees}
                totals['exact TV network solves']+=len(val)
                for T,w in val.items():
                    z=F(sum(a[:len(T)]),n)
                    assert w==max(F(0),z-x)+max(F(0),zero[T]-z-x-y)
                for budget in range(B+1):
                    root=(0,)*min(budget,k)
                    alpha=zero[root];v=max(zero[T] for c,T in trees if c<=budget)
                    current=max(val[T] for c,T in trees if c<=budget)
                    assert current==max(F(0),alpha-x)+max(F(0),v-alpha-x-y)
                    if x+y<=v-alpha:
                        for c,T in trees:
                            if c<=budget and zero[T]==v:
                                assert val[T]==current
                                totals['individual nominal optima retained']+=1
                    if x+y>=v-alpha:
                        assert val[root]==current
                    totals['budget cases']+=1
                    totals['positive switch ties']+=int(x+y==v-alpha>0)
                    totals['strict deep wins']+=int(x+y<v-alpha)
                    totals['strict root side']+=int(x+y>v-alpha)
    keys=['exact TV network solves','budget cases','individual nominal optima retained',
          'positive switch ties','strict deep wins','strict root side']
    assert [totals[k] for k in keys]==[107440,4960,125361,310,1490,3160]
    return ''.join(key+' '+str(totals[key])+'\n' for key in keys)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    print(run(),end='')

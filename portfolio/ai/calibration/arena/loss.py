"""Exact bounds on disagreement conditional on preserving every candidate's total."""
from collections import defaultdict
from itertools import product
import json
from flow import BASE, Graph


def frontier(rows):
    # Per pair, collect extremal disagreement counts at each attainable half-point sum.
    f = {0:(0,0)}
    for h,choices in rows:
        new = {}
        for s,(a,b) in f.items():
            for r in choices:
                p,q = new.get(s+r,(a+2,-1))
                new[s+r] = (min(p,a+int(h!=r)),max(q,b+int(h!=r)))
        f = new
    return f


def export(size, judges, votes):
    selected = json.loads((BASE/f'arena_{size}_selection.json').read_bytes())['judges']
    ids = {s:i for i,s in enumerate(sorted({s for _,u,v,_,_ in votes for s in (u,v)}))}
    for name,subset in [('all',judges),('small',selected)]:
        S = [judges.index(z) for z in subset]
        pairs = defaultdict(list)
        for _,u,v,h,w in votes:
            choices = {2 if w[i]==4 else int(w[i]>0) for i in S}
            pairs[ids[u],ids[v]].append((h//2,choices))
        table = []
        for (u,v),t in sorted(pairs.items()):
            f = frontier(t)
            # Sparse pair frontiers, independent of question order.
            table.append([u,v, sum(h for h,_ in t), len(t), [[r,*f[r]] for r in sorted(f)]])
        yield f'arena_{size}_{name}_frontier.json',json.dumps(table,separators=(',',':'))+'\n'


def parity_correction(m, edges):
    # Components of pairs admitting both parities at the minimum reduced cost.
    comps = [{i} for i in range(m)]
    net = [0]*m
    for u,v,h,rs in edges:
        net[u] += rs[0]-h
        net[v] -= rs[0]-h
        if len(set(r%2 for r in rs))>1:
            a = next(x for x in comps if u in x)
            b = next(x for x in comps if v in x)
            if a != b:
                comps.remove(b)
                a.update(b)
    odd = [sorted(z) for z in comps if sum(net[v] for v in z)%2]
    assert len(odd)%2 == 0
    return odd


def locally_impossible(m, edges):
    # local consistency of the zero-charge choices
    options=[set(r-h for r in values) for u,v,h,values in edges]
    for _ in range(1+sum(map(len,options))):
        changed=False
        for i in range(m):
            ar=[(e,1 if i==u else -1) for e,(u,v,_,_) in enumerate(edges) if u==i or v==i]
            lo=sum(min(s*r for r in options[e]) for e,s in ar)
            hi=sum(max(s*r for r in options[e]) for e,s in ar)
            if not lo <= 0 <= hi:return True
            for e,s in ar:
                a,b=min(r*s for r in options[e]),max(r*s for r in options[e])
                k={r for r in options[e] if lo-a<=-r*s<=hi-b}
                if not k:return True
                changed |= k!=options[e]
                options[e]=k
        if not changed:return False
    raise AssertionError("expected strict decrease of finite support")


def verify(size,subset,sign):
    table = json.loads((BASE/f'arena_{size}_{subset}_frontier.json').read_bytes())
    cert = json.loads((BASE/f'arena_{size}_loss.json').read_bytes())[subset+str(sign)]
    m = Graph(size).m
    prices = cert['prices']
    assert len(prices)==m and all(type(x) is int for x in prices)
    vector = cert['half_points']
    assert len(vector)==len(table)
    d = [0]*m
    cost=bound=0
    edges = []
    for (u,v,h,n,f),r in zip(table,vector):
        assert 0 <= u < v < m and 0 <= h <= 2*n
        assert all(0 <= a <= b <= n and 0 <= y <= 2*n for y,a,b in f)
        values = {y:(a if sign==1 else -b) for y,a,b in f}
        d[u]+=r-h
        d[v]-=r-h
        cost+=values[r]
        reduced = {y:2*z-(prices[u]-prices[v])*(y-h) for y,z in values.items()}
        t = min(reduced.values())
        bound+=t
        edges.append((u,v,h,[y for y,z in reduced.items() if z==t]))
    assert not any(d)
    if (size,subset,sign)==("140k","small",1):
        triangle = {4,6,38}
        inside = {}
        outside = {v:0 for v in triangle}
        for u,v,h,rs in edges:
            if u in triangle and v in triangle:
                inside[u,v] = sorted(r-h for r in rs)
            elif u in triangle:
                outside[u] += max(rs)-h
            elif v in triangle:
                outside[v] += h-min(rs)
        assert inside=={(4,6):[-1,1,3], (4,38):list(range(-8,-2)), (6,38):[-2,0,2]}
        assert outside=={4:6, 6:4, 38:-10}
        assert not any(x+y+6>=0 and -x+z+4>=0 and -y-z>=10
                       for x,y,z in product(inside[4,6],inside[4,38],inside[6,38]))
    odd = parity_correction(m,edges)
    extra = len(odd)//2
    if not extra and 2*cost>bound:
        extra = int(locally_impossible(m,edges))
    rounded = -((-(bound+extra))//2)
    assert cost == rounded, (size,subset,sign,cost,bound,odd,rounded)
    return sign*cost,bound,extra


def test_frontier():
    possibilities = [(h,tuple(i for i in range(3) if b&(1<<i))) for h in range(3) for b in range(1,8)]
    n = 0
    for entries in product(possibilities,repeat=3):
        values = defaultdict(list)
        for y in product(*(w for _,w in entries)):
            values[sum(y)].append(sum(h!=j for j,(h,_) in zip(y,entries)))
        assert frontier(entries)=={x:(min(r),max(r)) for x,r in values.items()}
        n += 1
    return n

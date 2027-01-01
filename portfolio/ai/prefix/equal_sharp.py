"""Independent tests of the sharp equal-height argument. Python 3.10+, stdlib.

Use exact fractions except for testing the pooled-block value, whose square
roots are evaluated by Decimal at 50 digits. The tests do not prove the limit.
"""
from collections import Counter
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from random import Random
import json

out = Counter()
rng = Random(90503)


def dec(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def pos(x):
    return max(0, x)


def bernstein():
    # Compute coefficients by exact interpolation in the Bernstein basis.
    k = Q(123, 2000)
    assert (225*k)**2 < 192
    rows = {}
    for l in (5, 4, 3, 2):
        lo, hi = max(3*k, Q(4,l*(l+1))), min(1,Q(4,l*(l-1)))
        matrix = []
        for i in range(5):
            y = Q(i,4)
            a = lo+(hi-lo)*y
            p = Q(1,l)+(l-1)*a/4
            b = [p-j*a/2 for j in range(l)]
            assert min(b)>=0 and p-l*a/2<=0 and sum(b)==1
            margin = 2*p+a-sum(u*u for u in b)+k/a-1-(a/k-3)*p*p/8
            matrix.append([comb(4,j)*y**j*(1-y)**(4-j) for j in range(5)]
                          +[8*k*a*margin])
        for i in range(5):
            pivot = matrix[i][i]
            assert pivot
            matrix[i] = [x/pivot for x in matrix[i]]
            for j in range(5):
                if j != i:
                    pivot = matrix[j][i]
                    matrix[j] = [x-pivot*y for x,y in zip(matrix[j],matrix[i])]
        values = [int((100000*row[-1])//1) for row in matrix]
        assert min(values)>0
        rows[l] = values
        out['bernstein_coefficients'] += 5
    return rows


def scalar_d():
    # Exact integer version of (D) on the 65^3 grid.
    n = 64
    for g,z,v in product(range(n+1),repeat=3):
        m=min(g,z)
        lhs = (4*g*(2*n-g)*n*n - m*(2*n-m)*(n+v)**2
               +4*pos((n-z)**2*v*v - n*n*pos(v-m)**2))
        # lhs has scale 4 n^4. Complete the test after scaling by 8 n^4
        # and then by n^2 or v^2 according to which minimum is active.
        diff = 2*lhs-3*(n**4-(n-g)**4)
        if z*v<=g*n:
            margin=diff*n*n+3*v*v*(n**4-(n-z)**4)
        else:
            margin=diff*v*v+3*n*n*(v**4-(v-g)**4)
        assert margin>=0, (g,z,v)
        out['adjacent_inequalities']+=1


def scalar_tests():
    for _ in range(1300):
        m=rng.randint(1,25)
        h=Q(rng.randint(1,20),48)
        b=Q(rng.randint(1,50),60)
        p=Q(rng.randint(1,24),24)
        g=[Q(rng.randrange(16),16) for j in range(m)]
        t=[y*(2-y) for y in g]
        d=[min(v,w) for v,w in zip(t,t[1:])]
        u=[p]
        for gap in d:
            u.append(pos(u[-1]-h*(1-gap)))
        costs=[Q(rng.randrange(50)) for j in range(m)]
        if not sum(costs): costs[0]=1
        x=[z/sum(costs) for z in costs]
        s=sum(z*z for z in x)
        static=sum(pos(p-i*h)**2 for i in range(50))
        disk=sum(gap*(a+c)**2/4 for gap,a,c in zip(d,u,u[1:]))
        assert sum(w*w for w in u)<=static+disk
        # J by grouping pairs according to their earlier height, R from explicit merging on the intervals.
        layers=sorted(set(t))
        J=sum((sum(a for a,w in zip(x,t) if w>=z)**2
              -sum(a for a,w in zip(x,t) if w>z)**2)/(1-z) for z in layers)
        R=Q(0)
        cut=sorted({0,*t,1})
        for lo,hi in zip(cut,cut[1:]):
            rank=1
            for i,xx in enumerate(x):
                if i and not (t[i]>lo and t[i-1]>lo):
                    rank+=1
                R+=rank*(hi-lo)*xx
        assert R==sum(xx*(i+1-sum(d[:i])) for i,xx in enumerate(x))
        assert (225*(1-s)**2)**2 <= 3*(32*R*J)**2
        lhs=sum((a-c)**2 for a,c in zip(x,u))+b*(J-1)
        assert lhs>=disk-pos(1/b-3)*u[0]**2/8
        out['ordered_lists']+=1
        out['terminals_in_ordered_lists']+=m


def pressure_tests():
    # Integrate P exactly in the changed coordinate g=1-sqrt(1-t).
    # Within each interval between successive caps, P is the larger
    # of a constant (already capped) and a line through the origin.
    for _ in range(800):
        m=rng.randrange(1,22)
        u=sorted([Q(rng.randrange(20),19) for j in range(m)],reverse=True)
        g=[Q(rng.randrange(21),20) for j in range(m)]
        T=lambda a: a*(2-a)
        F=lambda a: 3*(1-(1-a)**4)/8
        disks=sum(T(min(v,w))*(l+r)**2/4 for l,r,v,w in zip(u,u[1:],g,g[1:]))
        charge=Q(0)
        knots=sorted({Q(0),Q(1),*g})
        for a,b in zip(knots,knots[1:]):
            const=max((x*h for x,h in zip(u,g) if h<=a),default=Q(0))
            slope=max((x for x,h in zip(u,g) if h>=b),default=Q(0))
            if slope>0 and slope*b>const:
                charge+=slope*slope*(F(b)-F(max(a,const/slope)))
        bound=sum(x*x*(F(h)-F(min(h,xx*hh/x)))
                  for x,h,xx,hh in zip(u,g,[Q(0),*u],[Q(0),*g]) if x)
        reward=sum(x*x-pos(x-max(y*min(v,w) for y,w in zip(u,g)))**2
                   for x,v in zip(u,g))
        assert charge<=bound<=reward-disks
        assert 8*charge<=3*u[0]**2
        out['dual_integrals']+=1


def value(a, q):
    # Exhaust all contiguous partitions into constant reciprocal heights.
    # This is independent of an adjacent-block pooling implementation.
    r=[Q(1),*q]
    drops=[v*v-w*w for v,w in zip(r,r[1:])]
    assert min(a)>0 and min(drops)>=0 and sum(drops)==1
    m=len(a)
    vals=[]
    for mask in range(1<<(m-1)):
        ends=[0]+[i for i in range(1,m) if mask & (1<<(i-1))]+[m]
        last=None
        cost=Decimal(0)
        for i,j in zip(ends,ends[1:]):
            den,num=sum(a[i:j]),sum(drops[i:j])
            ratio=num/den
            if last is not None and ratio>last:
                break
            last=ratio
            cost+=dec(den*num).sqrt()
        else:
            vals.append(cost)
    return min(vals)


def concavity_tests():
    for _ in range(300):
        n=rng.randrange(2,8)
        a=[Q(rng.randrange(1,21),10) for j in range(n)]
        x,y=[[*sorted([Q(rng.randrange(11),10) for j in range(n-1)],reverse=True),Q(0)]
             for k in range(2)]
        v,w=value(a,x),value(a,y)
        for k in [1,2,3]:
            r=Q(k,4)
            z=[r*i+(1-r)*j for i,j in zip(x,y)]
            y0=value(a,z)
            assert y0+Decimal('1e-40')>=dec(r)*v+dec(1-r)*w
            out['value_concavity_tests']+=1


def one_tree(n,H,case):
    # Rooted tree via random partitions, unary branches and ties allowed.
    nodes=[]
    def rec(h, leaves, parent=None):
        v=len(nodes)
        u={'h':h,'leaves':leaves,'p':parent,'ch':[],'x':Q(len(leaves),n)}
        nodes.append(u)
        if h<H:
            if h==H-1 or case==0:
                d=len(leaves)
            elif case==1 and h==0:
                d=1
            else:
                d=rng.randint(1,min(6,len(leaves)))
            bar=sorted([0,len(leaves),*rng.sample(range(1,len(leaves)),d-1)])
            for a,b in zip(bar,bar[1:]):
                h1=H if b==a+1 else rng.randint(h+1,H-1)
                u['ch'].append(rec(h1,leaves[a:b],v))
        u['work']=sum(nodes[j]['work'] for j in u['ch'])
        if v:
            u['work']+=h-nodes[parent]['h']
        return v
    rec(0,list(range(n)))
    W=nodes[0]['work']
    def sibling(v,y):
        return sum(2*min(nodes[i]['x']*nodes[j][y],nodes[j]['x']*nodes[i][y])
                   for i,j in combinations(nodes[v]['ch'],2))
    for v,u in reversed(list(enumerate(nodes))):
        u['orig']=Q(u['work'],W)
        u['small']=u['x']**2*W<H
        u['remain']=u['orig'] if u['small'] else sum(nodes[j]['remain'] for j in u['ch'])
    old=sum(sibling(v,'orig') for v in range(len(nodes)))
    cut=sum(sibling(v,'remain') for v,u in enumerate(nodes) if not u['small'])
    assert 0<=cut<=old and (old-cut)**2*W<=9*H
    # Compute the largest admissible activations. They weakly dominate
    # those obtained by scaling children, since every scaled activation
    # satisfies both the parent cap and the unscaled ratio cap.
    starts=[]
    gain=Q(0)
    for v,u in enumerate(nodes):
        if v and nodes[u['p']]['small']:
            continue
        if u['small']:
            starts.append(v)
            continue
        prob=Q(1) if not v else nodes[u['p']]['act']
        u['act']=min(prob,u['remain']/u['x'])
        gain+=u['act']*(u['x']**2-sum(nodes[j]['x']**2 for j in u['ch']))
    assert gain>=cut
    order=list(range(n))
    rng.shuffle(order)
    cap=rng.randint(1,n)
    raw=[]
    for h in range(H):
        mapping={i:v for v,u in enumerate(nodes)
                 if v and nodes[u['p']]['h']<=h<u['h'] for i in u['leaves']}
        rank=0
        pre=None
        ranks={}
        for i in order:
            if pre!=mapping[i]:
                rank+=1
                pre=mapping[i]
            ranks[i]=rank
        clipped={i:min(cap,r) for i,r in ranks.items()}
        k=len(set(mapping.values()))
        assert sum(ranks.values())-sum(clipped.values())>=Q(k**2,2)-cap*k
        raw.append((ranks,clipped))
    breaks=sorted({Q(0),Q(1),*(u['act'] for u in nodes if 'act' in u)})
    egain=Q(0)
    eq=[Q(0)]*H
    for lo,hi in zip(breaks,breaks[1:]):
        z=(hi+lo)/2
        def prune(v):
            u=nodes[v]
            if 'act' in u and u['act']>=z:
                return [j for w in u['ch'] for j in prune(w)]
            return [v]
        frontier=prune(0)
        assert sum(nodes[j]['x'] for j in frontier)==1
        first=lambda v:min(order.index(i) for i in nodes[v]['leaves'])
        frontier.sort(key=first)
        parent_height=lambda v:nodes[nodes[v]['p']]['h'] if v else 0
        egain+=(hi-lo)*(1-sum(nodes[v]['x']**2 for v in frontier))
        for h in range(H):
            eq[h]+=(hi-lo)*sum(nodes[v]['x'] for v in frontier if parent_height(v)>h)
        for j in (0,H//2,H-1):
            keep=[v for v in frontier if parent_height(v)<=j][:cap]
            for h,(ranks,clipped) in enumerate(raw):
                r=0
                pre=None
                for v in keep:
                    if pre is None or min(parent_height(pre),parent_height(v))<=h:
                        r+=1
                    assert all(r<=clipped[i] for i in nodes[v]['leaves'])
                    pre=v
                if h>=j:
                    for v in frontier:
                        if v not in keep and parent_height(v)<=j:
                            assert all(clipped[i]==cap for i in nodes[v]['leaves'])
                out['pruned_cut_tests']+=1
        out['prunings']+=1
    assert egain==gain
    for h in range(H):
        pending=sum(nodes[v]['remain'] for v in starts if nodes[nodes[v]['p']]['h']>h)
        assert eq[h]<=pending
        out['pending_cut_tests']+=1
        out['strict_pending_majorizations']+=int(eq[h]<pending)
    out['trees']+=1
    out['strict_gain_majorizations']+=int(gain>cut)


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions are required')
    getcontext().prec=50
    result={'bernstein_floors':bernstein()}
    scalar_d()
    scalar_tests()
    pressure_tests()
    concavity_tests()
    for n in [3,4,7,12,28,56]:
        for H in [2,4,8,12]:
            for case in range(20):
                one_tree(n,H,case)
    result.update(out)
    print(json.dumps(result,indent=2,sort_keys=True))

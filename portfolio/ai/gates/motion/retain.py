"""How much credit can the better raw arm retain under a reversal?"""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import accumulate
import csv,io,json
if __package__:
    from . import caps
else:
    import caps


def table2(points):
    """For each exact B count, a maximum A count and a way to recover it.

    points is a list of (x,y,arm) triples, with arms 0 and 1. Smaller
    resources are better. Labels with the same coordinates move together.
    """
    xs=sorted({x for x,y,a in points})
    ys=sorted({y for x,y,a in points})
    P={(x,y):[0,0] for x,y,a in points}
    for x,y,k in points:
        P[x,y][k]+=1
    width=len(ys)+1
    m=0
    old=[[0] for _ in range(width)]
    layers=[]
    for x in reversed(xs):
        # Lower x may take at least as many y levels as higher x.
        m+=sum(P.get((x,y),(0,0))[1] for y in ys)
        current=[]
        prev=[-1]*(m+1)
        layer=[]
        a=b=0
        for j in range(width):
            if j:
                u,v=P.get((x,ys[j-1]),(0,0))
                a+=u
                b+=v
            opt=prev[:]
            choose=bytearray(len(opt))
            for c,z in enumerate(old[j],b):
                if z>=0 and z+a>opt[c]:
                    opt[c]=z+a
                    choose[c]=1
            current.append(opt)
            layer.append((choose,b))
            prev=opt
        old=current
        layers.append(layer)
    def witness(b):
        j=len(ys)
        out=[]
        for x,layer in zip(xs,reversed(layers)):
            while not layer[j][0][b]:
                j-=1
                assert j>=0
            out.append([x,ys[j-1] if j else None])
            b-=layer[j][1]
        assert b==0
        return out
    return {j:x for j,x in enumerate(old[-1]) if x>=0},witness


def hull(values):
    z=[]
    for b,a in sorted(values.items()):
        while len(z)>=2:
            (x,y),(r,s)=z[-2:]
            if (s-y)*(b-r)>(a-s)*(r-x):break
            z.pop()
        z.append((b,a))
    return z


def outcome(vals,witness,g=1):
    """The best B retention at lead >=g, for pure and fractional credit."""
    feasible=[b for b,a in vals.items() if a-b>=g]
    if not feasible:
        return None
    pure=max(feasible)
    assert vals[max(vals)]-max(vals)<g
    H=hull(vals)
    for (b,a),(y,x) in zip(H,H[1:]):
        if a-b>=g>x-y:
            mix=F(a-b-g,(a-b)-(x-y))
            retained=b+(y-b)*mix
            assert y>b and a-b>x-y
            # Supporting line verified over all retained-B values.
            assert all((v-a)*(y-b)<=(x-a)*(u-b) for u,v in vals.items())
            assert retained+g==a+(x-a)*mix
            assert retained>=pure
            return dict(single=[vals[pure],pure],high=[a,b],low=[x,y],
                        p_low=str(mix),expected_B=str(retained),
                        rules={u:witness(v) for u,v in [('single',pure),('high',b),('low',y)]})
    raise ValueError('No supporting segment.')


def scalar(p,pair,k):
    vals={}
    at={}
    for c,x,y in caps.curve(p,pair,k):
        if y not in vals or vals[y]<x:
            vals[y]=x
            at[y]=c
    return vals,at.__getitem__


def two(p,pair):
    return [(r[t]['calls'],r[t]['steps'],u) for u,t in enumerate(pair)
            for r in p if r[t]['success']]


def rect(points):
    # Sweep one-coordinate upper limits. Fill both columns cumulatively.
    xs=sorted({x for x,y,k in points})
    ys=sorted({y for x,y,k in points})
    a=Counter()
    b=Counter()
    vals={0:0}
    at={0:[0,0]}
    for x in xs:
        for u,v,k in points:
            if u==x:
                (a,b)[k][v]+=1
        l=r=0
        for y in ys:
            l+=a[y]
            r+=b[y]
            if l>vals.get(r,-1):
                vals[r]=l
                at[r]=[x,y]
    return vals,at.__getitem__


def run():
    p=caps.load()
    buf=io.StringIO()
    put=csv.writer(buf,lineterminator='\n').writerow
    put(['pair','type','right','max_left'])
    out={}
    for pair in caps.PAIRS:
        rec=out[pair]={}
        points=two(p,pair)
        for k in ('calls','steps','wall_ms','box','monotone'):
            if k=='box':
                z,policy=rect(points)
            elif k=='monotone':
                z,policy=table2(points)
            else:
                z,policy=scalar(p,pair,k)
            rec[k]=outcome(z,policy)
            for y,x in sorted(z.items()):
                put([pair,k,y,x])
    return {'retained.csv':buf.getvalue(),
            'rules.json':json.dumps(out,sort_keys=True,indent=1)+'\n'}


if __name__=='__main__':
    print(run()['rules.json'],end='')

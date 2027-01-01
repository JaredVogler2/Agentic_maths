"""Cross-check with a compressed trie of membership sets and explicit tick tests."""
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
import json
if __package__:
    from . import sharing
else:
    import sharing


def tree(a,h,B):
    # One positive weight per compressed edge. Bit i marks a descendant.
    n=len(a)
    edges=Counter()
    def split(lo,hi,top):
        assert lo<hi
        if hi-lo==1:
            depth=a[lo]//B
        else:
            depth=min(h[lo+1:hi])
        assert depth>=top
        if depth>top:edges[(1<<hi)-(1<<lo)]+=depth-top
        if hi-lo==1:return
        left=lo
        for j in range(lo+1,hi):
            if h[j]==depth:
                split(left,j,depth)
                left=j
        split(left,hi,depth)
    split(0,n,0)
    for i in range(n):
        assert sum(w for mask,w in edges.items() if mask>>i&1)==a[i]//B
    return list(edges.items())


def compute(a,d,h,B=16):
    """Build the nominal live set. For each possible extension, add only
    previously unused branches. Evaluate every single-omission pressure.
    """
    n=len(a)
    edges=tree(a,h,B)
    cap=[0]*4
    best=[0]*4
    after=[[0]*n for _ in range(4)]
    for t in sorted(set(d)|{u+1 for u in d}):
        keep=[i for i in range(n) if d[i]>=t]
        live=sum(1<<i for i in keep)
        returns=[i for i in range(n) if d[i]==t-1]
        for j in [-1]+returns:
            group=keep if j<0 else keep+[j]
            mask=live if j<0 else live|(1<<j)
            if not group:continue
            private=[0]*n
            unique=[0]*n
            shared=0
            for labels,w in edges:
                intersection=labels&mask
                if intersection:
                    shared+=w
                    if intersection.bit_count()==1:unique[intersection.bit_length()-1]+=w
            full=sum(a[i]//B for i in group)
            for offset in (0,1):
                for i in group:private[i]=(a[i]%B+t-1-offset)//B+1
                residual=sum(private)
                for z,pages in enumerate([full+residual,shared+residual]):
                    k=2*offset+z
                    if j<0:cap[k]=max(cap[k],pages)
                    best[k]=max(best[k],pages)
                    if j<0 or pages<=cap[k]:continue
                    # Explicitly compute the peak remaining after each
                    # possible omission. Inactive jobs save no pages.
                    mem=after[k]
                    for i in range(n):
                        saved=(unique[i] if z else a[i]//B)+private[i] if mask>>i&1 else 0
                        if pages-saved>mem[i]:mem[i]=pages-saved
    return tuple((cap[k],best[k],sum(1<<j for j,s in enumerate(after[k]) if s<=cap[k]))
                 for k in range(4))


def direct(paths,residual,d,B):
    """Build literal page sets on every tick and every possible overrun."""
    n=len(paths)
    bits=(1<<n)-1
    full=[0]*4
    worst=[0]*4
    allow=[bits]*4
    for j in range(-1,n):
        for t in range(1,max(d)+2):
            active=[i for i,u in enumerate(d) if u+(i==j)>=t]
            for mode in (0,1):
                for sh in (0,1):
                    z=2*mode+sh
                    pages=[set() for i in paths]
                    for i in active:
                        if sh:
                            pages[i].update((-1,paths[i][:k+1]) for k in range(len(paths[i])))
                        tail=(residual[i]+t-mode+B-1)//B
                        pages[i].update((i,k) for k in range(tail+len(paths[i])*(1-sh)))
                    cost=len(set().union(*pages))
                    if j<0:full[z]=max(full[z],cost)
                    worst[z]=max(worst[z],cost)
                    if j!=-1 and cost>full[z]:
                        for k in range(n):
                            if len(set().union(*(p for i,p in enumerate(pages) if i!=k)))>full[z]:
                                allow[z]&=~(1<<k)
    return tuple(zip(full,worst,allow))


def tiny():
    counts=Counter()
    def check(p,v,d,B):
        def common(x,y):
            n=0
            for a,b in zip(x,y):
                if a!=b:return n
                n+=1
            return n
        h=[0]+[common(x,y) for x,y in zip(p,p[1:])]
        a=[len(x)*B+y for x,y in zip(p,v)]
        assert min(a)>0 and list(p)==sorted(p)
        z=direct(p,v,d,B)
        assert z==compute(a,d,h,B)==sharing.events(a,d,h,B),(p,v,d,B,z)
        counts['cases']+=1
        for i,(s,w,m) in enumerate(z):
            counts['positive_'+str(i)]+=int(w>s)
            counts['two_'+str(i)]+=int(m==0)
    for p in [((),(1,),(1,1)),((0,0),(0,0),(1,)),((0,),(0,0),(0,0))]:
        for d in product((1,2,3),repeat=3):
            for v in product((0,1,2),repeat=3):
                if p[0] or v[0]:check(p,v,d,3)
    rng=Random(12017)
    for _ in range(300):
        B=rng.randint(1,5)
        n=rng.randint(1,7)
        p=sorted(tuple(rng.randrange(2) for _ in range(rng.randrange(1,6))) for i in range(n))
        v=[rng.randrange(B) for _ in range(n)]
        d=[rng.randrange(1,9) for _ in range(n)]
        check(p,v,d,B)
    return dict(counts)


def test(folder=sharing.BASE):
    assert tiny()==json.loads((folder/'unrolled.json').read_text())
    assert sharing.report(folder,compute)==json.loads((folder/'shared.json').read_text())
    print('PASS compressed prefix tree, explicit deletions, direct tick simulation')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python with assertions enabled.')
    test()

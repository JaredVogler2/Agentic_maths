"""One-percent work allowance. Independent Python code and audit of compiled schedules."""
from collections import defaultdict
from fractions import Fraction
from gzip import open as gzopen
from hashlib import sha256
from itertools import combinations, zip_longest

from reference import construct, score
from trace_summary import EVIDENCE


def block_exchange(h,L):
    n=len(h)
    order=construct(h,L,Fraction(0))
    W,D=score(h,L,order)
    first=current=D,W
    steps=0
    for run in range(n):
        candidates=[]
        for i,j,k in combinations(range(n+1),3):
            perm=order[:i]+order[j:k]+order[i:j]+order[k:]
            w,v=score(h,L,perm)
            if v<current[0] and 100*w<=101*W:
                candidates.append((v,w,i,j,k,perm))
        if not candidates:
            break
        winner=min(candidates)
        current=winner[:2]
        order=winner[-1]
        steps+=1
        if steps==1:
            first=current
    return (D,W,*first,*current,steps)


def empty():
    return dict(windows=0,opportunities=0,possible=0,
                one_exact=0,one_saved=0,last_exact=0,last_saved=0,
                one_better=0,last_better=0,one_extra=0,last_extra=0,
                max_moves=0,moved=0,worst_miss=None,worst_index=None)


def add(m,i,oracle,x):
    W,D,O,H,U,V,S=oracle
    d,w,first,a,last,b,k=x
    assert (w,d)==(W,D) and U<=last<=first<=D
    assert W<=a and W<=b and 100*max(a,b)<=101*W
    assert (k==0)==(D==first) and (k<=1)==(first==last)
    m['windows']+=1
    if U==D:
        return
    m['opportunities']+=1
    m['possible']+=D-U
    m['one_exact']+=first==U
    m['one_better']+=first<D
    m['one_saved']+=D-first
    m['one_extra']+=a-W
    m['last_exact']+=last==U
    m['last_better']+=last<D
    m['last_saved']+=D-last
    m['last_extra']+=b-W
    m['max_moves']=max(m['max_moves'],k)
    m['moved']+=k
    old=m['worst_miss']
    if old is None or old[1]*last>old[0]*U:
        m['worst_miss']=[last,U]
        m['worst_index']=i


def stats(name,res):
    groups=defaultdict(empty)
    digest=sha256()
    with gzopen(EVIDENCE/(name+'.txt.gz'),'rb') as f, \
         gzopen(EVIDENCE/(name+'_costs.txt.gz'),'rb') as answers:
        for i,(source,costs,line) in enumerate(zip_longest(f,answers,res),1):
            assert line and costs and source
            digest.update(line)
            n,overlap,separate=map(int,source.split(maxsplit=3)[:3])
            oracle=tuple(map(int,costs.split()))
            x=tuple(map(int,line.split()))
            assert 0<=x[-1]<=n
            add(groups[f'{n}_all'],i,oracle,x)
            if separate and overlap:
                add(groups[f'{n}_concurrent_distinct'],i,oracle,x)
    return dict(result_hash=digest.hexdigest(),groups=dict(groups))

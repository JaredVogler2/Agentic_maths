"""Exact selector checks with common pair histograms and a fitted tie parameter.

With --source-dir or --fetch, additionally recompute the human tie totals and
all local disagreement intervals from the public source. No optimization needed.
"""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter, defaultdict
import csv
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'evidence'
CERT=BASE/"histogram.json"


def options(records):
    # Loss, tie and win for the first candidate. Counts in the dictionary key.
    # Start from the empty schedule and extend by one recorded vote.
    f={(0,0,0):(0,0)}
    for h,allowed in records:
        g={}
        for counts,(lo,hi) in f.items():
            for j in allowed:
                a,b,c=counts
                y=(a+(j==0),b+(j==1),c+(j==2))
                l,u=g.get(y,(10**9,-1))
                inc=int(j!=h)
                g[y]=(min(l,lo+inc),max(u,hi+inc))
        f=g
    return f


def raw(size,source):
    from extract_arena import load
    judges,rows=load(size,source)
    names=sorted({x for _,a,b,h,votes in rows for x in (a,b)})
    by_pair=defaultdict(list)
    tie=[0]*len(names)
    for _,a,b,h,votes in rows:
        i,j=names.index(a),names.index(b)
        if h==2:
            tie[i]+=1
            tie[j]+=1
        allowed={2 if z==4 else int(z>0) for z in votes}
        by_pair[i,j].append((h//2,allowed))
    return tie,by_pair


def cost(uv,counts,p,m):
    i,j=uv
    a,b,c=counts
    return p[i]*(2*c+b)+p[j]*(2*a+b)+b*(p[m+i]+p[m+j]+p[2*m])


def local_bound(uv,opts,scale,p,m):
    return max(scale*(u-l)-cost(uv,counts,p,m) for counts,(l,u) in opts.items())


def verify(size,data,check=False,source=None):
    # Identify the schedule from the existing aggregate point table.
    with (BASE/f'arena_{size}_ties.csv').open(encoding='utf8') as f:
        rows=list(csv.reader(f))[1:]
    names=sorted({x for row in rows for x in row[:2]})
    n=len(names)
    sizes={}
    human=[0]*n
    degree=[0]*n
    for a,b,count,h,*_ in rows:
        i,j=names.index(a),names.index(b)
        assert int(h)%2==0
        count=int(count)
        sizes[i,j]=count
        human[i]+=int(h)//2
        human[j]+=count*2-int(h)//2
        degree[i]+=count
        degree[j]+=count
    # Exact attainability of each three-category histogram, as a set
    # of encoded (tie count,win count) pairs on each edge.
    support=defaultdict(lambda:1)
    maxloss=[0]*n
    with (BASE/f'arena_{size}_patterns.csv').open(encoding='utf8') as f:
        for a,b,votes,num in list(csv.reader(f))[1:]:
            i,j=int(a),int(b)
            possible={2 if x=='4' else int(x>'0') for x in votes}
            num=int(num)
            if 0 in possible:
                maxloss[i]+=num
            if 2 in possible:
                maxloss[j]+=num
            stride=sizes[i,j]+1
            for _ in range(num):
                state=support[i,j]
                nxt=0
                for g in possible:
                    nxt|=state<<(0 if g==0 else 1 if g==1 else stride)
                support[i,j]=nxt
    assert set(sizes)==set(support)
    tied=data['human_ties']
    assert len(tied)==n and all(0<=t<=d and (h-t)%2==0 and t<=h<=2*d-t
                               for t,d,h in zip(tied,degree,human,strict=True))
    if check:
        direct,records=raw(size,source)
        assert direct==tied and set(records)==set(sizes)
    tie_limit=tied[:]
    if size=='140k':
        o=names.index('o3-2025-04-16')
        assert degree[o]-(human[o]+tied[o])//2==195
        assert maxloss[o]==180
        tie_limit[o]+=30
    scale=data['scale']
    p=data['prices']
    assert type(scale) is int and scale>=1 and len(p)==2*n+1 and all(type(x) is int for x in p)
    assert size=='100k' or all(p[n+i]>=0 for i in range(n) if i!=o)
    dual=sum(w*b for w,b in zip(p,human+tie_limit+[sum(tied)//2],strict=True))
    low=high=0
    gaps=[]
    actual=[0]*n
    ties=[0]*n
    for uv,row in zip(sorted(sizes),data['edges'],strict=True):
        i,j=uv
        l,t,w,a,b,cap=row
        assert all(type(v) is int for v in row)
        assert min(l,t,w)>=0 and l+t+w==sizes[uv] and 0<=a<=b<=sizes[uv]
        assert (support[uv]>>(w*(sizes[uv]+1)+t))&1
        if check:
            opts=options(records[uv])
            assert opts[l,t,w]==(a,b)
            assert local_bound(uv,opts,scale,p,n)==cap
        actual[i]+=2*w+t
        actual[j]+=2*l+t
        ties[i]+=t
        ties[j]+=t
        low+=a
        high+=b
        dual+=cap
        gaps.append(b-a)
    assert actual==human and sum(ties)==sum(tied)
    distance=sum(abs(a-b) for a,b in zip(tied,ties))
    assert distance==(0 if size=='100k' else 60)
    if size=='140k':
        assert ties[o]==tie_limit[o] and all(a<=b for a,b in zip(ties,tie_limit))
    width=0
    for g in sorted(gaps):
        assert g<=width+1
        width+=g
    assert width==high-low and width*scale==dual
    return dict(panel=size,global_ties=sum(tied)//2,tie_L1=distance,disagreement=[low,high],
                width=width,upper_bound=dual//scale,source_checked=check)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    p=ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--source-dir',type=Path)
    g.add_argument('--fetch',action='store_true')
    args=p.parse_args()
    for key,table in json.loads(CERT.read_bytes()).items():
        print(json.dumps(verify(key,table,args.fetch or args.source_dir is not None,args.source_dir)))

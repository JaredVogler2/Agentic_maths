"""Simultaneous cohorts using shared complete prompt pages.

Python 3.12, standard library. No runtime collection of original traces.
Use one of two exact methods by passing a callable to report().
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json

BASE=Path(__file__).resolve().parents[1]/'evidence/sharing'
NAMES=('freeinference','chutes')
TYPES=('charged','previous')
LABELS=('private','shared')


def read(folder,src):
    table=json.loads((folder/(src+'.json')).read_text())
    raw=gzip.decompress((folder/(src+'.txt.gz')).read_bytes())
    assert sha256(raw).hexdigest()==table['geometry_sha256']
    x=raw.splitlines()
    assert len(x)==table['counts']['groups'] and x==sorted(x)
    total=0
    for row in x:
        overlap,distinct,*v=map(int,row.split())
        a,d,h=v[::3],v[1::3],v[2::3]
        assert len(v)==96 and h[0]==0
        assert min(a+d)>0 and overlap in (0,1) and distinct in (0,1)
        assert all(0<=h[i]<=min(a[i-1],a[i])//16 for i in range(1,len(h)))
        total+=sum(u+w+1>262144 for u,w in zip(a,d))
        yield overlap,distinct,a,d,h
    assert total==table['counts']['over_context_groups']


def summarize(n,rows):
    """A row holds time-specific total and removable pages per live job."""
    capacity=max(r[0] for r in rows[:n])
    worst=capacity
    masks=(1<<n)-1
    for load,parts in rows[n:]:
        if load<=capacity:continue
        worst=max(worst,load)
        if masks:
            needed=load-capacity
            options=sum(1<<j for j,w in parts if w>=needed)
            masks&=options
    assert worst>=capacity
    return capacity,worst,masks


def events(a,d,h,B=16):
    """Coalescing by consecutive common-prefix lengths in sorted order.

    Index of each nominal row is immaterial, so one row per job suffices
    even when it repeats earlier nominal rows. For each extended job only
    its own terminal tick is new.
    """
    n=len(d)
    rows=[[],[],[],[]]
    for extra in (0,1):
        for j,t0 in enumerate(d):
            t=t0+extra
            # adj[i] is the number of pages shared with the previous live job
            live=[]
            adj=[]
            lag=0
            for i in range(n):
                if h[i]<lag:lag=h[i]
                if d[i]>=t or i==j:
                    live.append(i)
                    adj.append(lag)
                    lag=a[i]//B
            adj.append(0)
            credit=sum(adj)
            hits=[max(l,r) for l,r in zip(adj,adj[1:])]
            # Each case receives full credit if dropped for pages referenced
            # nowhere else. The others cost memory even after dropping it.
            for mode in (0,1):
                pages=[(a[i]+t-mode+B-1)//B for i in live]
                load=sum(pages)
                unique=[w-u for w,u in zip(pages,hits,strict=True)]
                rows[2*mode].append((load,list(zip(live,pages))))
                rows[2*mode+1].append((load-credit,list(zip(live,unique))))
    return tuple(summarize(n,r) for r in rows)


def packed(record):
    return ','.join(str(x) for r in record for x in r)+'\n'


def stats(rows):
    out=[]
    for z,name in enumerate(TYPES):
        for which in ('all','overlap','distinct','common'):
            total=Counter()
            high=Counter()
            for ov,di,sh,seq in rows:
                if not {'overlap':ov,'distinct':di,'common':sh,'all':1}[which]:continue
                p,s=seq[2*z:2*z+2]
                a,b=p[1]-p[0],s[1]-s[0]
                assert p[0]>=s[0] and p[1]>=s[1]
                total['groups']+=1
                total[['neither','shared_only','private_only','both'][2*int(a>0)+int(b>0)]]+=1
                total['larger' if b>a else 'smaller' if b<a else 'equal']+=1
                for label,(nom,worst,mask),r in zip(LABELS,(p,s),(a,b),strict=True):
                    total[label+'_nominal']+=nom
                    total[label+'_robust']+=worst
                    total[label+'_positive']+=int(r>0)
                    total[label+'_two_or_more']+=int(mask==0)
                    high[label+'_max_reserve']=max(high[label+'_max_reserve'],r)
            assert total['groups']==sum(total[k] for k in ['neither','shared_only','private_only','both'])
            assert total['groups']==sum(total[k] for k in ['larger','smaller','equal'])
            keys=['groups','both','shared_only','private_only','neither','larger','smaller','equal']
            assert total['private_positive']==total['private_only']+total['both']
            assert total['shared_positive']==total['shared_only']+total['both']
            for label in LABELS:
                keys.extend([label+f for f in ('_nominal','_robust','_positive','_two_or_more')])
            out.append(dict(convention=name,subset=which,**{k:total[k] for k in keys},
                            **{k+'_max_reserve':high[k+'_max_reserve'] for k in LABELS}))
    return out


def report(folder=BASE,solver=events,verbose=False):
    res={}
    for src in NAMES:
        data=[]
        digest=sha256()
        for ov,di,a,d,h in read(folder,src):
            seq=solver(a,d,h)
            data.append((ov,di,int(max(h)>0),seq))
            digest.update(packed(seq).encode('ascii'))
            if verbose and len(data)%2000==0:print(src,len(data),flush=True)
        res[src]=dict(cells=stats(data),table_sha256=digest.hexdigest())
    return res


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    answer=report()
    assert answer==json.loads((BASE/'shared.json').read_text())
    print('PASS shared-page peaks and all one-omission masks')

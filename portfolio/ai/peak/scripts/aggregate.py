"""Admission peaks with incomplete information about shared static pages.
Uses only lengths, residues, deadlines and the allowed aggregate summaries.
"""
from collections import defaultdict,Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import json
if __package__:
    from . import sharing,shared_witness
else:
    import sharing,shared_witness

OUT=sharing.BASE/'aggregate.json'


def groups(a,d,B=16,q=1):
    """Ascending deadlines, private costs, longest complete paths and group caps."""
    order=defaultdict(list)
    lengths=[x//B for x in a]
    z=[x%B for x in a]
    for i,t in enumerate(d):order[t].append(i)
    late=[]
    largest=0
    rows=[]
    for t in sorted(order,reverse=True):
        group=order[t]
        later_private=sum(q-1+(z[i]+t+B)//B for i in late)
        amount=[(lengths[i],q-1+(z[i]+t+B)//B) for i in group]
        paths=sum(u for u,v in amount)
        depth=max(max(u for u,v in amount),largest)
        late.extend(group)
        nominal=sum(q-1+(z[i]+t+B-1)//B for i in late)
        rows.append((group,nominal,later_private,depth,largest,paths,amount))
        largest=depth
    return rows[::-1]


def dominant(rows,capacity):
    """Largest compatible release curve when only a nominal budget is given."""
    partial=list(accumulate([capacity-p-m for g,p,_,m,*_ in rows],min))
    assert min(partial)>=0
    x=0
    curve=[0]
    for (_,_,_,m,a,u,_),free in zip(reversed(rows),reversed(partial),strict=True):
        x=min(free,x+u-m+a)
        curve.append(m+x)
    return curve[::-1]


def extra_max(amount,m,a,static,later,budget=1):
    """Worst static union plus extra private load at one overrun tick."""
    if budget==1:
        return max(p+min(later+u,static-m+max(a,u)) for u,p in amount)
    v=defaultdict(list)
    for u,p in amount:v[p].append(u)
    assert len(v)<=2
    if len(v)==1:v[min(v)-1]=[]
    i,j=sorted(v)
    x=sorted(v[i],reverse=True)
    y=sorted(v[j],reverse=True)
    sx=list(accumulate(x,initial=0))
    sy=list(accumulate(y,initial=0))
    n=min(len(amount),budget)
    best=0
    for k in range(max(0,n-len(y)),min(n,len(x))+1):
        h=n-k
        depth=max(a,x[0] if k else 0,y[0] if h else 0)
        best=max(best,k*i+h*j+min(later+sx[k]+sy[h],static-m+depth))
    return best


def extra_min(amount,a,static,later):
    """Least attainable maximum over single overruns."""
    low=max(p+max(0,u-a) for u,p in amount)
    high=max(p+u for u,p in amount)
    while low<high:
        mid=(low+high)//2
        if sum(min(u,mid-p) for u,p in amount)>=static-later:high=mid
        else:low=mid+1
    return low+later


def maxima(rows,curve,budget=1):
    nominal=low=high=0
    for (g,p,b,m,a,u,items),s,t in zip(rows,curve[:-1],curve[1:],strict=True):
        assert m-a<=s-t<=u
        nominal=max(nominal,p+s)
        high=max(high,b+extra_max(items,m,a,s,t,budget))
        if budget==1:low=max(low,b+extra_min(items,a,s,t))
    return (nominal,max(low,nominal),max(high,nominal))


def observe(a,d,h,rows,B=16):
    # Use the actual prefix information only to compute summaries and truth.
    edges=shared_witness.tree(a,h,B)
    seen=0
    curve=[0]
    nominal=worst=0
    for g,p,b,m,A,u,items in reversed(rows):
        for i,(_,priv) in zip(g,items,strict=True):
            extra=sum(w for mask,w in edges if (mask>>i)&1 and not mask&seen)
            worst=max(worst,b+curve[-1]+priv+extra)
        seen|=sum(1<<i for i in g)
        curve.append(sum(w for mask,w in edges if mask&seen))
        nominal=max(nominal,p+curve[-1])
    return curve[::-1],nominal,max(nominal,worst)


def statistic(a,d,h,B=16):
    rows=groups(a,d,B)
    curve,capacity,actual=observe(a,d,h,rows,B)
    basic=max(max(u+p for u,p in items) for *_,items in rows)<=capacity
    known,lo,hi=maxima(rows,curve)
    assert capacity==known and lo<=actual<=hi
    da=dominant(rows,capacity)
    top,_,upper=maxima(rows,da)
    bottom=[r[3] for r in rows]+[0]
    _,_,lower=maxima(rows,bottom)
    assert top==capacity and lower<=lo<=hi<=upper
    assert all(x<=y for x,y in zip(curve,da,strict=True))
    # Return page reserves relative to the same provided budget.
    a0,h0,l0=actual-capacity,hi-capacity,lo-capacity
    low0,high0=max(0,lower-capacity),upper-capacity
    return (capacity,a0,l0,h0,low0,high0,int(basic),int(len(set(d))==len(d)))


def table(data):
    def frac(f):return sum(int(f(*q)) for q in data)
    res=dict(batches=len(data),nominal=sum(v[0] for v in data),actual=sum(v[1] for v in data),
        positive=sum(v[1]>0 for v in data),distinct_deadlines=sum(v[7] for v in data))
    for name,tail in [('curve',2),('capacity',4)]:
        x=[r[tail:tail+2] for r in data]
        vals=dict(lower=sum(v[0] for v in x),upper=sum(v[1] for v in x),
                  identified=sum(l==h for l,h in x),ambiguous=sum(l==0<h for l,h in x),
                  necessary=sum(l>0 for l,h in x),extra=sum(r[tail+1]>0==r[1] for r in data),
                  worst_width=max((h-l for l,h in x),default=0),
                  worst_margin=max((r[tail+1]-r[1] for r in data),default=0))
        res[name]=vals
    return res


def report(folder=sharing.BASE):
    out={}
    first=json.loads((folder/'shared.json').read_text())
    for src in sharing.NAMES:
        rows=[]
        active=[]
        digest=sha256()
        for ov,di,a,d,h in sharing.read(folder,src):
            val=statistic(a,d,h)
            digest.update((','.join(map(str,val))+'\n').encode('ascii'))
            rows.append(val)
            if ov:active.append(val)
            if val[7]:assert val[2]==val[3]
        z=table(rows)
        check=first[src]['cells'][0]
        assert (check['convention'],check['subset'])==('charged','all')
        assert z['nominal']==check['shared_nominal']
        assert z['actual']==check['shared_robust']-check['shared_nominal']
        assert z['positive']==check['shared_positive']
        out[src]=dict(all=z,overlap=table(active),eligible=table([r for r in rows if r[6]]),
                      digest=digest.hexdigest())
    return out


def run():return {k or 'primary':report(sharing.BASE/k) for k in ('','overlap')}


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions.")
    print(json.dumps(run(),sort_keys=True,indent=2))

"""Post hoc audit of how many aggregate release counts suffice to settle one reserve flag."""
from itertools import accumulate,combinations
from bisect import bisect_left,bisect_right
from collections import Counter
from hashlib import sha256
import json
if __package__:
    from . import aggregate,sharing
else:
    import aggregate,sharing

OUT=sharing.BASE/'disclosure.json'


def variables(rows,curve):
    H=list(accumulate((u-m+a for g,p,b,m,a,u,items in rows),initial=0))
    X=[s-row[3] for row,s in zip(rows,curve[:-1],strict=True)]+[0]
    assert all(0<=x-y<=k-j for x,y,j,k in zip(X[:-1],X[1:],H[:-1],H[1:],strict=True))
    return X,H


def constrained(rows,curve,C,shown):
    """Tight interval for a subset of the release counts, as two prefix passes."""
    X,H=variables(rows,curve)
    upper=[C-r[1]-r[3] for r in rows]+[0]
    lower=[0]*len(X)
    for i in shown:upper[i]=lower[i]=X[i]
    for j in range(1,len(X)):
        upper[j]=min(upper[j],upper[j-1])
        lower[j]=max(lower[j],lower[j-1]+H[j-1]-H[j])
    for j in range(len(X)-1,0,-1):
        upper[j-1]=min(upper[j-1],upper[j]+H[j]-H[j-1])
        lower[j-1]=max(lower[j-1],lower[j])
    depth=[r[3] for r in rows]+[0]
    lo=[x+y for x,y in zip(depth,lower,strict=True)]
    hi=[x+y for x,y in zip(depth,upper,strict=True)]
    assert all(x<=y<=z for x,y,z in zip(lo,curve,hi,strict=True))
    return lo,hi


def intervals(rows,curve,C,bound):
    """One necessary interval of release indices per unprotected overrun."""
    X,H=variables(rows,curve)
    # Suffix envelope from a lower deadline index, prefix from a higher one.
    left=[-v for v in X[:-1]]
    right=[v+h for v,h in zip(X[:-1],H[:-1],strict=True)]
    top=aggregate.dominant(rows,C)
    for j,(_,p,b,m,a,_,items) in enumerate(rows):
        for size,priv in items:
            threshold=bound-b-priv
            if min(top[j+1]+size,top[j]-m+max(a,size))<=threshold:continue
            u=bisect_left(left,max(a,size)-threshold,0,j+1)
            v=bisect_right(right,threshold-size-a+H[j+1],j+1)-1
            if u>v:return None
            yield u,v


def lower_test(items,a,m,b,bound,later,here):
    """Does the current weakest possible row imply a load above bound?"""
    allowed=bound-b-a-later
    if any(p+max(0,v-a)>allowed for v,p in items):return True
    return sum(min(v,allowed-p) for v,p in items)<m-a+here-later


def lower_witness(rows,curve,bound):
    X,H=variables(rows,curve)
    best=None
    for j,(_,p,b,m,a,_,items) in enumerate(rows):
        # No disclosure can exceed what these two adjacent counts prove.
        if not lower_test(items,a,m,b,bound,X[j+1],X[j]):continue
        if lower_test(items,a,m,b,bound,0,0):return ()
        if lower_test(items,a,m,b,bound,max(0,X[j]+H[j]-H[j+1]),X[j]):
            best=(j,)
        elif j+1<len(rows) and lower_test(items,a,m,b,bound,X[j+1],X[j+1]):
            best=(j+1,)
        elif best is None:
            assert j+1<len(rows)
            best=(j,j+1)
    return best


def flag(rows,curve,C):
    """Return the reserve classification and a shortest certificate of displayed counts."""
    # Empty left and right intervals cannot occur for an identifiable zero.
    if aggregate.maxima(rows,curve)[2]<=C:
        pairs=sorted(intervals(rows,curve,C,C),key=lambda u:u[1])
        cert=[]
        for u,v in pairs:
            if not cert or cert[-1]<u:cert.append(v)
        return 'zero',tuple(cert)
    cert=lower_witness(rows,curve,C)
    return ('unknown',()) if cert is None else ('positive',cert)


def direct(rows,curve,C,given):
    low,high=constrained(rows,curve,C,given)
    if aggregate.maxima(rows,low)[1]>C:return 'positive'
    if aggregate.maxima(rows,high)[2]<=C:return 'zero'
    return 'unknown'


def experiment(folder):
    result={}
    for src in sharing.NAMES:
        tables={'all':Counter(),'overlap':Counter()}
        stats=Counter()
        hashed=sha256()
        for ov,di,a,d,h in sharing.read(folder,src):
            rows=aggregate.groups(a,d)
            curve,c,r=aggregate.observe(a,d,h,rows)
            typ,cert=flag(rows,curve,c)
            if typ=='unknown':
                assert direct(rows,curve,c,range(len(rows)))=='unknown'
            else:
                assert direct(rows,curve,c,cert)==typ
                assert (typ=='positive')==(r>c)
            label=typ+('_'+str(len(cert)) if typ!='unknown' else '')
            for key in ('all','overlap') if ov else ('all',):tables[key][label]+=1
            stats['offered']+=len(rows)
            if typ!='unknown':
                stats['decided']+=1
                stats['selected']+=len(cert)
                stats['available']+=len(rows)
            hashed.update((typ+' '+','.join(map(str,cert))+'\n').encode('ascii'))
        result[src]=dict(outcomes={s:dict(x) for s,x in tables.items()},
                         counts=dict(stats),trace=hashed.hexdigest())
    return result


def sharp(m,B=2):
    """All m-1 counts are necessary for a zero-reserve certificate."""
    prev=0
    private=[]
    for k in reversed(range(1,m+1)):
        u=max(2,prev//k+1)
        private.append(u)
        prev=u*k
    dates=[(x-1)*B for x in private]
    dates[-1]+=1
    rows=aggregate.groups([m*B]*m,dates,B)
    assert len(rows)==m
    C=m+prev
    curve=[C-(m-j)*u for j,u in enumerate(private)]+[0]
    zero=aggregate.maxima(rows,curve)
    assert zero==(C,C,C)
    typ,cert=flag(rows,curve,C)
    assert typ=='zero' and cert==tuple(range(m-1))
    for j in range(m-1):
        other=curve[:]
        other[j]+=1
        assert aggregate.maxima(rows,other)==(C,C+1,C+1)
    return C


def both():
    return dict(primary=experiment(sharing.BASE),priority_overlap=experiment(sharing.BASE/'overlap'),
                witnesses=[sharp(j) for j in range(2,65)])


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(both(),indent=2,sort_keys=True))

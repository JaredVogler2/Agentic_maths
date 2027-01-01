"""Least number of count positions that decide a conservative admission for every prefix tree."""
from collections import Counter
from itertools import combinations,combinations_with_replacement,product
from hashlib import sha256
import json
if __package__:
    from . import aggregate,disclosure,sharing
else:
    import aggregate,disclosure,sharing

OUT=sharing.BASE/'fixed_counts.json'


def shapes(rows,C):
    """Find the minimal feasible release curves for which a reserve may be needed."""
    n=len(rows)
    caps=aggregate.dominant(rows,C)
    biggest=[s-row[3] for s,row in zip(caps[:-1],rows,strict=True)]+[0]
    upper=[u-m+a for _,_,_,m,a,u,_ in rows]
    candidates=set()
    for j,(_,_,late,m,a,_,items) in enumerate(rows):
        for length,priv in items:
            base=C+1-late-priv
            first=max(0,base-max(a,length))
            second=max(0,base-length-a)
            assert 0<=first-second<=upper[j]
            if first>biggest[j] or second>biggest[j+1]:continue
            value=[first]*(j+1)+[second]
            for k in range(j+1,n):value.append(max(0,value[-1]-upper[k]))
            assert value[-1]==0
            candidates.add(tuple(value))
    minimal=[]
    for x in sorted(candidates):
        if not any(all(a<=b for a,b in zip(w,x,strict=True)) for w in minimal):
            minimal.append(x)
    return minimal,upper


def rule(rows,C):
    minimal,upper=shapes(rows,C)
    selected=set()
    i=0
    # Collapse adjacent coordinates forced to agree.
    for j,h in enumerate(upper):
        if h==0:continue
        if any(x[j]>x[j+1] and (i==0 or x[i-1]-x[i]<upper[i-1]) for x in minimal):
            selected.add(i)
        i=j+1
    return tuple(sorted(selected))


def run_folder(folder):
    answer={}
    for src in sharing.NAMES:
        digest=sha256()
        hist=Counter()
        total=available=positive=added=correct=0
        for ov,di,a,d,h in sharing.read(folder,src):
            rows=aggregate.groups(a,d)
            curve,c,r=aggregate.observe(a,d,h,rows)
            which=rule(rows,c)
            lo,hi=disclosure.constrained(rows,curve,c,which)
            use=(aggregate.maxima(rows,lo)[2]>c)
            assert use==(aggregate.maxima(rows,hi)[2]>c)==(aggregate.maxima(rows,curve)[2]>c)
            assert use or r<=c
            positive+=use
            added+=int(use and r<=c)
            total+=len(which)
            available+=len(rows)
            hist[str(len(which))]+=1
            if not which:correct+=1
            digest.update((','.join(map(str,which))+' '+str(int(use))+'\n').encode('ascii'))
        answer[src]=dict(histogram=dict(hist),selected=total,available=available,positive=positive,
                         extra=added,empty=correct,records=digest.hexdigest())
    return answer


def run():
    return dict(primary=run_folder(sharing.BASE),overlap=run_folder(sharing.BASE/'overlap'))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),indent=2,sort_keys=True))

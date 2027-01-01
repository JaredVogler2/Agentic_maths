"""Closed two-cell table, total loss onset and data-dependent witnesses."""
from collections import defaultdict
from fractions import Fraction as F
import csv,json
from pathlib import Path
import fixed,third,tickets,period
from cyclic import residue_costs


def direct_table(rows):
    # Each A-positive cell i has capacity c_i and lower failure bound l_i
    # from column i. The two A-positive counts must sum to r.
    # Reviewing x0,x1 catches at least max(0,r-c0-c1+x0+x1,
    # l0-c0+x0,l1-c1+x1), and this is tight by interval intersection.
    # At fixed total z, maximize each term separately.
    bytask=defaultdict(list)
    for t,_,a,_,b,_,num,f in rows:
        bytask[t].append((int(a),int(b),int(num),int(f)))
    out=[0]
    for block in bytask.values():
        c=[sum(x for a,b,x,y in block if a and b==i) for i in range(2)]
        r=sum(y for a,b,x,y in block if a)
        l=[sum(y-(1-a)*x for a,b,x,y in block if b==i) for i in range(2)]
        D=[max(0,r-sum(c)+z,*(l[i]-c[i]+min(z,c[i]) for i in range(2))) for z in range(sum(c)+1)]
        out=[max(out[z-i]+D[i] for i in range(max(0,z-len(out)+1),min(sum(c),z)+1))
             for z in range(len(out)+sum(c))]
    return out


def ceil(a,b):
    return -(-a//b)


def check():
    result={'tickets':tickets.small(),'third':third.check(),'period_script':period.cases()}
    with Path(fixed.__file__).with_name('pairs.csv').open() as f:
        rows=list(csv.reader(f))[1:]
    D=direct_table(rows)
    other=fixed.pure_curve(fixed.read(),'task')
    assert len(D)==390 and D==[other[j][0] for j in range(390)]
    a,b,k=15,81,39
    w,r=b-a,k-a
    h,d=residue_costs(D,a,b)
    assert [j for j,x in enumerate(h) if not x]==[a,b]
    assert D[a]==11 and D[b]==42
    assert F(D[a])+F(r*(D[b]-D[a]),w)==F(245,11)
    g,start,p=period.periods(D,a,b,k)
    assert g==[d[j][0] for j in range(w)]
    assert p==11
    cert=[]
    for i in range(p):
        cost,L,path=d[i*r%w]
        z=sum(j-a for j in path)
        bound=max(ceil(z,r),ceil(L*w-z,w-r))
        first=bound+(i-bound)%p
        x=(first*r-z)//w
        assert 0<=x<=first-L
        assert sum(path)+b*x+a*(first-L-x)==first*k
        assert first*(w*D[a]+r*(D[b]-D[a]))-w*(x*D[b]+(first-L-x)*D[a]+sum(D[j] for j in path))==cost
        cert.append(dict(residue=i,loss=str(F(cost,w)),first=first,extra=list(path),count_a=first-L-x,count_b=x))
    nmax=max(12,max(x['first'] for x in cert))
    assert nmax<=200
    # A single amended endpoint gives a scaled loss at most this much
    # for every n. Drop paths with higher nonnegative cumulative costs.
    cap=max(h[a+(i*r%w)] for i in range(p))
    steps=[(j,c) for j,c in enumerate(h) if c<=cap]
    best={0:0}
    exceptions=[]
    for n in range(1,nmax+1):
        nxt={}
        for j,c in steps:
            for y,s in best.items():
                if s+c<=cap and j+y<=nmax*k:
                    idx=j+y
                    if s+c<nxt.get(idx,cap+1):
                        nxt[idx]=s+c
        best=nxt
        loss=F(best[n*k],w)
        value=F(245,11)-loss/n
        if n<=12:
            assert value==tickets.value(D,k,n)[0]
        if n==12:
            assert value==F(263,12)
        eventual=F(g[n*r%w],w)
        assert loss>=eventual
        if loss>eventual:
            assert n<cert[n%p]['first']
            exceptions.append([n,str(loss),str(value)])
    result.update(table=len(D),global_bound=start,certificates=cert,exceptions=exceptions,
                 exact_onset=max([0]+[i for i,_,_ in exceptions])+1,
                 period=p,cost_cap=cap,steps_under_cap=len(steps),direct_checked_through=nmax)
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    print(json.dumps(check(),indent=2))

"""Single review lists when the reports contain verdicts, without scores."""
from collections import Counter
from bounds import groups,read


def block_values(block):
    # x is # failures in the both-positive cell.
    n=Counter()
    f=Counter()
    for i,u,v,count,h in block:
        n[u[1],v[1]]+=count
        f[u[1],v[1]]+=h
    a=f[1,0]+f[1,1]
    b=f[0,1]+f[1,1]
    total=sum(f.values())
    lo=max(0,a-n[1,0],b-n[0,1],a+b-total)
    hi=min(n[1,1],a,b,n[0,0]+a+b-total)
    assert lo<=f[1,1]<=hi
    best={}
    for i in range(n[1,1]+1):
        for j in range(n[1,0]+1):
            # With i and j fixed, place as many failures as possible outside
            # each reviewed subset, then choose x adversarially in [lo,hi].
            value=min(max(0,i+x-n[1,1])+max(0,j+a-x-n[1,0]) for x in range(lo,hi+1))
            if i+j not in best or value>best[i+j][0]:
                best[i+j]=(value,(i,j))
    return best


def pure_curve(rows,level):
    vals={0:(0,[])}
    assert level in ('verdict','task')
    for g,block in groups(rows,level).items():
        tmp={}
        entries=block_values(block)
        for k,(h,L) in vals.items():
            for w,(added,s) in entries.items():
                if k+w not in tmp or tmp[k+w][0]<h+added:
                    tmp[k+w]=(h+added,L+[(g,s)])
        vals=tmp
    return vals


if __name__=='__main__':
    for key in ['verdict','task']:
        v=pure_curve(read(),key)
        print(key,v[39],min(k for k in v if v[k][0]>=28))
        print('first rise at each threshold',*[min(k for k in v if v[k][0]>=h) for h in range(1,65)])

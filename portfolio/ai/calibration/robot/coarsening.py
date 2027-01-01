"""Resolution of the score reports versus retrospective inspection."""
from bounds import read,groups,LEVELS,criteria,interval,bound,dot
from frontier import frontier,evaluate
from collections import Counter
from fractions import Fraction as F


def bin_rows(raw,bins):
    def apply(p):
        if bins is None:
            return p
        return min(bins-1,int(p*bins))
    return [(t,r,a,apply(p),b,apply(q),n,h) for t,r,a,p,b,q,n,h in raw]


def uniformity(rows,level):
    m=Counter()
    for g,block in groups(rows,level).items():
        for i,u,v,n,h in block:
            m[g,u]+=n
            m[g,v]+=n
    return len(m),list(m.values()).count(1)


def inspect(raw,level):
    rows,L,V=frontier(raw,level)
    ab=criteria(rows,39)['both']
    lo,obs,hi=interval(rows,level,ab)
    R,abscissa,alpha,q=evaluate(rows,L,V,39)
    nlist=sorted(L)
    forced=nlist[1][0] if nlist[1][0]==nlist[1][1] else 0
    k=next((x+(28-y)*(u-x)//(v-y)+int((28-y)*(u-x)%(v-y)>0))
            for (x,y),(u,v) in zip(nlist,nlist[1:]) if y<28<=v)
    nr,single=uniformity(rows,level)
    return rows,L,V,(nr,single,lo,hi,forced,k,R,dot(q,[x[-1] for x in rows]))


def check(raw):
    stats={}
    for key in ['verdict','task',2,4,5,10,20,50,100,'score','run']:
        if isinstance(key,int):
            data=bin_rows(raw,key)
            level='score'
        else:
            data=raw
            level=key
        rows,L,V,entry=inspect(data,level)
        stats[key]=entry
        print(key,*entry,flush=True)
    return stats


if __name__=='__main__':
    check(read())

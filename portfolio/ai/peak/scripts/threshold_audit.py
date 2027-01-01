"""Independent stress tests of the written lower constructions for Theorem 5 extension."""
from collections import Counter
from itertools import product
import json
import random

rng=random.Random(51025)
stats=Counter()
def up(z,B):return (z+B-1)//B

def make(m,k,G,B,D,p0):
    a=up(p0+1,B)
    r=up(D,B)
    S=(m-k)*r-k*a
    assert S>0 and G<m-k
    T=1+D
    rows=[]
    # Role names mark the distinct prescribed runs, including all extensions
    # of that role. The last column prescribes omissions in the repair.
    def put(num,p,d,u=None,role='n',z=0):
        if u is None:u=d
        assert num>=z>=0 and p>=p0 and 1<=d<=u<=d+D
        if num:rows.append((num,p,d,u,role,z))
    if G>k:
        L=a+r;p=B*a-1
        C=max(m*a,(m-k-1)*L)
        put(k+1,p,1,T,'i',k+1)
        put(m-k-1,p,T)
        stages=[(T,'i')]
        tag='uniform'
    elif G==k:
        L=a+r;p=B*a-1;C=(m-1)*L
        U=B*L-p;W=U+D
        h=C//(L+r)
        put(1,B*(k*L+1-r)-1,1,T,'i',1)
        put(k,p,U,W,'w',k)
        put(h,p,W)
        put(m-1-h-k,p,T)
        stages=[(T,'i'),(W,'w')]
        tag='two'
    elif S>=2:
        L=(m*r-2)//k
        p=B*(L-r)-1
        n=m-k-1
        q=up(k*L+1,n);Q=L+q
        C=n*Q;f=n*q-k*L-1
        V=T+q*B;U=B*Q-p;W=U+D
        assert V-D>=T and U>=V
        h=C//(Q+r)
        put(1,B*(k*L+2-r)-1,1,T,'i',1)
        put(1,p+B*f,T)
        put(1,p+B,V-D,V,'m',1)
        put(k-2,p,V-D,V,'m')
        put(h,p,W)
        put(k-1,p,U,W,'w',k-1)
        put(n-h-k+1,p,V)
        stages=[(T,'i'),(V,'m'),(W,'w')]
        tag='Sgt1'
    else:
        assert D-(r-1)*B>=2 and p0<=B*a-2
        L=a+r;p=B*a-2
        put(1,B*(k*L+1-r)-1,1,T,'i',1)
        if r==1:
            n=m-k;H=(k-1)*L
            Q=L;C=(m-1)*L
        else:
            n=m-k-1;H=n-k
            Q=L+up(k*L-H,n)
            C=n*Q+H
            put(1,p+B*(C-(m-1)*L),T)
        V=B*Q-p;D2=V-((r-1)*B+1)
        U=B*(C//k)-p;W=U+1
        assert D2>=T and U>=V
        put(k-1,p+1,D2,V,'m',k-1)
        put(H,p+1,V)
        put(n-H-k,p,V)
        put(k-1,p,W)
        put(1,p,U,W,'w',1)
        stages=[(T,'i'),(V,'m'),(W,'w')]
        tag='S1_r1' if r==1 else 'S1_rAbove'
    assert sum(row[0] for row in rows)==m
    assert sum(row[-1] for row in rows)==k+1
    return C,rows,stages,tag

def check(m,k,G,B,D,p0):
    C,rows,events,tag=make(m,k,G,B,D,p0)
    times={1}
    for num,p,d,u,role,z in rows:
        times.update([d,u,d+1,u+1])
    # Test nominal, joint caps and repaired survival. In all repairs at
    # most G extendible jobs remain, so simultaneous caps suffice.
    for t in times:
        live={}; nominal=joint=repair=0
        for num,p,d,u,role,z in rows:
            charge=(p+t-1)//B+1
            if d>=t: nominal+=num*charge
            if u>=t:
                live[charge]=live.get(charge,0)+num
                repair+=(num-z)*charge
        unseen=G
        for c in sorted(live,reverse=True):
            cnt=min(unseen,live[c])
            unseen-=cnt
            joint+=cnt*c
        assert max(nominal,joint,repair)<=C
    # A separate DP marks every nonnegative clipped savings vector
    # reachable by omitting at most k jobs. Only the proposed rows
    # are used. Full coverage of all deficits should be impossible.
    cost=[]
    for num,p,d,u,role,z in rows:
        cost.append((num,tuple(up(p+t,B)*int(d>=t or (role==r and u>=t))
                               for t,r in events)))
    need=tuple(sum(num*row[j] for num,row in cost)-C for j in range(len(events)))
    assert min(need)>0
    for t,r in events:assert sum(num for num,p,d,u,role,z in rows if role==r)<=G
    states={(0,)*len(need):0}
    for num,row in cost:
        new={}
        for saved,count in states.items():
            for how in range(min(num,k-count)+1):
                z=tuple(min(a+b*how,n) for a,b,n in zip(saved,row,need))
                new[z]=min(count+how,new.get(z,k+1))
        states=new
    assert need not in states
    stats[tag]+=1;stats['endpoints']+=len(times)
    stats['final_states']+=len(states)
    stats['max_k']=max(k,stats['max_k'])

def run():
    stats.clear()
    rng.seed(51025)
    tests=set()
    for k in range(2,14):
        for m in (2*k*k,2*k*k+1,2*k*k+2,3*k*k+1):
            for B in (1,2,17):
                for r in (1,1+k,1+3*k):
                    for low in {B,1}:
                        D=(r-1)*B+low
                        for G in (k-1,k,m-k-1):
                            amax=((m-k)*r-1)//k
                            for a in (amax,max(1,amax-1)):
                                p0=max(1,B*a-(2 if B>1 else 1))
                                a=up(p0+1,B)
                                S=(m-k)*r-k*a
                                if S<=0: continue
                                if S==1 and G==k-1 and (low==1 or p0==B*a-1):continue
                                tests.add((m,k,G,B,D,p0))
    for k in range(2,14):
        for m,G in [(max(2*k+1,k*k),k),(2*k+2,k+1)]:
            for B in (1,4,13):
                for D in (1,2*B+1,k*B):
                    r=up(D,B)
                    a=((m-k)*r-1)//k
                    p0=B*a-1
                    if p0>=1:tests.add((m,k,G,B,D,p0))
    for v in sorted(tests):
        check(*v)
    return dict(stats)

if __name__ == '__main__':
    print(json.dumps(run(),sort_keys=True,indent=2))

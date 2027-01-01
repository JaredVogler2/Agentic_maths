"""Small exact models designed to catch timing and observation errors."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path
import json


def finite(L,g,r,delta):
    """Real cost ratio p, grid of 1/g. Return gap of unit policy to optimum."""
    p=(1+delta)/r-1
    a,b=r.numerator,r.denominator
    c,d=p.numerator,p.denominator
    T=2*L+1
    @cache
    def dp(t,v):
        if t==T:return 0
        j=v[0]
        charge=((b-a)*d*j+a*(d*max(j-g,0)+c*max(g-j,0)))*b**(T-t-1)
        best=None
        for k in range(max(0,g*(T-t-L))+1):
            post=v[1:]+(k,)
            a0=(post[0]+j,)+post[1:]
            a1=(post[0]+max(j-g,0),)+post[1:]
            v0=(b-a)*dp(t+1,a0)+a*dp(t+1,a1)
            if best is None or v0<best:best=v0
        return charge+best
    value=F(dp(0,(0,)*L),g*d*b**T)
    states=dp.cache_info().currsize
    dp.cache_clear()
    z=[]
    for t in range(T-L):
        z.append(1-r*sum(z[-L:]))
    return p*r*T-delta*sum(z)-value,states


def test_dp():
    totals=[0]*3
    states=0
    cases=[]
    for L in range(1,5):
        for r in (F(1,4),F(1,2),F(3,4)):
            for g in (1,2,3) if L<4 else (1,2):
                crit=1/((1-r)**(-L)-1)
                for k in (1,2,3):
                    gap,n=finite(L,g,r,crit*k/2)
                    assert gap>=0 and (gap>0)==(k==3)
                    states+=n
                    totals[k-1]+=1
                    if g==2 and r==F(1,2) and k==3:
                        cases.append([L,str(crit),str(gap)])
    return dict(states=states,threshold_cases=totals,examples=cases)


def transition(v,d):
    pos=sum(v)
    assert pos<=2
    q=int(pos==0 or (pos==1 and v[0]==1))
    a=v[1:]+(q,)
    x=(a[0]+max(v[0]-d,0),)+a[1:]
    assert 1<=pos+q<=2 and (pos+q<2 or v[0]>=1)
    return x,pos+q


def equilibrium(L,r):
    """Build the recurrent balance equations for the comparison after (L5)."""
    states=[(0,)*L]
    for x in states:
        for d in (0,1):
            y,p=transition(x,d)
            if y not in states:states.append(y)
    n=len(states)
    mat=[[F(int(i==j)) for j in range(n)]+[F(0)] for i in range(n)]
    mat.append([F(1)]*(n+1))
    for j,x in enumerate(states):
        for d,p in enumerate((1-r,r)):
            y=transition(x,d)[0]
            mat[states.index(y)][j]-=p
    for i in range(n):
        j=next(j for j in range(i,n+1) if mat[j][i])
        mat[i],mat[j]=mat[j],mat[i]
        v=mat[i][i]
        mat[i]=[q/v for q in mat[i]]
        for j in range(n+1):
            if j==i or not mat[j][i]:continue
            v=mat[j][i]
            mat[j]=[b-v*a for a,b in zip(mat[i],mat[j],strict=True)]
    assert not any(mat[-1])
    weights=[v[-1] for v in mat[:-1]]
    assert min(weights)>=0 and sum(weights)==1
    mean=lambda f:sum(w*f(x) for w,x in zip(weights,states,strict=True))
    h=mean(lambda v:max(0,v[0]-1))
    y=mean(lambda v:min(v[0],1))
    two=mean(lambda v:int(transition(v,0)[1]==2))
    assert h>0 and h==(1-r)**L*two
    assert (1+L*r)*y==1+two-h
    d=(1+L*r)/((1-r)**(-L)-1)
    for k in (1,2,3):
        delta=d*k/2
        advantage=delta*y-h-delta/(1+L*r)
        assert (advantage>0)-(advantage<0)==k-2
    return dict(lead=L,r=str(r),states=n,overflow=str(h),opportunities=str(y),delta=str(d))


def probes():
    tested=misses=0
    for L in (1,2,3):
        for R in (L+1,L+2,L+4):
            for d in product(range(2),repeat=11):
                q=[0]*L
                x=0
                for t,v in enumerate(d):
                    x+=q[t]
                    size=x+sum(q[t+1:])
                    assert 0<=size<=R
                    q.append(int(size<R))
                    if t>=L and x==0:
                        misses+=1
                        assert t>=R and not any(d[t-R:t-L])
                    if v:x=0
                tested+=1
    assert misses>0
    return dict(strings=tested,blind_after_start=misses)


def roundings():
    """Use all common-shift cells. Include non-nested grids and demand above one."""
    cases=moves=0
    for g,h in ((2,3),(3,5),(4,7),(5,6)):
        for orders in product(sorted({0,1,g-1,g,g+1}),repeat=3):
            for demands in product((0,1,2),repeat=3):
                summed=[0]*3
                base=[0]*3
                for seed in range(g):
                    qold=cum=w=x=0
                    for t,(j,d) in enumerate(zip(orders,demands,strict=True)):
                        cum+=j
                        q=(h*cum+seed)//g
                        assert q>=qold
                        w+=j
                        x+=q-qold
                        qold=q
                        assert x in (w*h//g,(w*h+g-1)//g)
                        # Reconstruct sale in old ticks from the new sale alone.
                        sold=min(x,d*h)
                        known=w if sold>=(w//g+1)*h or sold*g>=w*h else sold*g//h
                        if w%g and sold>(w//g)*h:known=w
                        assert known==min(w,d*g)
                        summed[t]+=abs(x-d*h)
                        base[t]=abs(w-d*g)
                        w=max(0,w-d*g)
                        x=max(0,x-d*h)
                    moves+=1
                assert summed==[v*h for v in base]
                cases+=1
    return dict(pairs=cases,shift_cells=moves)


def run():
    return dict(dp=test_dp(),reserve=probes(),rounding=roundings(),
                recurrent=[equilibrium(L,F(a,5)) for L in range(1,13) for a in range(1,5)])


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),sort_keys=True,indent=2))

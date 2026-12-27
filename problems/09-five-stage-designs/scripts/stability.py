"""Exact first common-error breakpoints. Run after compiling range.cpp."""
from fractions import Fraction as Q
from pathlib import Path
from subprocess import check_output
from math import comb
import sys
from tail_en import lower_bound
from frontier import backward

if not __debug__:
    raise ValueError("Enable assertions")
maximum=Q(501,5000)
weights={(p,n):(u,v) for p,n,u,v in (map(int,line.split()) for line in Path(sys.argv[2]).read_text().splitlines())}


def evaluate(p, design):
    # Count ordered histories by convolving full binomial cohorts.
    reach=Q(1)
    en=Q()
    previous=last=0
    paths=[1]
    for k,t in design:
        stage=t-previous
        assert stage>0 and 0<=k-last<=stage
        en+=stage*reach
        updated=[0]*(t+1)
        for j,num in enumerate(paths):
            if num:
                for i in range(max(k+1-j,0),stage+1):
                    updated[i+j]+=num*comb(stage,i)
        paths=updated
        reach=Q(sum(a*p**i*(20-p)**(t-i) for i,a in enumerate(paths)),20**t)
        last,previous=k,t
    return reach,en


def run(p,n0,limit,free):
    def multiplier(n,r):
        if free:
            return weights.get((p,n),(1000000,1000000))
        if p==6:
            return (476181,388187) if r<25 else ((30,464) if r==25 else (0,1000000))
        return (292194,344381) if r<40 else ((22450,21215) if r==40 else ((0,982) if r==41 else (0,1000000)))
    specs=[(n,-1) for n in range(5,n0+1)] if free else [(n0,r) for r in range(n0)]
    survivors=[]
    for n,r in specs:
        u,v=multiplier(n,r)
        lines=check_output([sys.argv[1],*map(str,(p,n,r,u,v,limit,10020000))],text=True).splitlines()
        assert lines[-1].startswith('prefix counts') and int(lines[-1].split()[-1])==len(lines)-2
        for line in lines[1:-1]:
            assert line.startswith('keep ')
            design=[tuple(map(int,z.split('/'))) for z in line[5:].split()]
            assert len(design)==5 and design[4][1]==n and (r==-1 or r==design[4][0])
            alpha,en=evaluate(p,design)
            power,alt=evaluate(p+3,design)
            cuts={t:k for k,t in design}
            assert backward(p,cuts,n)==(alpha,en) and backward(p+3,cuts,n)==(power,alt)
            q=max(alpha,1-power)
            if q<=maximum and en<=Q(limit,10**6):
                survivors.append((q,en,line[5:],alpha,1-power))
    best=min(x[1] for x in survivors if x[0]<=Q(1,10))
    winners=[x for x in survivors if x[1]==best and x[0]<=Q(1,10)]
    assert len(winners)==1 and best<Q(limit,10**6)
    if free:
        bound=lower_bound(p,n0)-180*(maximum-Q(1,10))
        assert bound>best
    rival=min(x for x in survivors if x[1]<best)
    for role,(q,en,code,alpha,beta) in zip(('incumbent','first improvement'),(winners[0],rival)):
        print(p,n0,len(survivors),role,code,en,alpha,beta,q,sep=',')


print("p0_twentieths,search_end,survivors,role,schedule,EN0,alpha,beta,cap")
for case in [(6,69,47737573,False),(10,72,52632748,False),
             (8,116,46188982,True),(10,114,44784246,True)]:
    run(*case)

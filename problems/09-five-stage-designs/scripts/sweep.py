"""Run the exhaustive filters and rank their survivors by exact arithmetic."""
from fractions import Fraction
from pathlib import Path
from subprocess import check_output
import sys

def evaluate(p, design):
    previous=last=0
    active=[1]
    en=Fraction()
    reach=Fraction(1)
    for k,t in design:
        assert t>previous and 0<=k-last<=t-previous
        en+=(t-previous)*reach
        for _ in range(previous,t):
            active=[a+b for a,b in zip(active+[0],[0]+active)]
        active[:k+1]=[0]*(k+1)
        reach=Fraction(sum(a*p**i*(20-p)**(t-i) for i,a in enumerate(active)),20**t)
        last,previous=k,t
    return en,reach

def solve(p,specs,limit):
    feasible=[]
    for end,r,u,v in specs:
        lines=check_output([sys.argv[1],*map(str,(p,end,r,u,v,limit))],text=True).splitlines()
        assert lines[-1].startswith('prefix counts') and int(lines[-1].split()[-1])==len(lines)-2
        print(lines[0], lines[-1],flush=True)
        for line in lines[1:-1]:
            assert line.startswith('keep ')
            code=line[5:]
            pairs=[tuple(map(int,z.split('/'))) for z in code.split()]
            assert len(pairs)==5 and pairs[4][1]==end and (r==-1 or r==pairs[4][0])
            en,alpha=evaluate(p,pairs)
            _,power=evaluate(p+3,pairs)
            print('candidate',code,'EN0',float(en),'alpha',float(alpha),'power',float(power))
            if alpha<=Fraction(1,10) and power>=Fraction(9,10):
                feasible.append((en,code,alpha,power))
    best=min(z[0] for z in feasible)
    assert best<Fraction(limit,10**6)
    for en,code,alpha,power in sorted(feasible):
        if en==best:
            print('BEST',p,code,'EN0',float(en),'alpha',float(alpha),'power',float(power))
            print('exact',en,alpha,power)

if not __debug__:
    raise ValueError("Run with assertions")
weights={(p,n):(u,v) for p,n,u,v in (map(int,line.split()) for line in Path(sys.argv[2]).read_text().splitlines())}
for p,n,limit in [(6,69,47819992),(10,72,52632748)]:
    def pair(r):
        if p==6:
            return (476181,388187) if r<25 else ((30,464) if r==25 else (0,1000000))
        return (292194,344381) if r<40 else ((22450,21215) if r==40 else ((0,982) if r==41 else (0,1000000)))
    solve(p,[(n,r,*pair(r)) for r in range(n)],limit)
for p,maximum,limit in [(8,116,46188982),(10,114,44784246)]:
    solve(p,[(n,-1,*weights.get((p,n),(1000000,1000000))) for n in range(5,maximum+1)],limit)

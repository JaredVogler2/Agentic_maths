import sys
from ortools.sat.python import cp_model
from split_abs import sets
from gadgets import h_of
def solve(t, base, tl=120):
    h=h_of(t); B,Tp=sets(t); Bs=set(B)
    m=cp_model.CpModel(); v={}
    for x in range(2*t):
        for d in range(-h,h+1):
            y=x+d
            if 0<=y<2*t: v[x,d,'B' if y in Bs else 'T']=m.NewBoolVar('')
    for x in range(2*t): m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for d in range(-h,h+1):
        for p in 'BT': m.AddExactlyOne([v[k] for k in v if k[1]==d and k[2]==p])
    for y in range(2*t):
        p='B' if y in Bs else 'T'
        m.AddExactlyOne([v[(x,y-x,p)] for x in range(2*t) if (x,y-x,p) in v])
    agree=[v[k] for k in v if k[0]+k[1]==base(k[0],t)]
    m.Maximize(sum(agree))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    sol={k[0]:(k[0]+k[1],k[2]) for k in v if s.Value(v[k])}
    return s.StatusName(r), s.ObjectiveValue(), sol
bases={'2x':lambda x,t:(2*x)%t if x<t else t+(2*(x-t))%t,
       '2x+1':lambda x,t:(2*x+1)%t if x<t else t+(2*(x-t)+1)%t}
for t in map(int,sys.argv[1:]):
    for bn,b in bases.items():
        st,o,sol=solve(t,b)
        diff=[(x,sol[x][0],sol[x][1],b(x,t)) for x in range(2*t) if sol[x][0]!=b(x,t)]
        print(t,bn,st,'agree',o,'of',2*t,'changed:',diff,flush=True)

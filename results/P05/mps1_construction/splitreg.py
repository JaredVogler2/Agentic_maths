import sys
from ortools.sat.python import cp_model
from split_abs import sets
from gadgets import h_of
def solve(t, tl=300):
    h=h_of(t); B,Tp=sets(t); Bs=set(B)
    m=cp_model.CpModel(); v={}
    for x in range(2*t):
        for d in range(-h,h+1):
            y=x+d
            if 0<=y<2*t: v[x,d]=m.NewBoolVar('')
    for x in range(2*t): m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for d in range(-h,h+1):
        m.AddExactlyOne([v[k] for k in v if k[1]==d and (k[0]+d) in Bs])
        m.AddExactlyOne([v[k] for k in v if k[1]==d and (k[0]+d) not in Bs])
    for y in range(2*t): m.AddExactlyOne([v[(x,y-x)] for x in range(2*t) if (x,y-x) in v])
    sg={x:m.NewIntVar(0,2*t-1,'') for x in range(2*t)}
    for x in range(2*t): m.Add(sg[x]==sum((x+k[1])*v[k] for k in v if k[0]==x))
    reg=[]
    for x in range(1,2*t-1):
        b=m.NewBoolVar(''); m.Add(sg[x+1]-sg[x]==sg[x]-sg[x-1]).OnlyEnforceIf(b); reg.append(b)
    m.Maximize(sum(reg))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    return s.StatusName(r), s.ObjectiveValue(), s.BestObjectiveBound(), [s.Value(sg[x]) for x in range(2*t)]
for t in map(int,sys.argv[1:]):
    st,o,bd,sig=solve(t); print(t,st,o,bd,'of',2*t-2); print(' sigma:',sig,flush=True)

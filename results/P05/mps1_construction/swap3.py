import sys
from ortools.sat.python import cp_model
from gadgets import chain_pieces, h_of
def orth(m,t,h,tag):
    v={}
    for x in range(t):
        for d in range(-h,h+1):
            if 0<=x+d<t: v[x,d]=m.NewBoolVar(tag)
    for x in range(t): m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for d in range(-h,h+1): m.AddExactlyOne([v[k] for k in v if k[1]==d])
    for y in range(t): m.AddExactlyOne([v[(x,y-x)] for x in range(t) if (x,y-x) in v])
    return v
def solve(t, tl=60):
    h=h_of(t); lo,mid,hi=chain_pieces(t)
    m=cp_model.CpModel(); a=orth(m,t,h,'a'); b=orth(m,t,h,'b')
    for d in range(-h,h+1):
        m.Add(sum(a[(y-d,d)] for y in lo if (y-d,d) in a)==sum(b[(y-d,d)] for y in hi if (y-d,d) in b))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): return s.StatusName(r),None
    ra={k[0]:k[0]+k[1] for k in a if s.Value(a[k])}; rb={k[0]:k[0]+k[1] for k in b if s.Value(b[k])}
    return s.StatusName(r),(ra,rb)
for t in map(int,sys.argv[1:]):
    st,sol=solve(t); print(t,st,flush=True)

import sys
from ortools.sat.python import cp_model
from gadgets import chain_pieces, h_of
def solve(t, tl=60):
    h=h_of(t); lo,mid,hi=chain_pieces(t)
    d0=lambda y: y//2 if y%2==0 else (y-t)//2
    Delta=sorted(d0(y) for y in lo)
    m=cp_model.CpModel(); v={}
    for x in range(t):
        for d in range(-h,h+1):
            if 0<=x+d<t: v[x,d]=m.NewBoolVar('')
    for x in range(t): m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for d in range(-h,h+1): m.AddExactlyOne([v[k] for k in v if k[1]==d])
    for y in range(t): m.AddExactlyOne([v[(x,y-x)] for x in range(t) if (x,y-x) in v])
    for d in Delta: m.AddExactlyOne([v[(y-d,d)] for y in hi if (y-d,d) in v])
    # prefer agreement with 2x mod t
    m.Maximize(sum(v[(x,(2*x)%t-x)] for x in range(t)))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): return s.StatusName(r),None,Delta
    rho={k[0]:k[0]+k[1] for k in v if s.Value(v[k])}
    return s.StatusName(r),rho,Delta
for t in map(int,sys.argv[1:]):
    st,rho,Delta=solve(t)
    if rho:
        ch=[(x,rho[x],(2*x)%t) for x in range(t) if rho[x]!=(2*x)%t]
        print(t,st,'Delta',Delta,'changes',ch,flush=True)
    else: print(t,st,Delta)

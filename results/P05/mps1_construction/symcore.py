"""Feasibility of the 'symmetric core' structure (exploratory).
IRDCS of [1,n], N=n+1, every class of modulus >= ceil(N/3)... is an antidiagonal {x, N-x};
all other classes have modulus in [M, N/3). Equivalent: core classes cover the middle exactly,
outer footprint mirror-symmetric."""
import sys
from ortools.sat.python import cp_model
def run(n,M,tl,workers=4):
    N=n+1; m=cp_model.CpModel(); X={}
    for d in range(M,n):
        for a in range(1,d+1):
            pts=list(range(a,n+1,d))
            if len(pts)<2: continue
            if 3*d>=N:
                if not(len(pts)==2 and pts[0]+pts[1]==N): continue
            X[a,d]=(m.NewBoolVar(''),pts)
    for d in range(M,n):
        v=[X[k][0] for k in X if k[1]==d]
        if len(v)>1: m.AddAtMostOne(v)
    cov={x:[] for x in range(1,n+1)}
    for k,(v,pts) in X.items():
        for x in pts: cov[x].append(v)
    for x in cov: m.AddExactlyOne(cov[x])
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    r=s.Solve(m)
    st={cp_model.OPTIMAL:'FEAS',cp_model.FEASIBLE:'FEAS',cp_model.INFEASIBLE:'INFEAS'}.get(r,'UNKNOWN')
    out=[]
    if st=='FEAS':
        out=sorted([(X[k][1],k[1]) for k in X if s.Value(X[k][0])])
    return st,out
if __name__=='__main__':
    n,M,tl=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
    st,out=run(n,M,tl)
    print(n,M,st,flush=True)
    for p,d in out:
        if 3*d<n+1: print('  core',d,p)

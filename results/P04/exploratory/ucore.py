# Find a small set U of points such that "cover every point of U exactly once, all others at most once,
# distinct moduli, >=3 hits" is infeasible. Deletion-based minimization. Exploratory.
import sys, time
from ortools.sat.python import cp_model
def feasible(n, U, tl=60, workers=1):
    classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+2*m<=n]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
    cov=[[] for _ in range(n+1)]; bym={}
    for (m,a) in classes:
        for e in range(a,n+1,m): cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1):
        if e in U: mdl.AddExactlyOne(cov[e])
        else: mdl.AddAtMostOne(cov[e])
    for v in bym.values(): mdl.AddAtMostOne(v)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    return s.StatusName(st)
n=int(sys.argv[1])
U=set(range(1,n+1))
assert feasible(n,U)=='INFEASIBLE'
# try removing points far from ends first (middle), then others
order=sorted(U, key=lambda x: -min(x-1, n-x))
for x in order:
    V=U-{x}
    st=feasible(n,V)
    if st=='INFEASIBLE': U=V
print(n, "minimal core size", len(U), sorted(U), flush=True)

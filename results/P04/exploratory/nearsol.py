import sys
from ortools.sat.python import cp_model
n=int(sys.argv[1])
classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+2*m<=n]
mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
cov=[[] for _ in range(n+1)]; bym={}; size={}
for (m,a) in classes:
    S=range(a,n+1,m); size[(m,a)]=len(S)
    for e in S: cov[e].append(x[(m,a)])
    bym.setdefault(m,[]).append(x[(m,a)])
for e in range(1,n+1): mdl.AddAtMostOne(cov[e])
for v in bym.values(): mdl.AddAtMostOne(v)
mdl.Maximize(sum(size[c]*x[c] for c in classes))
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=60; s.parameters.num_workers=1
s.Solve(mdl)
sol=sorted([c for c in classes if s.Value(x[c])])
unc=[e for e in range(1,n+1) if not any(s.Value(v) for v in cov[e])]
print("n",n,"uncovered",unc)
for m,a in sol: print(f"  m={m:3d} a={a:3d} k={size[(m,a)]} pts={list(range(a,n+1,m))}")

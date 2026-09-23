import sys, time
from ortools.sat.python import cp_model
def maxcover(n, hmin=3, tl=60, workers=2):
    classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+(hmin-1)*m<=n]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
    cov=[[] for _ in range(n+1)]; bym={}; size={}
    for (m,a) in classes:
        S=range(a,n+1,m); size[(m,a)]=len(S)
        for e in S: cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1): mdl.AddAtMostOne(cov[e])
    for v in bym.values(): mdl.AddAtMostOne(v)
    mdl.Maximize(sum(size[c]*x[c] for c in classes))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    unc=[e for e in range(1,n+1) if not any(s.Value(v) for v in cov[e])]
    return s.StatusName(st), n-int(s.ObjectiveValue()), n-int(s.BestObjectiveBound()), unc
for n in [int(v) for v in sys.argv[1].split(',')]:
    t=time.time(); st,dfc,lb,unc=maxcover(n, tl=float(sys.argv[2]))
    print(n, st, "deficit",dfc, "deficit_lower_bound",lb, "uncovered",unc, round(time.time()-t,1), flush=True)

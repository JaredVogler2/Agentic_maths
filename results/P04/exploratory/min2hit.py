# Over H=2 covers (distinct moduli, exact), minimize the number of classes with exactly 2 hits. Exploratory.
import sys, time
from ortools.sat.python import cp_model
def run(n, tl, workers=2):
    classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+m<=n]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
    cov=[[] for _ in range(n+1)]; bym={}; two=[]
    for (m,a) in classes:
        S=range(a,n+1,m)
        for e in S: cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
        if len(S)==2: two.append(x[(m,a)])
    for e in range(1,n+1): mdl.AddExactlyOne(cov[e])
    for v in bym.values(): mdl.AddAtMostOne(v)
    mdl.Minimize(sum(two))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return s.StatusName(st),None,None,None
    sol=sorted([c for c in classes if s.Value(x[c])])
    twos=[(a,m) for (m,a) in sol if len(range(a,n+1,m))==2]
    return s.StatusName(st), int(s.ObjectiveValue()), int(s.BestObjectiveBound()), twos
for n in range(int(sys.argv[1]), int(sys.argv[2])+1, int(sys.argv[3])):
    t=time.time(); st,ob,lb,tw=run(n, float(sys.argv[4]))
    print(n, st, "min2hit", ob, "lb", lb, "two-hit classes (a,m):", tw, round(time.time()-t,1), flush=True)

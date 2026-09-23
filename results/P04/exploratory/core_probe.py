# Fix a small "periodic core" of classes, let CP-SAT fill the rest. Exploratory only.
import sys, time, json
from ortools.sat.python import cp_model
def solve(n, fixed, hmin=3, tl=120, workers=2, forbid_small=()):
    classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+(hmin-1)*m<=n]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
    cover=[[] for _ in range(n+1)]; bym={}
    for (m,a) in classes:
        for e in range(a,n+1,m): cover[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1): mdl.AddExactlyOne(cover[e])
    for m,v in bym.items(): mdl.AddAtMostOne(v)
    for (m,r) in fixed:
        a = r % m or m
        mdl.Add(x[(m,a)]==1)
    for m in forbid_small:
        for v in bym.get(m,[]): mdl.Add(v==0)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    sol=[c for c in classes if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) and s.Value(x[c])]
    return s.StatusName(st), sol
if __name__=='__main__':
    tl=float(sys.argv[1]); ns=[int(v) for v in sys.argv[2].split(',')]
    fixed=json.loads(sys.argv[3]) if len(sys.argv)>3 else []
    for n in ns:
        t=time.time(); st,sol=solve(n,fixed,3,tl,2)
        print(n,fixed,st,round(time.time()-t,1),sorted(sol) if sol else '',flush=True)

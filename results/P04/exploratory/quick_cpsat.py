import sys, time
from ortools.sat.python import cp_model
def solve(n, hmin, mmin=2, tl=60, workers=2):
    classes=[(m,a) for m in range(mmin,n+1) for a in range(1,m+1) if a+(hmin-1)*m<=n]
    mdl=cp_model.CpModel()
    x={c:mdl.NewBoolVar(f"x{c}") for c in classes}
    cover=[[] for _ in range(n+1)]
    bym={}
    for (m,a) in classes:
        for e in range(a,n+1,m): cover[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1):
        if not cover[e]: return 'INFEASIBLE_TRIVIAL',None
        mdl.AddExactlyOne(cover[e])
    for m,v in bym.items(): mdl.AddAtMostOne(v)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    sol=[c for c in classes if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) and s.Value(x[c])]
    return s.StatusName(st), sol
if __name__=='__main__':
    hmin=int(sys.argv[1]); lo=int(sys.argv[2]); hi=int(sys.argv[3]); tl=float(sys.argv[4]) if len(sys.argv)>4 else 30
    mmin=int(sys.argv[5]) if len(sys.argv)>5 else 2
    for n in range(lo,hi+1):
        t=time.time(); st,sol=solve(n,hmin,mmin,tl)
        print(n,st,round(time.time()-t,2),sorted(sol) if sol else '',flush=True)

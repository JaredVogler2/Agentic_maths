import sys
from ortools.sat.python import cp_model
def run(n,M,tl):
    N=n+1; m=cp_model.CpModel(); X={}
    for d in range(M,n):
        for a in range(1,d+1):
            pts=list(range(a,n+1,d))
            if len(pts)>=2 and pts[-1]+d>n: X[a,d]=(m.NewBoolVar(''),pts)
    for d in range(M,n):
        v=[X[k][0] for k in X if k[1]==d]
        if v: m.AddAtMostOne(v)
    cov={x:[] for x in range(1,n+1)}
    for k,(v,pts) in X.items():
        for x in pts: cov[x].append(v)
    for x in cov: m.AddExactlyOne(cov[x])
    ext=[v for (a,d),(v,pts) in X.items() if a==d or (N-pts[-1])==d]
    m.Maximize(sum(ext))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): print(n,M,'nosol'); return
    used=[(a,d,X[a,d][1]) for (a,d) in X if s.Value(X[a,d][0])]
    ne=[(a,d,p) for a,d,p in used if not(a==d or N-p[-1]==d)]
    print(n,M,'classes',len(used),'extremal',len(used)-len(ne),'opt' if r==cp_model.OPTIMAL else 'feas', 'bound',s.BestObjectiveBound(),flush=True)
    for a,d,p in sorted(ne,key=lambda t:t[2]): print('  ',d,p)
run(int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]))

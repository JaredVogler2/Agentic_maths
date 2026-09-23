import sys, time
from ortools.sat.python import cp_model
def run(n, X, workers=2, tl=600, nosmall=False):
    classes=[(m,a) for m in range(2,n+1) for a in range(1,m+1) if a+2*m<=n and not (nosmall and m in (2,3))]
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in classes}
    cov=[[] for _ in range(n+1)]; bym={}
    for (m,a) in classes:
        for e in range(a,n+1,m): cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1):
        if e<=X or e>n-X: mdl.AddExactlyOne(cov[e])
        else: mdl.AddAtMostOne(cov[e])
    for v in bym.values(): mdl.AddAtMostOne(v)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    t=time.time(); st=s.Solve(mdl); return s.StatusName(st), round(time.time()-t,2)
for n in [int(v) for v in sys.argv[1].split(',')]:
    full=run(n,(n+1)//2); ends=run(n,n//3); ends2=run(n,n//3,nosmall=True)
    print(n,"full",full,"ends(n/3)",ends,"ends+no23",ends2,flush=True)

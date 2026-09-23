# Reflection-symmetric covers: every class (a,m) must satisfy a+e=n+1 (self-symmetric). Exploratory.
import sys, time, json
from ortools.sat.python import cp_model
def sym_classes(n, hmin):
    out=[]
    for m in range(2,n):
        for a in range(1,m+1):
            S=list(range(a,n+1,m))
            if len(S)>=hmin and S[0]+S[-1]==n+1: out.append((m,a))
    return out
def solve(n,hmin,tl=60,workers=2):
    cl=sym_classes(n,hmin)
    mdl=cp_model.CpModel(); x={c:mdl.NewBoolVar("") for c in cl}
    cov=[[] for _ in range(n+1)]; bym={}
    for (m,a) in cl:
        for e in range(a,n+1,m): cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    for e in range(1,n+1):
        if not cov[e]: return 'NOCOVER',None,len(cl)
        mdl.AddExactlyOne(cov[e])
    for v in bym.values(): mdl.AddAtMostOne(v)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(mdl)
    sol=[[a,m] for (m,a) in cl if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) and s.Value(x[(m,a)])]
    return s.StatusName(st),sol,len(cl)
hmin=int(sys.argv[1]); lo,hi=int(sys.argv[2]),int(sys.argv[3]); tl=float(sys.argv[4])
from collections import Counter
c=Counter()
for n in range(lo,hi+1):
    t=time.time(); st,sol,nc=solve(n,hmin,tl)
    c[st]+=1
    if st in ('OPTIMAL','FEASIBLE'):
        print("FOUND",json.dumps({"n":n,"classes":sol}),flush=True)
    elif st=='UNKNOWN': print(n,st,nc,round(time.time()-t,1),flush=True)
print(dict(c),flush=True)

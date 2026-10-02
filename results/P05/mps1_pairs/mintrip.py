import sys, json
from ortools.sat.python import cp_model
def solve(n, M, tl=120):
    N=n+1; m=cp_model.CpModel(); cls=[]
    for d in range(M,n):
        for a in range(1,d+1):
            pts=list(range(a,n+1,d))
            if len(pts) in (2,3): cls.append((d,a,pts))
    v=[m.NewBoolVar("") for _ in cls]; byp={x:[] for x in range(1,n+1)}; byd={}
    for i,(d,a,pts) in enumerate(cls):
        for x in pts: byp[x].append(v[i])
        byd.setdefault(d,[]).append(v[i])
    for x in byp: m.AddExactlyOne(byp[x])
    for d in byd: m.AddAtMostOne(byd[d])
    m.Minimize(sum(v[i] for i,c in enumerate(cls) if len(c[2])==3))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m); st=s.StatusName(r)
    sol=sorted(cls[i][2] for i in range(len(cls)) if st in("OPTIMAL","FEASIBLE") and s.Value(v[i]))
    return st, (s.ObjectiveValue() if sol else None), s.BestObjectiveBound(), sol
n,M=int(sys.argv[1]),int(sys.argv[2])
st,o,b,sol=solve(n,M)
print(json.dumps({"n":n,"M":M,"status":st,"triples":o,"bound":b,"classes":sol}))

import sys, time
from ortools.linear_solver import pywraplp
def lp(n, hmin=3, mmin=2):
    classes=[(m,a) for m in range(mmin,n+1) for a in range(1,m+1) if a+(hmin-1)*m<=n]
    s=pywraplp.Solver.CreateSolver("GLOP")
    x={c:s.NumVar(0,1,"") for c in classes}
    cov=[[] for _ in range(n+1)]; bym={}
    for (m,a) in classes:
        for e in range(a,n+1,m): cov[e].append(x[(m,a)])
        bym.setdefault(m,[]).append(x[(m,a)])
    cons=[]
    for e in range(1,n+1): cons.append(s.Add(sum(cov[e])==1))
    for m,v in bym.items(): s.Add(sum(v)<=1)
    st=s.Solve()
    return {0:'OPTIMAL',1:'FEASIBLE',2:'INFEASIBLE',3:'UNBOUNDED',4:'ABNORMAL',6:'NOT_SOLVED'}.get(st,st)
for n in [int(v) for v in sys.argv[1].split(',')]:
    t=time.time(); print(n, lp(n, int(sys.argv[2]) if len(sys.argv)>2 else 3), round(time.time()-t,2), flush=True)

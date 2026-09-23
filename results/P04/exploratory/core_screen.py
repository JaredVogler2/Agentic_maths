# Enumerate Z-disjoint small-modulus cores and screen each with a short CP-SAT run (exploratory).
import sys, itertools, time, json
from math import gcd
from ortools.sat.python import cp_model
n=int(sys.argv[1]); hmin_heft=float(sys.argv[2]); tl=float(sys.argv[3]); maxcores=int(sys.argv[4])
MODS=[int(v) for v in sys.argv[5].split(',')]
def residual(n, core):
    P=set(x for x in range(1,n+1) if any(x%m==r for m,r in core))
    used={m for m,_ in core}
    cands=[]
    for m in range(2,n):
        if m in used: continue
        for a in range(1,m+1):
            S=range(a,n+1,m)
            if len(S)>=3 and not any(x in P for x in S): cands.append((m,a))
    Q=[x for x in range(1,n+1) if x not in P]
    return P,Q,cands
def solve(n, core, tl):
    P,Q,cands=residual(n,core)
    mdl=cp_model.CpModel(); x=[mdl.NewBoolVar("") for _ in cands]
    cov={q:[] for q in Q}; bym={}
    for i,(m,a) in enumerate(cands):
        for e in range(a,n+1,m): cov[e].append(x[i])
        bym.setdefault(m,[]).append(x[i])
    for q in Q:
        if not cov[q]: return 'NOCOVER',None,len(cands)
        mdl.AddExactlyOne(cov[q])
    for v in bym.values(): mdl.AddAtMostOne(v)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=1
    st=s.Solve(mdl)
    sol=None
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        sol=[[a,m] for i,(m,a) in enumerate(cands) if s.Value(x[i])]
    return s.StatusName(st),sol,len(cands)
# DFS over cores: classes (m,r), moduli increasing, pairwise Z-disjoint; fix first residue to 0..m-1 all (boundary matters)
cores=[]
def dfs(i, core, heft):
    if len(cores)>=maxcores: return
    if heft>=hmin_heft: cores.append(list(core))
    for j in range(i,len(MODS)):
        m=MODS[j]
        for r in range(m):
            if all((r-r2)%gcd(m,m2)!=0 for m2,r2 in core):
                core.append((m,r)); dfs(j+1,core,heft+1/m); core.pop()
dfs(0,[],0.0)
print("cores",len(cores),flush=True)
stats={}
for core in cores:
    st,sol,nc=solve(n,core,tl)
    stats[st]=stats.get(st,0)+1
    if sol:
        cert={"n":n,"classes":[[r if r else m,m] for m,r in core]+sol}
        print("FOUND",json.dumps(cert),flush=True)
        break
    if st not in ('INFEASIBLE','NOCOVER'): print(st,core,nc,flush=True)
print(stats,flush=True)

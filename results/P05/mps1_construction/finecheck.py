import sys
from ortools.sat.python import cp_model
from gadgets import tq
K,t,S,D,M,tl=map(int,sys.argv[1:7])
n=K*t; fixed=tq(S,D,t,K)
fmods={c[1]-c[0] for c in fixed}; fpts={p for c in fixed for p in c}
m=cp_model.CpModel(); X={}
for d in range(M,n):
    if d in fmods: continue
    for a in range(1,d+1):
        pts=list(range(a,n+1,d))
        if len(pts)<2 or any(p in fpts for p in pts): continue
        X[a,d]=(m.NewBoolVar(''),pts)
bym={}
for (a,d),(v,p) in X.items(): bym.setdefault(d,[]).append(v)
for l in bym.values(): m.AddAtMostOne(l)
cov={x:[] for x in range(1,n+1) if x not in fpts}
for (a,d),(v,p) in X.items():
    for x in p: cov[x].append(v)
for x in cov: m.AddExactlyOne(cov[x])
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
r=s.Solve(m); print(K,t,S,D,M,s.StatusName(r))

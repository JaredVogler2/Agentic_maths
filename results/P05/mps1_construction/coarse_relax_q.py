# Calibration: coarse problem with TQ thirds treated as one exact block S+D (no smearing).
import sys, json
from ortools.sat.python import cp_model
from coarse3 import zok, wok, tqok, qqok
def solve(K, tl=60):
    m=cp_model.CpModel(); full={b:[] for b in range(K)}; usec={}; gad=[]
    def add(name,args,fulls,cs):
        v=m.NewBoolVar(''); gad.append((v,name,args))
        for b in fulls: full[b].append(v)
        for c in cs: usec.setdefault(c,[]).append(v)
    for X in range(K):
        for Y in range(X+1,K):
            if zok(X,Y,K) or wok(X,Y,K): add('P',(X,Y),[X,Y],[Y-X])
    for S in range(K):
        for D in range(1,K):
            if tqok(S,D,K): add('T',(S,D),[S,S-D,S+D],[D])
            if qqok(S,D,K): add('Q',(S,D),[S,S-D,S+D,S+2*D],[D])
    for b in range(K): m.AddExactlyOne(full[b])
    for c,l in usec.items():
        if len(l)>1: m.AddAtMostOne(l)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    st={cp_model.OPTIMAL:'FEAS',cp_model.FEASIBLE:'FEAS',cp_model.INFEASIBLE:'INFEAS'}.get(r,'UNKNOWN')
    return st,[(n,a) for v,n,a in gad if st=='FEAS' and s.Value(v)]
for K in range(int(sys.argv[1]),int(sys.argv[2])+1):
    st,p=solve(K); print(K,st,p if st=='FEAS' else '',flush=True)

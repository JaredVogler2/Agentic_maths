import sys
from ortools.sat.python import cp_model
from coarse3 import zok, wok, tqok, qqok
def slack(K, tl=60):
    m=cp_model.CpModel(); full={b:[] for b in range(K)}; usec={}
    def add(fulls,cs):
        v=m.NewBoolVar('')
        for b in fulls: full[b].append(v)
        for c in cs: usec.setdefault(c,[]).append(v)
    for X in range(K):
        for Y in range(X+1,K):
            if zok(X,Y,K) or wok(X,Y,K): add([X,Y],[Y-X])
    for S in range(K):
        for D in range(1,K):
            if tqok(S,D,K): add([S,S-D,S+D],[D])
            if qqok(S,D,K): add([S,S-D,S+D,S+2*D],[D])
    for b in range(K): m.AddExactlyOne(full[b])
    used=[]
    for c,l in usec.items():
        u=m.NewBoolVar(''); m.Add(sum(l)==u); used.append(u)
    m.Minimize(sum(u for c,u in zip(usec.keys(),used) if 3*c>=K))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m); return s.ObjectiveValue(), s.BestObjectiveBound(), len(usec)
for K in map(int,sys.argv[1:]):
    o,b,nc=slack(K); print(K,'pair-range used',o,'bound',b,'available c',nc,flush=True)

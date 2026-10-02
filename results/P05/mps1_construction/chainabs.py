from ortools.sat.python import cp_model
from gadgets import tq_third_offsets, h_of
def chainfree(t, r):
    occ=set()
    for i in range(r):
        for o in tq_third_offsets(t): occ.add(i*t+o)
    lo,hi=-t, (r+1)*t
    return [y for y in range(lo,hi) if y not in occ]
def test(t, r, g, e1, e2, tl=30):
    h=h_of(t); F=chainfree(t,r); Fs=set(F)
    if len(F)!=2*t: return 'SIZE%d'%len(F)
    L=list(range(t))+list(range(g*t,g*t+t))
    Ds=[e*t+d for e in (e1,e2) for d in range(-h,h+1)]
    if sum(F)-sum(L)!=sum(Ds): return 'SUM'
    m=cp_model.CpModel(); v={}
    for x in L:
        for D in Ds:
            if x+D in Fs: v[x,D]=m.NewBoolVar('')
    for x in L:
        l=[v[k] for k in v if k[0]==x]
        if not l: return 'INF0'
        m.AddExactlyOne(l)
    for D in Ds:
        l=[v[k] for k in v if k[1]==D]
        if not l: return 'INF0'
        m.AddExactlyOne(l)
    for y in F:
        l=[v[(x,y-x)] for x in L if (x,y-x) in v]
        if not l: return 'INF0'
        m.AddExactlyOne(l)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    return s.StatusName(s.Solve(m))
t=13
for r in (2,3,4,6):
    for g in range(-8,9):
        if g==0: continue
        for e1 in range(-3,r+4):
            for e2 in range(e1+1,r+5):
                res=test(t,r,g,e1,e2)
                if res in ('OPTIMAL','FEASIBLE'): print('r',r,'g',g,'e',e1,e2,res,flush=True)

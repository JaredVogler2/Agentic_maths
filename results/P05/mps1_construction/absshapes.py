from ortools.sat.python import cp_model
from gadgets import tq_third_offsets, h_of
from localabsC import offsC
def test(t, g, e1, e2, occ, tl=20):
    h=h_of(t)
    F=[o for o in range(-t,2*t) if o not in occ]; Fs=set(F)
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
for sysn,occf in (('A',lambda t:set(tq_third_offsets(t))),('C',offsC)):
    t=13; occ=occf(t)
    for g in [1,2,3,-1,-2]:
        for e1 in range(-4,4):
            for e2 in range(e1+1,5):
                r=test(t,g,e1,e2,occ)
                if r in ('OPTIMAL','FEASIBLE'): print(sysn,'g',g,'e',e1,e2,r,flush=True)

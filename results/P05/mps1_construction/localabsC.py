from ortools.sat.python import cp_model
from gadgets import h_of
def offsC(t):
    h=h_of(t); return {(2*j)%t+2*j-2*h for j in range(t)}
def test(t, shift, tl=60):
    h=h_of(t); occ=offsC(t)
    F=[o for o in range(-t,2*t) if o not in occ]; Fs=set(F)
    L=list(range(2*t)); E=list(range(-t-h+shift,h+1+shift))
    m=cp_model.CpModel(); v={}
    for x in L:
        for e in E:
            if x+e in Fs: v[x,e]=m.NewBoolVar('')
    for x in L: m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for e in E: m.AddExactlyOne([v[k] for k in v if k[1]==e])
    for y in F: m.AddExactlyOne([v[(x,y-x)] for x in L if (x,y-x) in v])
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    return s.StatusName(s.Solve(m)), sum(F)-sum(L), sum(E)
for t in [7,13,19,25,31]:
    print(t,[ (sh,test(t,sh)) for sh in (-t,0,t)],flush=True)

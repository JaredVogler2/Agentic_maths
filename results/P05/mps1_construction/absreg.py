import sys
from ortools.sat.python import cp_model
from gadgets import tq_third_offsets, h_of
def solve(t, tl=120):
    h=h_of(t); occ=set(tq_third_offsets(t))
    F=[o for o in range(-t,2*t) if o not in occ]; Fs=set(F)
    L=list(range(2*t)); E=list(range(-t-h,h+1))
    m=cp_model.CpModel(); v={}
    for x in L:
        for e in E:
            if x+e in Fs: v[x,e]=m.NewBoolVar('')
    for x in L: m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for e in E: m.AddExactlyOne([v[k] for k in v if k[1]==e])
    for y in F: m.AddExactlyOne([v[(x,y-x)] for x in L if (x,y-x) in v])
    ev={x: m.NewIntVar(-t-h,h,'') for x in L}
    for x in L: m.Add(ev[x]==sum(e*v[k] for k in v for e in [k[1]] if k[0]==x))
    reg=[]
    for x in range(1,2*t-1):
        b=m.NewBoolVar(''); m.Add(ev[x+1]-ev[x]==ev[x]-ev[x-1]).OnlyEnforceIf(b); reg.append(b)
    m.Maximize(sum(reg))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    return s.StatusName(r), s.ObjectiveValue(), [s.Value(ev[x]) for x in L]
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        st,o,e=solve(t); print(t,st,o,'of',2*t-2); print(' e:',e); print(' y:',[x+e[x] for x in range(2*t)],flush=True)

import sys
from ortools.sat.python import cp_model
from gadgets import tq_third_offsets, h_of
def test(t, dX, tl=60):
    # blocks relative: thirds window block w=0 (offsets o in [-h,2t-3-h]); low blocks at -dX, -dX+1 (relative)
    h=h_of(t)
    occ={o for o in tq_third_offsets(t)}
    F=[o for o in range(-t,2*t) if o not in occ]   # free positions in blocks -1,0,1 (offset relative to block 0 start)
    L=[-dX*t+j for j in range(2*t)]
    c=-1-(-dX)  # difference in blocks between block w-1 and block X
    targets=set(range(c*t-h,c*t+h+1))|set(range((c+1)*t-h,(c+1)*t+h+1))
    m=cp_model.CpModel(); v={}
    for x in L:
        for y in F:
            if y-x in targets: v[x,y]=m.NewBoolVar('')
    for x in L: m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for y in F: m.AddExactlyOne([v[k] for k in v if k[1]==y])
    for d in targets: m.AddExactlyOne([v[k] for k in v if k[1]-k[0]==d])
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m); return s.StatusName(r), sum(F)-sum(L), sum(targets)
for t in [7,13,19,25,31,37]:
    print(t, test(t, 10), flush=True)

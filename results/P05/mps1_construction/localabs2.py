import sys
from ortools.sat.python import cp_model
from gadgets import tq_third_offsets, h_of
def solve(t, split=True, tl=60):
    h=h_of(t); occ=set(tq_third_offsets(t))
    F=[o for o in range(-t,2*t) if o not in occ]   # relative to start of block w
    # low block A (offsets j) -> differences relative: target = j + delta - t  (block w-1 aligned), delta in [-h,h]
    # low block B (offsets j) -> target = j + delta + t?  choose: A aims at w-1 (I(c)), B aims at w+1 (I(c+1)) when split
    m=cp_model.CpModel(); v={}
    for blk,base in (('A',-t),('B',0)):
        for j in range(t):
            for dl in range(-h,h+1):
                for cc,off in ((0,0),(1,t)):   # interval c or c+1
                    if split and ((blk=='A')!=(cc==0)): continue
                    y=base+j+dl+off
                    if y in F: v[blk,j,dl,cc]=m.NewBoolVar('')
    for blk in 'AB':
        for j in range(t): m.AddExactlyOne([v[k] for k in v if k[0]==blk and k[1]==j])
    for cc in (0,1):
        for dl in range(-h,h+1): m.AddExactlyOne([v[k] for k in v if k[2]==dl and k[3]==cc])
    tgt={}
    for k in v:
        blk,j,dl,cc=k; y=(-t if blk=='A' else 0)+j+dl+(t if cc else 0); tgt.setdefault(y,[]).append(v[k])
    for y in F: m.AddExactlyOne(tgt.get(y,[]))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    sol=None
    if r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        sol=sorted((k[0],k[1],k[2],k[3]) for k in v if s.Value(v[k]))
    return s.StatusName(r), sol
if __name__=='__main__':
    for t in [7,13,19,25,31]:
        st,sol=solve(t,True); print(t,'split',st,flush=True)

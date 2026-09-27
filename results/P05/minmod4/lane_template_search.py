#!/usr/bin/env python3
"""Search for lane templates (exact covering systems of Z with typed lanes) giving minimum modulus >= M.

See research/P05_LANE_TEMPLATE_BARRIER_2026-09-27.md. Usage: lane_template_search.py M L1 [L2 ...]
Each class is a single class (S, distinct moduli >= M), an N3 lane (N, carries a cover with no modulus
divisible by 3, lifted by the lane modulus) or an M3 lane (M, every modulus divisible by 3). Conflicts are
ruled out at the level of types (sufficient, not necessary).
"""
import sys, itertools
from ortools.sat.python import cp_model
def v3(d):
    c=0
    while d%3==0: d//=3; c+=1
    return c
def search(L, M, t=900, allow_m=1):
    divs=[d for d in range(2,L+1) if L%d==0]
    sd=[d for d in divs if d>=M]; ld=[d for d in divs if 2*d>=M]
    m=cp_model.CpModel(); S={};N={};MM={}
    for d in sd:
        for r in range(d): S[d,r]=m.NewBoolVar('')
    for d in ld:
        for r in range(d): N[d,r]=m.NewBoolVar(''); 
        if 3*d>=M:
            for r in range(d): MM[d,r]=m.NewBoolVar('')
    for t_ in range(L):
        m.AddExactlyOne([v[d,t_%d] for v in (S,N,MM) for d in divs if (d,t_%d) in v])
    uS={d:m.NewBoolVar('') for d in sd}; uN={d:m.NewBoolVar('') for d in ld}; uM={d:m.NewBoolVar('') for d in ld if (d,0) in MM}
    for d in sd: m.Add(sum(S[d,r] for r in range(d))==uS[d])
    for d in uN: m.Add(sum(N[d,r] for r in range(d))==uN[d])
    for d in uM: m.Add(sum(MM[d,r] for r in range(d))==uM[d])
    for j in set(v3(d) for d in ld): m.Add(sum(uN[d] for d in ld if v3(d)==j)<=1)
    m.Add(sum(uM.values())<=allow_m)
    for P in uN:
        for d in sd:
            if d%P==0 and d//P>=2 and (d//P)%3: m.AddBoolOr([uN[P].Not(),uS[d].Not()])
        for Q in uM:
            if v3(P)>v3(Q): m.AddBoolOr([uN[P].Not(),uM[Q].Not()])
    for Q in uM:
        for d in sd:
            if d%Q==0 and (d//Q)%3==0: m.AddBoolOr([uM[Q].Not(),uS[d].Not()])
    sol=cp_model.CpSolver(); sol.parameters.max_time_in_seconds=t; sol.parameters.num_workers=1
    st=sol.Solve(m)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return [('S',)+k for k in S if sol.Value(S[k])]+[('N',)+k for k in N if sol.Value(N[k])]+[('M',)+k for k in MM if sol.Value(MM[k])]
    return sol.StatusName(st)
if __name__=='__main__':
    M=int(sys.argv[1])
    for L in [int(a) for a in sys.argv[2:]]:
        print(M,L, search(L,M),flush=True)

import sys
from ortools.sat.python import cp_model
def solve(n, M, tl=60):
    N=n+1
    m=cp_model.CpModel()
    z={d:m.NewBoolVar(f"z{d}") for d in range(M,n//2+1)}
    w={d:m.NewBoolVar(f"w{d}") for d in range(M,n//2+1)}
    for d in z: m.Add(z[d]+w[d]<=1)
    for x in range(1,n+1):
        terms=[z[d] for d in z if x%d==0]+[w[d] for d in w if (N-x)%d==0]
        if not terms: return None
        m.AddExactlyOne(terms)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    if r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return [('Z',d) for d in z if s.Value(z[d])]+[('W',d) for d in w if s.Value(w[d])]
    return 'INF' if r==cp_model.INFEASIBLE else 'UNK'
if __name__=="__main__":
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        # find largest M feasible, scanning down from n//3
        best=None
        for M in range(n//3, 1, -1):
            r=solve(n,M,20)
            if isinstance(r,list): best=M; break
        print(n,best, round(n/best,3) if best else None, flush=True)

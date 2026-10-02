"""Block-level planner for the MPS(1) construction (exploratory).
K=2k+1 blocks of size t, N=K t+1. Central block k: queens triple gadget TQ(k,D).
Absorber: two low blocks A1<A2 paired (reverse-sorted) with the 2t free points of high blocks k+D-1..k+D+1.
Remaining blocks: orthomorphism pair blocks PO(X,Y) with Y>=2X+2, 2Y-X>=K+1, distinct differences."""
import sys
from ortools.sat.python import cp_model


def plan(k, tl=60):
    K = 2 * k + 1
    for D in range((k + 2) // 2, k):  # 2D>=k+2, D<=k-1
        if 2 * D < k + 2:
            continue
        lows_all = [x for x in range(0, k) if x != k - D]
        highs = [y for y in range(k + 1, 2 * k + 1) if y not in (k + D - 1, k + D, k + D + 1)]
        for A2 in lows_all:
            for A1 in lows_all:
                if A1 >= A2:
                    continue
                if A2 > (k + D - 3) / 2 or A2 > 2 * D - 4:
                    continue
                res = set(range(k + D - A2 - 2, k + D + 2 - A1 + 1))
                if D in res:
                    continue
                lows = [x for x in lows_all if x not in (A1, A2)]
                if len(lows) != len(highs):
                    continue
                m = cp_model.CpModel()
                v = {}
                for x in lows:
                    for y in highs:
                        if y >= 2 * x + 2 and 2 * y - x >= K + 1 and (y - x) != D and (y - x) not in res:
                            v[x, y] = m.NewBoolVar('')
                ok = True
                for x in lows:
                    l = [v[a] for a in v if a[0] == x]
                    if not l:
                        ok = False
                        break
                    m.AddExactlyOne(l)
                if not ok:
                    continue
                for y in highs:
                    l = [v[a] for a in v if a[1] == y]
                    if not l:
                        ok = False
                        break
                    m.AddExactlyOne(l)
                if not ok:
                    continue
                for c in range(1, 2 * k + 1):
                    l = [v[a] for a in v if a[1] - a[0] == c]
                    if len(l) > 1:
                        m.AddAtMostOne(l)
                s = cp_model.CpSolver()
                s.parameters.max_time_in_seconds = tl
                s.parameters.num_workers = 4
                r = s.Solve(m)
                if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                    return dict(k=k, K=K, D=D, A=(A1, A2), pairs=sorted(a for a in v if s.Value(v[a])))
    return None


if __name__ == '__main__':
    for k in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        p = plan(k)
        print(k, p, flush=True)

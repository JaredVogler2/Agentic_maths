"""Independent cross-check of the A2 reduction: NO reductions, NO symmetry breaking.
Enumerate every multiset of nonzero job vectors in {0..B}^m (job length <= B) with every machine load <= B, keep those
with beta* = B exactly, and compute max C* with the CP-SAT oracle (A2 uses the DFS oracle). Small B only.
Usage: python3 brute.py m B"""
import itertools, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "A0_tools"))
import cpsat_solver
m, B = int(sys.argv[1]), int(sys.argv[2])
V = [v for v in itertools.product(range(B + 1), repeat=m) if 0 < sum(v) <= B]
count = 0; best = -1; hist = {}
load = [0] * m; chosen = []
def rec(start):
    global count, best
    if chosen and max(load) == B or (chosen and max(sum(c) for c in chosen) == B):
        P = [[c[i] for c in chosen] for i in range(m)]
        st, C, _ = cpsat_solver.solve(P)
        assert st == "OPTIMAL"
        count += 1; hist[C] = hist.get(C, 0) + 1; best = max(best, C)
    for k in range(start, len(V)):
        v = V[k]
        if all(load[i] + v[i] <= B for i in range(m)):
            chosen.append(v)
            for i in range(m): load[i] += v[i]
            rec(k)
            for i in range(m): load[i] -= v[i]
            chosen.pop()
rec(0)
print(json.dumps({"m": m, "B": B, "instances_with_beta_eq_B": count, "C_histogram": hist, "max_C": best}))

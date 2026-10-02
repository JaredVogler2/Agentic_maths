"""Coarse model v5: every triple block TQ(S,D) (thirds window w=S+D) is bundled with a local absorber that uses
low blocks X, X+1, the free parts of high blocks w-1, w, w+1 and the two full moduli intervals c=w-1-X, c+1.
Requires strict validity of all cross pairs (X..X+1) x (w-1..w+1). Mirrors allowed. Pairs PZ/PW otherwise."""
import sys, json
from ortools.sat.python import cp_model
from coarse3 import zok, wok
def strict(X, Y, K):
    return 0 <= X < Y < K and Y >= 2 * X + 2 and 2 * Y - X >= K + 1
def tq_ok(S, D, K):
    return 2 * D >= S + 1 and S + 2 * D >= K + 1 and S + D <= K - 2 and S >= D
def solve(K, tl=60, workers=4, seed=0, quads=True):
    m = cp_model.CpModel(); full = {b: [] for b in range(K)}; usec = {}; gad = []
    M = lambda b: K - 1 - b
    def add(name, args, blocks, cs):
        if len(set(blocks)) != len(blocks) or any(not 0 <= b < K for b in blocks): return
        v = m.NewBoolVar(''); gad.append((v, name, args))
        for b in blocks: full[b].append(v)
        for c in cs: usec.setdefault(c, []).append(v)
    for X in range(K):
        for Y in range(X + 1, K):
            if zok(X, Y, K): add('PZ', (X, Y), [X, Y], [Y - X])
            elif wok(X, Y, K): add('PW', (X, Y), [X, Y], [Y - X])
    for S in range(K):
        for D in range(1, K):
            if not tq_ok(S, D, K): continue
            w = S + D
            for X in range(K):
                if strict(X + 1, w - 1, K):
                    blocks = [S, S - D, w - 1, w, w + 1, X, X + 1]
                    cs = [D, w - 1 - X, w - X]
                    add('TQA', (S, D, X), blocks, cs)
                    add('MTQA', (S, D, X), [M(b) for b in blocks], cs)
    if quads:
        for S in range(K):
            for D in range(1, K):
                if not (2 * D >= S + 1 and S >= D and S + 2 * D <= K - 2 and S + 3 * D >= K + 2): continue
                w1, w2 = S + D, S + 2 * D
                X1s = [X for X in range(K) if strict(X + 1, w1 - 1, K)]
                X2s = [X for X in range(K) if strict(X + 1, w2 - 1, K)]
                for X1 in X1s:
                    for X2 in X2s:
                        blocks = [S, S - D, w1 - 1, w1, w1 + 1, w2 - 1, w2, w2 + 1, X1, X1 + 1, X2, X2 + 1]
                        cs = [D, w1 - 1 - X1, w1 - X1, w2 - 1 - X2, w2 - X2]
                        if len(set(cs)) < 5: continue
                        add('QQA', (S, D, X1, X2), blocks, cs)
                        add('MQQA', (S, D, X1, X2), [M(b) for b in blocks], cs)
    for b in range(K): m.AddExactlyOne(full[b])
    for c, l in usec.items():
        if len(l) > 1: m.AddAtMostOne(l)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = workers
    s.parameters.random_seed = seed
    r = s.Solve(m)
    st = {cp_model.OPTIMAL: 'FEAS', cp_model.FEASIBLE: 'FEAS', cp_model.INFEASIBLE: 'INFEAS'}.get(r, 'UNKNOWN')
    return st, [(n, a) for v, n, a in gad if st == 'FEAS' and s.Value(v)], len(gad)
if __name__ == '__main__':
    for K in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        st, p, n = solve(K, float(sys.argv[3]) if len(sys.argv) > 3 else 60)
        print(json.dumps({'K': K, 'status': st, 'ngadgets': n, 'plan': p}), flush=True)

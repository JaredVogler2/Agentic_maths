"""Solver-free blow-up of any coarse6 plan whose run absorbers are of type g1 (mirrored or not).

usage: python3 explicit_general.py plans/K46.json t [t ...]
Uses Lemmas 1-5 of research/P05_MPS1_CONSTRUCTION_2026-10-02.md (run length r >= 1; for r = 1 the free set of the
run is ([0,t)\\lo) in s-1, lo u hi in s, ([0,t)\\hi) in s+1, which is the same B / T' decomposition).
"""
import sys, json
from explicit_k45 import check


def pieces(t):
    h = (t - 1) // 2
    if t % 6 == 1:
        k = (t - 1) // 6
        return {h + 1 + 3 * i for i in range(k)}, {1 + 3 * i for i in range(k)}
    k = (t - 5) // 6
    return {h + 1 + 3 * i for i in range(k + 1)}, {3 * i for i in range(k + 1)}


def construct(K, plan, t):
    assert t >= 5 and t % 2 == 1 and t % 3 != 0
    h = (t - 1) // 2
    N = K * t + 1
    P = lambda b, o: b * t + 1 + o
    mir = lambda cl: [sorted(N - p for p in c) for c in cl]
    out = []
    for name, args in plan:
        if name in ('PZ', 'PW'):
            X, Y = args
            if name == 'PW':
                X, Y = K - 1 - Y, K - 1 - X
            g = [[P(X, j), P(Y, (2 * j + 1) % t)] for j in range(t)]
            out += mir(g) if name == 'PW' else g
        elif name in ('TQ', 'MTQ'):
            S, D = args
            g = []
            for j in range(t):
                d = D * t - h + j
                s = P(S, (2 * j) % t)
                g.append([s - d, s, s + d])
            out += mir(g) if name == 'MTQ' else g
        elif name in ('ABSA', 'ABSMA'):
            s0, e0, X, tag = args
            assert tag == 'g1'
            lo, hi = pieces(t)
            cuts = [0, h, t, t + h + 1, 2 * t] if t % 6 == 1 else [0, h + 1, t, t + h, 2 * t]
            B = {y for y in range(t) if y not in lo} | {y + t for y in hi}
            g = []
            for a, b in zip(cuts, cuts[1:]):
                for x in range(a, b):
                    y = a + b - 1 - x
                    g.append([P(X, 0) + x, (P(s0 - 1, 0) if y in B else P(e0, 0)) + y])
            out += mir(g) if name == 'ABSMA' else g
        else:
            raise ValueError(name)
    return out


if __name__ == '__main__':
    rec = json.load(open(sys.argv[1]))
    K, plan = rec['K'], rec['plan']
    for t in map(int, sys.argv[2:]):
        cl = construct(K, plan, t)
        mn, mx = check(cl, K * t)
        print('K=%d t=%d n=%d classes=%d moduli [%d, %d] ratio %.4f' % (K, t, K * t, len(cl), mn, mx, K * t / mn), flush=True)


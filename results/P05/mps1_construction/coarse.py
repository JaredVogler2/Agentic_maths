"""Block-level (coarse) planner for the blow-up construction (MPS open problem (1)).

K blocks 0..K-1.  Gadgets (see gadgets.py), each using one or more block differences c
(the fine moduli then lie in I(c) = [ct-h, ct+h]):
  PZ(X,Y)    pair block, Z-type: Y>=2X+1, 2Y-X>=K+1                    uses c=Y-X
  PW(X,Y)    pair block, W-type: 2Y-X>=K, Y>=2X+2                      uses c=Y-X
  TQ(S,D)    triple block: middles S, firsts S-D (full); thirds pieces lo/mid/hi in S+D-1, S+D, S+D+1
             needs 2D>=S+1, S+2D>=K+1, S+D<=K-2, S>=D                  uses c=D
  MQ(S0,D)   mirror of TQ(S0,D)                                         uses c=D
  AZ(X,Y1,R1,Y2)  split absorber: low block X -> piece set R1 of block Y1 and its complement of block Y2
             (Z-type conditions for (X,Y1) and (X,Y2))                  uses c=Y1-X and c=Y2-X
  AW(...)    mirror of AZ.
A block is covered either fully by one gadget, or piecewise in the 'A' piece system (lo,mid,hi:
thirds of TQ, targets of AZ) or the 'B' system (mirror pieces: firsts of MQ, targets of AW).
"""
import sys, json, itertools
from ortools.sat.python import cp_model

TYPES = ('lo', 'mid', 'hi')
SPLITS = [(('lo',), ('mid', 'hi')), (('mid',), ('lo', 'hi')), (('hi',), ('lo', 'mid'))]


def zok(X, Y, K):
    return Y >= 2 * X + 1 and 2 * Y - X >= K + 1


def wok(X, Y, K):
    return 2 * Y - X >= K and Y >= 2 * X + 2


def tqok(S, D, K):
    return 2 * D >= S + 1 and S + 2 * D >= K + 1 and S + D <= K - 2 and S >= D


def solve(K, tl=120, workers=4, use_absorbers=True, cmin=1):
    m = cp_model.CpModel()
    full = {b: [] for b in range(K)}
    piece = {(b, sysn, tau): [] for b in range(K) for sysn in 'AB' for tau in TYPES}
    usec = {}
    gad = []

    def add(name, args, fulls, pieces, cs):
        if any((c[0] if isinstance(c, tuple) else c) < cmin for c in cs):
            return
        v = m.NewBoolVar(name)
        gad.append((v, name, args))
        for b in fulls:
            full[b].append(v)
        for key in pieces:
            piece[key].append(v)
        for c in cs:
            if isinstance(c, tuple):
                usec.setdefault(c, []).append(v)
            else:
                for tau in TYPES:
                    usec.setdefault((c, tau), []).append(v)

    for X in range(K):
        for Y in range(X + 1, K):
            if zok(X, Y, K):
                add('PZ', (X, Y), [X, Y], [], [Y - X])
            elif wok(X, Y, K):
                add('PW', (X, Y), [X, Y], [], [Y - X])
    for S in range(K):
        for D in range(1, K):
            if tqok(S, D, K):
                add('TQ', (S, D), [S, S - D], [(S + D - 1, 'A', 'lo'), (S + D, 'A', 'mid'), (S + D + 1, 'A', 'hi')], [D])
                # mirror: blocks b -> K-1-b
                add('MQ', (S, D), [K - 1 - S, K - 1 - (S - D)],
                    [(K - 1 - (S + D - 1), 'B', 'lo'), (K - 1 - (S + D), 'B', 'mid'), (K - 1 - (S + D + 1), 'B', 'hi')], [D])
    if use_absorbers:
        for X in range(K):
            for Y1 in range(X + 1, K):
                if not zok(X, Y1, K):
                    continue
                for Y2 in range(X + 1, K):
                    if Y2 == Y1 or not zok(X, Y2, K):
                        continue
                    for R1, R2 in SPLITS:
                        pcs = [(Y1, 'A', tau) for tau in R1] + [(Y2, 'A', tau) for tau in R2]
                        add('AZ', (X, Y1, R1, Y2), [X], pcs, [(Y1 - X, tau) for tau in R1] + [(Y2 - X, tau) for tau in R2])
                        # mirror: low block X -> high block K-1-X, targets K-1-Y
                        pcsm = [(K - 1 - Y1, 'B', tau) for tau in R1] + [(K - 1 - Y2, 'B', tau) for tau in R2]
                        add('AW', (X, Y1, R1, Y2), [K - 1 - X], pcsm, [(Y1 - X, tau) for tau in R1] + [(Y2 - X, tau) for tau in R2])
    useA = {b: m.NewBoolVar('') for b in range(K)}
    useB = {b: m.NewBoolVar('') for b in range(K)}
    for b in range(K):
        m.Add(sum(full[b]) + useA[b] + useB[b] == 1)
        for tau in TYPES:
            m.Add(sum(piece[b, 'A', tau]) == useA[b])
            m.Add(sum(piece[b, 'B', tau]) == useB[b])
    for c, l in usec.items():
        if len(l) > 1:
            m.AddAtMostOne(l)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    r = s.Solve(m)
    st = {cp_model.OPTIMAL: 'FEAS', cp_model.FEASIBLE: 'FEAS', cp_model.INFEASIBLE: 'INFEAS'}.get(r, 'UNKNOWN')
    plan = [(name, args) for v, name, args in gad if st == 'FEAS' and s.Value(v)]
    return st, plan


if __name__ == '__main__':
    K0, K1 = int(sys.argv[1]), int(sys.argv[2])
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    cmin = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    for K in range(K0, K1 + 1):
        st, plan = solve(K, tl, cmin=cmin)
        print(json.dumps({'K': K, 'status': st, 'plan': plan}), flush=True)

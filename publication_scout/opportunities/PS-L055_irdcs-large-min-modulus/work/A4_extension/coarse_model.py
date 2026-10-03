# Adapted from results/P05/mps1_construction/coarse6.py at 353305b.
"""Coarse model v6 (MPS open problem (1)): smear-free block plan with runs of triple windows.

Gadgets on K blocks:
  PZ/PW(X,Y)     pair blocks, difference Y-X.
  TQ(S,D)        triple block: blocks S (middles), S-D (firsts), w=S+D (thirds window); modulus D.
  MTQ(S,D)       its mirror (blocks K-1-S, K-1-S+D, K-1-w).
A *run* is a maximal interval [s,e] of consecutive TQ windows.  The smeared thirds of a run leave 2t free points in
blocks s-1, s, e, e+1; they are absorbed (verified computationally) by two low blocks X, X' with pairs whose moduli
fill I(s-1-X) and I(e+1-X'), where X' = X+1 ('g1') or X' = X+(e-s+1) ('gr').  All cross pairs must be strict.
Mirrored runs likewise.  QQ blocks (with C-windows) optional.
"""
import sys, json
from ortools.sat.python import cp_model
def zok(X,Y,K):
    return 0 <= X < Y < K and Y >= 2*X+1 and 2*Y-X >= K+1

def wok(X,Y,K):
    return 0 <= X < Y < K and Y >= 2*X+2 and 2*Y-X >= K


def strict(X, Y, K):
    return 0 <= X < Y < K and Y >= 2 * X + 2 and 2 * Y - X >= K + 1


def tq_ok(S, D, K):
    return 2 * D >= S + 1 and S + 2 * D >= K + 1 and S + D <= K - 2 and S >= D


def qq_ok(S, D, K):
    return 2 * D >= S + 1 and S >= D and S + 2 * D <= K - 2 and S + 3 * D >= K + 2


def solve(K, tl=60, workers=4, quads=False, maxrun=None, seed=0, minc=1):
    m = cp_model.CpModel()
    full = {b: [] for b in range(K)}
    usec = {}
    gad = []
    M = lambda b: K - 1 - b
    # window indicators per system: ('A',False) TQ thirds high; ('A',True) mirrored; ('C',..) QQ fourths
    systems = [('A', False), ('A', True)] + ([('C', False), ('C', True)] if quads else [])
    wnd = {(sy, b): [] for sy in systems for b in range(-1, K + 1)}

    def add(name, args, blocks, cs, wins=()):
        if len(set(blocks)) != len(blocks) or any(not 0 <= b < K for b in blocks):
            return None
        if min(cs) < minc or len(set(cs)) != len(cs):
            return None
        v = m.NewBoolVar('')
        gad.append((v, name, args))
        for b in blocks:
            full[b].append(v)
        for c in cs:
            usec.setdefault(c, []).append(v)
        for key in wins:
            wnd[key].append(v)
        return v

    for X in range(K):
        for Y in range(X + 1, K):
            if zok(X, Y, K):
                add('PZ', (X, Y), [X, Y], [Y - X])
            elif wok(X, Y, K):
                add('PW', (X, Y), [X, Y], [Y - X])
    for S in range(K):
        for D in range(1, K):
            if tq_ok(S, D, K):
                w = S + D
                add('TQ', (S, D), [S, S - D, w], [D], [(('A', False), w)])
                add('MTQ', (S, D), [M(S), M(S - D), M(w)], [D], [(('A', True), w)])
            if quads and qq_ok(S, D, K):
                w1, w2 = S + D, S + 2 * D
                add('QQ', (S, D), [S, S - D, w1, w2], [D], [(('A', False), w1), (('C', False), w2)])
                add('MQQ', (S, D), [M(S), M(S - D), M(w1), M(w2)], [D], [(('A', True), w1), (('C', True), w2)])
    W = {}
    for sy in systems:
        for b in range(-1, K + 1):
            W[sy, b] = m.NewBoolVar('')
            m.Add(sum(wnd[sy, b]) == W[sy, b])
        m.Add(W[sy, -1] == 0)
        m.Add(W[sy, K] == 0)
    for sy in systems:
        for b in range(K):
            m.Add(W[sy,b] <= W[sy,b-1] + W[sy,b+1])
    # runs
    for sy in systems:
        mir = sy[1]
        for s in range(1, K - 1):
            for e in range(s + 1, K - 1):
                r = e - s + 1
                if maxrun and r > maxrun:
                    break
                run = m.NewBoolVar('')
                lits = [W[sy, b] for b in range(s, e + 1)] + [W[sy, s - 1].Not(), W[sy, e + 1].Not()]
                m.AddBoolAnd(lits).OnlyEnforceIf(run)
                m.AddBoolOr([l.Not() for l in lits]).OnlyEnforceIf(run.Not())
                # absorbers; in mirrored system everything is mirrored (blocks), moduli unchanged
                opts = []
                lo_b, hi_b = s - 1, e + 1  # in unmirrored coordinates of the run
                for X in range(K):
                    for tag, Xp in (('g1', X + 1),):
                        if tag == 'gr' and r == 1:
                            continue
                        if not (0 <= Xp < K) or not strict(max(X, Xp), lo_b, K):
                            continue
                        blocks = [X, Xp, lo_b, hi_b]
                        if mir:
                            blocks = [M(b) for b in blocks]
                        v = add('ABS' + ('M' if mir else '') + sy[0], (s, e, X, tag), blocks, [lo_b - X, hi_b - Xp])
                        if v is not None:
                            opts.append(v)
                m.Add(sum(opts) == run)
    for b in range(K):
        m.AddExactlyOne(full[b])
    for c, l in usec.items():
        if len(l) > 1:
            m.AddAtMostOne(l)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    s.parameters.random_seed = seed
    r = s.Solve(m)
    st = {cp_model.OPTIMAL: 'FEAS', cp_model.FEASIBLE: 'FEAS', cp_model.INFEASIBLE: 'INFEAS'}.get(r, 'UNKNOWN')
    return st, [(n, a) for v, n, a in gad if st == 'FEAS' and s.Value(v)], len(gad)



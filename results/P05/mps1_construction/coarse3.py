"""Block-level (coarse) planner, version 3: pairs, triples (TQ/TR) and quadruples (QQ), with
piece systems 'A' (TQ/QQ thirds, TR firsts) and 'C' (QQ fourths) and their mirrors 'mA', 'mC'.
Split absorbers AZ/AS exist for each unmirrored system and as mirrors.
Moduli interval I(c): one full user, or pieces of exactly one moduli piece system
('T'+X for AZ targeting system X, 'S'+X for AS with sources in system X), at most one user per piece.
"""
import sys, json, itertools
from ortools.sat.python import cp_model

TYPES = ('lo', 'mid', 'hi')
SYS = ('A', 'C')


def zok(X, Y, K):
    return 0 <= X < Y < K and Y >= 2 * X + 1 and 2 * Y - X >= K + 1


def wok(X, Y, K):
    return 0 <= X < Y < K and 2 * Y - X >= K and Y >= 2 * X + 2


def tqok(S, D, K):
    return 2 * D >= S + 1 and S + 2 * D >= K + 1 and S + D <= K - 2 and S >= D


def trok(S, D, K):
    return S >= D + 1 and 2 * D >= S + 2 and S + D <= K - 1 and S + 2 * D >= K + 1


def qqok(S, D, K):
    return 2 * D >= S + 1 and S >= D and S + 2 * D <= K - 2 and S + 3 * D >= K + 2


def solve(K, tl=120, workers=4, quads=True, splits=True, hint=None, log=False, acond=True, amod=True, trunc=True, rs=True, azas=True, rsmod=True, shapes=None, use_tr=True, fixed=None, use_as=True):
    m = cp_model.CpModel()
    full = {b: [] for b in range(K)}
    allsys = list(SYS) + ['m' + x for x in SYS]
    piece = {(b, sy, tau): [] for b in range(K) for sy in allsys for tau in TYPES}
    mod_full, mod_piece = {}, {}
    gad = []
    M = lambda b: K - 1 - b

    def add(name, args, fulls, pieces, cfull, cpieces, mirror_too=True, droppable=False):
        if droppable:
            pieces = [p for p in pieces if 0 <= p[0] < K]
        for mir in ((False, True) if mirror_too else (False,)):
            if mir:
                fl = [M(b) for b in fulls]
                pc = [(M(b), 'm' + sy, tau) for b, sy, tau in pieces]
            else:
                fl, pc = fulls, pieces
            if any(not (0 <= b < K) for b in fl) or any(not (0 <= b < K) for b, _, _ in pc):
                continue
            gname = ('M' if mir else '') + name
            if fixed is not None and name in ('TQ', 'TR', 'QQ') and (gname, tuple(args)) not in fixed:
                continue
            v = m.NewBoolVar('')
            if fixed is not None and name in ('TQ', 'TR', 'QQ') and (gname, tuple(args)) in fixed:
                m.Add(v == 1)
            gad.append((v, gname, args))
            for b in fl:
                full[b].append(v)
            for key in pc:
                piece[key].append(v)
            for c in cfull:
                mod_full.setdefault(c, []).append(v)
            for key in cpieces:
                mod_piece.setdefault(key, []).append(v)

    def tri(sy, base):
        return [(base - 1, sy, 'lo'), (base, sy, 'mid'), (base + 1, sy, 'hi')]

    for X in range(K):
        for Y in range(X + 1, K):
            if zok(X, Y, K):
                add('PZ', (X, Y), [X, Y], [], [Y - X], [], mirror_too=False)
            elif wok(X, Y, K):
                add('PW', (X, Y), [X, Y], [], [Y - X], [], mirror_too=False)
    for S in range(K):
        for D in range(1, K):
            if 2 * D >= S + 1 and S + 2 * D >= K + 1 and S >= D and S - D >= 0 and S < K:
                add('TQ', (S, D), [S, S - D], tri('A', S + D), [D], [], droppable=trunc)
            if use_tr and 2 * D >= S + 2 and S + D <= K - 1 and S + 2 * D >= K + 1 and (S >= D + 1 or (trunc and S >= 0)):
                add('TR', (S, D), [S, S + D], tri('A', S - D), [D], [], droppable=trunc)
            if quads and 2 * D >= S + 1 and S >= D and S + 3 * D >= K + 2 and S - D >= 0:
                if trunc or S + 2 * D <= K - 2:
                    add('QQ', (S, D), [S, S - D], tri('A', S + D) + tri('C', S + 2 * D), [D], [], droppable=trunc)
    if splits and azas:
        for sy in SYS:
            for X in range(K):
                Ys = [Y for Y in range(K) if (zok(X, Y, K) if acond else X < Y)]
                for single in TYPES:
                    rest = [x for x in TYPES if x != single]
                    for Y1 in Ys:
                        for Y2 in Ys:
                            if Y1 == Y2:
                                continue
                            asg = {single: Y1, rest[0]: Y2, rest[1]: Y2}
                            add('AZ' + sy, (X, asg), [X], [(asg[tau], sy, tau) for tau in TYPES], [],
                                [(asg[tau] - X, 'T' + sy, tau) for tau in TYPES] if amod else [])
            for Y in (range(K) if use_as else []):
                Xs = [X for X in range(K) if (zok(X, Y, K) if acond else X < Y)]
                for single in TYPES:
                    rest = [x for x in TYPES if x != single]
                    for X1 in Xs:
                        for X2 in Xs:
                            if X1 == X2:
                                continue
                            asg = {single: X1, rest[0]: X2, rest[1]: X2}
                            add('AS' + sy, (asg, Y), [Y], [(asg[tau], sy, tau) for tau in TYPES], [],
                                [(Y - asg[tau], 'S' + sy, tau) for tau in TYPES] if amod else [])
    if rs:
        combos = []
        for A1 in (0, 1):  # mid at block Z-1+A1
            for la in (('lo', 'lo'), ('lo', 'hi'), ('hi', 'hi')):
                for b0 in (0, 1):
                    for b1 in (0, 1):
                        pcs = {(A1, 'mid'), (b0, la[0]), (b1, la[1])}
                        if len(pcs) == 3:
                            combos.append(tuple(sorted(pcs)))
        combos = sorted(set(combos)) if shapes is None else shapes
        strict = lambda X, Y: 0 <= X < Y < K and Y >= 2 * X + 2 and 2 * Y - X >= K + 1
        for sy in SYS:
            for Z in range(1, K):
                for X in range(K):
                    if strict(X, Z - 1):
                        cr = list(range(max(1, Z - X - 2), Z - X + 2)) if rsmod else []
                        for cb in combos:
                            add('RSH' + sy, (X, Z, cb), [X], [(Z - 1 + o, sy, tau) for o, tau in cb], cr, [])
                for Y in range(K):
                    if strict(Z, Y):  # low pieces in blocks Z-1, Z; high full block Y
                        cr = list(range(max(1, Y - Z - 1), Y - Z + 3)) if rsmod else []
                        for cb in combos:
                            add('RSL' + sy, (Y, Z, cb), [Y], [(Z - 1 + o, sy, tau) for o, tau in cb], cr, [])
    for b in range(K):
        us = {sy: m.NewBoolVar('') for sy in allsys}
        m.Add(sum(full[b]) + sum(us.values()) == 1)
        for sy in allsys:
            for tau in TYPES:
                m.Add(sum(piece[b, sy, tau]) == us[sy])
    cs = set(mod_full) | {c for c, _, _ in mod_piece}
    psys = sorted({ps for _, ps, _ in mod_piece})
    for c in cs:
        u = {ps: m.NewBoolVar('') for ps in psys}
        m.Add(sum(mod_full.get(c, [])) + sum(u.values()) <= 1)
        for ps in psys:
            for tau in TYPES:
                l = mod_piece.get((c, ps, tau), [])
                if l:
                    m.Add(sum(l) <= u[ps])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    s.parameters.log_search_progress = log
    r = s.Solve(m)
    st = {cp_model.OPTIMAL: 'FEAS', cp_model.FEASIBLE: 'FEAS', cp_model.INFEASIBLE: 'INFEAS'}.get(r, 'UNKNOWN')
    plan = [(name, args) for v, name, args in gad if st == 'FEAS' and s.Value(v)]
    return st, plan, len(gad)


if __name__ == '__main__':
    K0, K1 = int(sys.argv[1]), int(sys.argv[2])
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    w = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    for K in range(K0, K1 + 1):
        st, plan, ng = solve(K, tl, workers=w)
        print(json.dumps({'K': K, 'status': st, 'ngadgets': ng, 'plan': plan}), flush=True)

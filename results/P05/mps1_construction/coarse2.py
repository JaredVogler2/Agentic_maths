"""Block-level (coarse) planner, version 2 (MPS open problem (1)).

K blocks 0..K-1; block differences c index the fine moduli intervals I(c) = [ct-h, ct+h].
Block piece systems: 'A' = (lo, mid, hi) offset sets of chain_pieces(t); 'B' = their mirror images.
Moduli piece systems for an interval I(c): 'T' = Delta(R) = {pi(j)-j : pi(j) in R}, 'S' = Delta'(R) = {pi(j)-j : j in R}.
Gadgets (all Z-type orthomorphism pi(j) = 2j+1 mod t unless mirrored):
  PZ(X,Y), PW(X,Y)              full pair blocks                         full c=Y-X
  TQ(S,D)  middles S, firsts S-D full; thirds A-pieces at S+D-1,S+D,S+D+1   full c=D
  TR(S,D)  middles S, thirds S+D full; firsts A-pieces at S-D-1,S-D,S-D+1   full c=D
  MQ, MR   mirrors (B-pieces)
  AZ(X, {tau: Y})   low block X full, high A-pieces tau at Y_tau          T-piece tau of c=Y_tau-X
  AS({tau: X}, Y)   high block Y full, low A-pieces tau at X_tau          S-piece tau of c=Y-X_tau
  mirrors of AZ, AS  (B-pieces, same moduli pieces)
"""
import sys, json, itertools
from ortools.sat.python import cp_model

TYPES = ('lo', 'mid', 'hi')


def zok(X, Y, K):
    return 0 <= X < Y < K and Y >= 2 * X + 1 and 2 * Y - X >= K + 1


def wok(X, Y, K):
    return 0 <= X < Y < K and 2 * Y - X >= K and Y >= 2 * X + 2


def tqok(S, D, K):
    return 2 * D >= S + 1 and S + 2 * D >= K + 1 and S + D <= K - 2 and S >= D


def trok(S, D, K):
    return S >= D + 1 and 2 * D >= S + 2 and S + D <= K - 1 and S + 2 * D >= K + 1


def assignments(K, three_way):
    """piece -> block assignments for split gadgets: 2-way (one piece alone, two together) and optional 3-way."""
    out = []
    for single in TYPES:
        rest = tuple(x for x in TYPES if x != single)
        out.append(((single,), rest))
    return out


def solve(K, tl=120, workers=4, three_way=False, cmin=1, hint=None):
    m = cp_model.CpModel()
    full = {b: [] for b in range(K)}
    piece = {(b, sy, tau): [] for b in range(K) for sy in 'AB' for tau in TYPES}
    mod_full = {}
    mod_piece = {}
    gad = []

    def add(name, args, fulls, pieces, cfull, cpieces):
        if any(c < cmin for c in cfull) or any(c < cmin for c, _, _ in cpieces):
            return
        v = m.NewBoolVar(name)
        gad.append((v, name, args))
        for b in fulls:
            full[b].append(v)
        for key in pieces:
            piece[key].append(v)
        for c in cfull:
            mod_full.setdefault(c, []).append(v)
        for c, sy, tau in cpieces:
            mod_piece.setdefault((c, sy, tau), []).append(v)

    M = lambda b: K - 1 - b
    for X in range(K):
        for Y in range(X + 1, K):
            if zok(X, Y, K):
                add('PZ', (X, Y), [X, Y], [], [Y - X], [])
            elif wok(X, Y, K):
                add('PW', (X, Y), [X, Y], [], [Y - X], [])
    for S in range(K):
        for D in range(1, K):
            if tqok(S, D, K):
                add('TQ', (S, D), [S, S - D], [(S + D - 1, 'A', 'lo'), (S + D, 'A', 'mid'), (S + D + 1, 'A', 'hi')], [D], [])
                add('MQ', (S, D), [M(S), M(S - D)], [(M(S + D - 1), 'B', 'lo'), (M(S + D), 'B', 'mid'), (M(S + D + 1), 'B', 'hi')], [D], [])
            if trok(S, D, K):
                add('TR', (S, D), [S, S + D], [(S - D - 1, 'A', 'lo'), (S - D, 'A', 'mid'), (S - D + 1, 'A', 'hi')], [D], [])
                add('MR', (S, D), [M(S), M(S + D)], [(M(S - D - 1), 'B', 'lo'), (M(S - D), 'B', 'mid'), (M(S - D + 1), 'B', 'hi')], [D], [])
    # split absorbers
    for X in range(K):
        Ys = [Y for Y in range(K) if zok(X, Y, K)]
        for single in TYPES:
            rest = [x for x in TYPES if x != single]
            for Y1 in Ys:
                for Y2 in Ys:
                    if Y1 == Y2:
                        continue
                    asg = {single: Y1, rest[0]: Y2, rest[1]: Y2}
                    pcs = [(asg[tau], 'A', tau) for tau in TYPES]
                    mp = [(asg[tau] - X, 'T', tau) for tau in TYPES]
                    add('AZ', (X, asg), [X], pcs, [], mp)
                    add('MAZ', (X, asg), [M(X)], [(M(b), 'B', tau) for b, _, tau in pcs], [], mp)
        if three_way:
            for Y1, Y2, Y3 in itertools.permutations(Ys, 3):
                asg = {'lo': Y1, 'mid': Y2, 'hi': Y3}
                pcs = [(asg[tau], 'A', tau) for tau in TYPES]
                mp = [(asg[tau] - X, 'T', tau) for tau in TYPES]
                add('AZ', (X, asg), [X], pcs, [], mp)
                add('MAZ', (X, asg), [M(X)], [(M(b), 'B', tau) for b, _, tau in pcs], [], mp)
    for Y in range(K):
        Xs = [X for X in range(K) if zok(X, Y, K)]
        for single in TYPES:
            rest = [x for x in TYPES if x != single]
            for X1 in Xs:
                for X2 in Xs:
                    if X1 == X2:
                        continue
                    asg = {single: X1, rest[0]: X2, rest[1]: X2}
                    pcs = [(asg[tau], 'A', tau) for tau in TYPES]
                    mp = [(Y - asg[tau], 'S', tau) for tau in TYPES]
                    add('AS', (asg, Y), [Y], pcs, [], mp)
                    add('MAS', (asg, Y), [M(Y)], [(M(b), 'B', tau) for b, _, tau in pcs], [], mp)
        if three_way:
            for X1, X2, X3 in itertools.permutations(Xs, 3):
                asg = {'lo': X1, 'mid': X2, 'hi': X3}
                pcs = [(asg[tau], 'A', tau) for tau in TYPES]
                mp = [(Y - asg[tau], 'S', tau) for tau in TYPES]
                add('AS', (asg, Y), [Y], pcs, [], mp)
                add('MAS', (asg, Y), [M(Y)], [(M(b), 'B', tau) for b, _, tau in pcs], [], mp)
    for b in range(K):
        uA, uB = m.NewBoolVar(''), m.NewBoolVar('')
        m.Add(sum(full[b]) + uA + uB == 1)
        for tau in TYPES:
            m.Add(sum(piece[b, 'A', tau]) == uA)
            m.Add(sum(piece[b, 'B', tau]) == uB)
    cs = set(mod_full) | {c for c, _, _ in mod_piece}
    for c in cs:
        f = mod_full.get(c, [])
        # each of the 3 T-pieces and 3 S-pieces of I(c): a full user excludes all piece users; T and S cannot mix
        uT, uS = m.NewBoolVar(''), m.NewBoolVar('')
        m.Add(sum(f) + uT + uS <= 1)
        for tau in TYPES:
            m.Add(sum(mod_piece.get((c, 'T', tau), [])) <= uT)
            m.Add(sum(mod_piece.get((c, 'S', tau), [])) <= uS)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    r = s.Solve(m)
    st = {cp_model.OPTIMAL: 'FEAS', cp_model.FEASIBLE: 'FEAS', cp_model.INFEASIBLE: 'INFEAS'}.get(r, 'UNKNOWN')
    plan = [(name, args) for v, name, args in gad if st == 'FEAS' and s.Value(v)]
    return st, plan, len(gad)


if __name__ == '__main__':
    K0, K1 = int(sys.argv[1]), int(sys.argv[2])
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 120
    tw = len(sys.argv) > 4 and sys.argv[4] == '3'
    for K in range(K0, K1 + 1):
        st, plan, ng = solve(K, tl, three_way=tw)
        print(json.dumps({'K': K, 'status': st, 'ngadgets': ng, 'plan': plan}), flush=True)

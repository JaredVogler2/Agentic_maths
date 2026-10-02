"""Structured coarse planner (MPS open problem (1)).

Right of the centre: a TQ chain S_i = s0-i, D_i = d0+2i (i < r), thirds windows s0+d0+i consecutive and running off
the top (last window >= K), so only its bottom end (blocks Z-1: mid,hi free; Z: hi free; Z = s0+d0) needs an absorber.
Left of the centre: the mirror image of a second TQ chain (s1, d1, r1) with disjoint moduli.
Absorbers: reverse-sorted (RS) from one full strict-valid block, reserving coarse differences [Z-X-2, Z-X+1].
Everything else: pair blocks PZ/PW with distinct differences (CP-SAT).  Optional extra isolated QQ/TQ gadgets: none.
"""
import sys, json
from ortools.sat.python import cp_model
from coarse3 import zok, wok


def chain_ok(K, s0, d0, r):
    if r < 2:
        return False
    for i in range(r):
        S, D = s0 - i, d0 + 2 * i
        if not (2 * D >= S + 1 and S + 2 * D >= K + 1 and S >= D and S - D >= 0):
            return False
    return s0 + d0 + r - 1 >= K


def chain_blocks(K, s0, d0, r):
    """full blocks used (middles, firsts, full thirds blocks) and the bottom pieces' blocks Z-1, Z."""
    full = set()
    for i in range(r):
        S, D = s0 - i, d0 + 2 * i
        full |= {S, S - D}
    Z = s0 + d0
    for b in range(Z + 1, K):
        full.add(b)
    return full, Z, [d0 + 2 * i for i in range(r)]


def strict(X, Y, K):
    return 0 <= X < Y < K and Y >= 2 * X + 2 and 2 * Y - X >= K + 1


def solve_pairs(K, used, cused, absorbers, tl=30):
    """absorbers: list of (kind, Z) with kind 'H' (high pieces at Z-1,Z, needs a low block X) or
    'L' (mirror: low pieces at Z-1,Z (mirrored coords), needs a high block)."""
    m = cp_model.CpModel()
    free = [b for b in range(K) if b not in used]
    cov = {b: [] for b in free}
    cuse = {}
    gad = []
    for X in free:
        for Y in free:
            if Y > X and (zok(X, Y, K) or wok(X, Y, K)) and (Y - X) not in cused:
                v = m.NewBoolVar('')
                gad.append((v, ('PZ' if zok(X, Y, K) else 'PW', (X, Y))))
                cov[X].append(v); cov[Y].append(v); cuse.setdefault(Y - X, []).append(v)
    for ai, (kind, Z) in enumerate(absorbers):
        opts = []
        for X in range(K):
            if kind == 'H' and X in cov and strict(X, Z - 1, K):
                cr = list(range(Z - X - 2, Z - X + 2))
                blk = X
            elif kind == 'L' and (K - 1 - X) in cov and strict(X, Z - 1, K):
                cr = list(range(Z - X - 2, Z - X + 2))
                blk = K - 1 - X
            else:
                continue
            if any(c in cused or c < 1 for c in cr):
                continue
            v = m.NewBoolVar('')
            opts.append(v)
            gad.append((v, ('RS' + kind, (X, Z))))
            cov[blk].append(v)
            for c in cr:
                cuse.setdefault(c, []).append(v)
        if not opts:
            return 'INFEAS', None
        m.AddExactlyOne(opts)
    for b in free:
        if not cov[b]:
            return 'INFEAS', None
        m.AddExactlyOne(cov[b])
    for c, l in cuse.items():
        if len(l) > 1:
            m.AddAtMostOne(l)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = 4
    r = s.Solve(m)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return 'FEAS', [g for v, g in gad if s.Value(v)]
    return ('INFEAS' if r == cp_model.INFEASIBLE else 'UNKNOWN'), None


def search(K, tl=30, maxtries=400):
    chains = [(s0, d0, r) for s0 in range(K) for d0 in range(1, K) for r in range(2, 8) if chain_ok(K, s0, d0, r)]
    tries = 0
    for (s0, d0, r) in chains:
        f0, Z0, D0 = chain_blocks(K, s0, d0, r)
        for (s1, d1, r1) in chains:
            D1 = [d1 + 2 * i for i in range(r1)]
            if set(D0) & set(D1):
                continue
            f1, Z1, _ = chain_blocks(K, s1, d1, r1)
            f1m = {K - 1 - b for b in f1}
            pz0 = {Z0 - 1, Z0}
            pz1 = {K - 1 - (Z1 - 1), K - 1 - Z1}
            blocks0 = f0 | pz0
            blocks1 = f1m | pz1
            if blocks0 & blocks1:
                continue
            tries += 1
            if tries > maxtries:
                return None
            st, sol = solve_pairs(K, blocks0 | blocks1, set(D0) | set(D1), [('H', Z0), ('L', Z1)], tl)
            if st == 'FEAS':
                plan = [('TQ', (s0 - i, d0 + 2 * i)) for i in range(r)] + \
                       [('MTQ', (s1 - i, d1 + 2 * i)) for i in range(r1)] + sol
                return {'K': K, 'chains': [(s0, d0, r), (s1, d1, r1)], 'plan': plan}
    return None


if __name__ == '__main__':
    for K in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        res = search(K, tl=float(sys.argv[3]) if len(sys.argv) > 3 else 20)
        print(json.dumps({'K': K, 'result': res}), flush=True)

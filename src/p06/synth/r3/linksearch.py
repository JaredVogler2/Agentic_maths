#!/usr/bin/env python3
"""R3: search for coupled local moves on the W-frame (k = 2) that, together with the single-row
bubbling moves, make every connected component of W(n,2) contain equally many Gog and Mo objects
(at most one of each).  Such a move set defines a bijection Gog -> Mo preserving (s,t) (the moves
preserve s and t; components are stat-homogeneous).

Grammar of a coupled move at window i (1-based columns i, i+1 of both rows):
  trigger  = conjunction of atoms on (a0,a1,b0,b1) = (A_i, A_{i+1}, B_i, B_{i+1})
  action   = (A-action, B-action), each one of:
     id      (u, v) -> (u, v)
     swap    (u, v) -> (v, u)
     bub     (u, v) -> (v - 1, u)
     over    (u, v) -> (v - 1, u + 1)
     under   (u, v) -> (v, u + 1)        (reverse bubble)
     dsw     (u, v) -> (v + 1, u - 1)
  A move is applied only if its result is in W and it preserves (s,t).

Usage: python3 linksearch.py NMAX
"""
import itertools
import sys
from collections import Counter, defaultdict

from rewrite import in_W, is_gog, is_mo, st

ACTS = {
    'id': lambda u, v: (u, v),
    'swap': lambda u, v: (v, u),
    'bub': lambda u, v: (v - 1, u),
    'over': lambda u, v: (v - 1, u + 1),
    'under': lambda u, v: (v, u + 1),
    'dsw': lambda u, v: (v + 1, u - 1),
}

ATOMS = {
    'bjump': lambda a0, a1, b0, b1: b1 - b0 >= 2,
    'bstep1': lambda a0, a1, b0, b1: b1 - b0 == 1,
    'bflat': lambda a0, a1, b0, b1: b1 == b0,
    'bdesc': lambda a0, a1, b0, b1: b1 < b0,
    'ajump': lambda a0, a1, b0, b1: a1 - a0 >= 2,
    'astep1': lambda a0, a1, b0, b1: a1 - a0 == 1,
    'aflat': lambda a0, a1, b0, b1: a1 == a0,
    'adesc': lambda a0, a1, b0, b1: a1 < a0,
    'osc': lambda a0, a1, b0, b1: a1 == b0 + 1,
    'a1leb0': lambda a0, a1, b0, b1: a1 <= b0,
    'a0eqb0': lambda a0, a1, b0, b1: a0 == b0,
    'a0ltb0': lambda a0, a1, b0, b1: a0 < b0,
    'a1eqb1': lambda a0, a1, b0, b1: a1 == b1,
    'a1ltb1': lambda a0, a1, b0, b1: a1 < b1,
}


def all_W(n):
    rngA = [range(1, i + 2) for i in range(n)]
    rngB = [range(1, i + 2) for i in range(n - 1)]
    out = []
    for A in itertools.product(*rngA):
        if A[0] != 1:
            continue
        for B in itertools.product(*rngB):
            if B[0] != 1:
                continue
            S = (A, B)
            if in_W(S):
                out.append(S)
    return out


def single_moves(S, n):
    A, B = S
    for i in range(n - 1):
        if A[i + 1] >= A[i] + 2:
            A2 = list(A)
            A2[i], A2[i + 1] = A[i + 1] - 1, A[i]
            T = (tuple(A2), B)
            if in_W(T):
                yield T
        if i + 1 < n - 1 and B[i + 1] >= B[i] + 2:
            B2 = list(B)
            B2[i], B2[i + 1] = B[i + 1] - 1, B[i]
            T = (A, tuple(B2))
            if in_W(T):
                yield T


def coupled(S, n, rule):
    trig, aact, bact = rule
    A, B = S
    for i in range(n - 2):          # need B_{i+1} (0-based i+1 <= n-2)
        a0, a1, b0, b1 = A[i], A[i + 1], B[i], B[i + 1]
        if all(ATOMS[t](a0, a1, b0, b1) for t in trig):
            na0, na1 = ACTS[aact](a0, a1)
            nb0, nb1 = ACTS[bact](b0, b1)
            A2 = list(A)
            B2 = list(B)
            A2[i], A2[i + 1] = na0, na1
            B2[i], B2[i + 1] = nb0, nb1
            T = (tuple(A2), tuple(B2))
            if T != S and in_W(T) and st(T) == st(S):
                yield T


class UF:
    def __init__(self):
        self.p = {}

    def f(self, x):
        p = self.p
        p.setdefault(x, x)
        r = x
        while p[r] != r:
            r = p[r]
        while p[x] != r:
            p[x], x = r, p[x]
        return r

    def u(self, a, b):
        ra, rb = self.f(a), self.f(b)
        if ra != rb:
            self.p[ra] = rb


def component_types(n, Ws, base_edges, rules):
    uf = UF()
    for S, T in base_edges:
        uf.u(S, T)
    for S in Ws:
        uf.f(S)
        for rule in rules:
            for T in coupled(S, n, rule):
                uf.u(S, T)
    comp = defaultdict(lambda: [0, 0])
    for S in Ws:
        c = comp[uf.f(S)]
        c[0] += is_gog(S)
        c[1] += is_mo(S)
    return Counter(tuple(v) for v in comp.values())


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    data = {}
    for n in range(4, nmax + 1):
        Ws = all_W(n)
        edges = [(S, T) for S in Ws for T in single_moves(S, n)]
        data[n] = (Ws, edges)
        print("n", n, "|W|", len(Ws), "base", sorted(component_types(n, Ws, edges, []).items()),
              flush=True)
    # enumerate single rules: trigger = 1..3 atoms, actions any pair (not both id)
    atom_names = list(ATOMS)
    trigs = [()]
    for r in (1, 2, 3):
        trigs += list(itertools.combinations(atom_names, r))
    acts = [(x, y) for x in ACTS for y in ACTS if not (x == 'id' and y == 'id')]
    good = []
    tested = 0
    for trig in trigs:
        for aact, bact in acts:
            rule = (trig, aact, bact)
            tested += 1
            ok = True
            score = []
            for n in range(4, nmax + 1):
                Ws, edges = data[n]
                ct = component_types(n, Ws, edges, [rule])
                bad = sum(v for k, v in ct.items() if k[0] > 1 or k[1] > 1 or (k[0] != k[1] and False))
                if bad:
                    ok = False
                    break
                score.append(ct.get((1, 1), 0))
                if n == 4 and ct.get((1, 1), 0) <= 30:
                    ok = False
                    break
            if ok:
                good.append((score, rule))
    good.sort(reverse=True)
    print("tested", tested, "rules; improving and conflict-free:", len(good))
    for sc, rule in good[:40]:
        print(sc, rule)


if __name__ == "__main__":
    main()

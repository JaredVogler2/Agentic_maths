#!/usr/bin/env python3
"""Rotation-poset structure of an instance, computed from the stable-matching lattice itself
(verification/smp.py: Gale-Shapley + exposed rotations; poset = containment of rotation sets):
rotation r <= s iff every stable matching whose rotation set contains s also contains r.
Reports: #stable, #rotations R, rotation sizes, height, width (Dilworth via bipartite matching),
connected components of the comparability graph with their ideal counts, #Hasse edges, and
the number of stable partners per person."""
import os, sys, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
import smp

def analyse(path):
    MP, WP = smp.read_instance(path)
    n = len(MP); MR, WR = smp.ranks(MP), smp.ranks(WP)
    cnt, allm = smp.count_lattice(MP, WP, return_all=True)
    # rotations along one maximal chain
    cur = tuple(smp.gale_shapley(MP, WP)); rots = []
    while True:
        rs, nxt = smp.exposed_rotations(MP, WP, cur, WR, MR)
        if not rs: break
        cyc = rs[0]
        rots.append(tuple((m, cur[m], cur[nxt[m]]) for m in cyc))
        cur = tuple(smp.eliminate(cur, cyc, nxt))
    R = len(rots)
    def rotset(M):
        return frozenset(i for i, r in enumerate(rots) if MR[r[0][0]][M[r[0][0]]] > MR[r[0][0]][r[0][1]])
    ideals = [rotset(M) for M in allm]
    assert len(set(ideals)) == cnt
    down = []
    for i in range(R):
        S = None
        for I in ideals:
            if i in I: S = I if S is None else S & I
        down.append(S)
    leq = [[i in down[j] for j in range(R)] for i in range(R)]  # leq[i][j]: i <= j
    # closure check: ideals are exactly the down-closed sets (count them independently)
    order = sorted(range(R), key=lambda j: len(down[j]))
    def count_ideals(elems):
        elems = list(elems)
        def rec(k, I):
            if k == len(elems): return 1
            e = elems[k]
            c = rec(k + 1, I)
            if (down[e] - {e}) <= I: c += rec(k + 1, I | {e})
            return c
        return rec(0, frozenset())
    # height
    h = {}
    for j in order:
        h[j] = 1 + max([h[i] for i in down[j] if i != j] or [0])
    height = max(h.values())
    # width = R - maximum matching in strict-comparability bipartite graph
    adj = [[j for j in range(R) if j != i and leq[i][j]] for i in range(R)]
    match_r = [-1] * R
    def aug(u, seen):
        for v in adj[u]:
            if v in seen: continue
            seen.add(v)
            if match_r[v] < 0 or aug(match_r[v], seen):
                match_r[v] = u; return True
        return False
    mm = sum(aug(u, set()) for u in range(R))
    width = R - mm
    # components
    par = list(range(R))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for i in range(R):
        for j in range(R):
            if i != j and leq[i][j]: par[f(i)] = f(j)
    comps = collections.defaultdict(list)
    for i in range(R): comps[f(i)].append(i)
    comp_info = sorted(((len(c), count_ideals(sorted(c, key=lambda j: len(down[j])))) for c in comps.values()), reverse=True)
    prod = 1
    for _, c in comp_info: prod *= c
    assert prod == cnt, (prod, cnt)
    hasse = sum(1 for i in range(R) for j in range(R) if i != j and leq[i][j] and
                not any(k not in (i, j) and leq[i][k] and leq[k][j] for k in range(R)))
    sizes = collections.Counter(len(r) for r in rots)
    partners_m = [len({M[m] for M in allm}) for m in range(n)]
    partners_w = [len({M.index(w) for M in allm}) for w in range(n)]
    # minimal / maximal elements
    mins = sum(1 for j in range(R) if len(down[j]) == 1)
    maxs = sum(1 for i in range(R) if not any(i != j and leq[i][j] for j in range(R)))
    return dict(n=n, stable=cnt, R=R, rot_sizes=dict(sorted(sizes.items())), height=height, width=width,
                hasse_edges=hasse, minimal=mins, maximal=maxs, components=comp_info,
                partners_men=sorted(partners_m), partners_women=sorted(partners_w))

if __name__ == "__main__":
    nchecked = 0
    for p in sys.argv[1:]:
        print(os.path.relpath(p), analyse(p)); nchecked += 1
    print(f"analysed {nchecked} instances")

"""ZZ polynomial of 44:38 from my own spiral graph, and search over ALL 6-cycles (facial or not)."""
import itertools, sys
sys.path.insert(0, '.')
from rt_fullerene import *
G, faces, adj, S = build([1, 2, 3, 5, 7, 9, 17, 19, 21, 22, 23, 24], 44)
hexes = [frozenset(f) for s, f in faces if s == 6]
# ZZ coefficients: sum over sets of disjoint hexagonal faces of K(G - V(H))
zz = {}
for k in range(0, 5):
    for H in itertools.combinations(hexes, k):
        U = set().union(*H) if H else set()
        if sum(len(h) for h in H) != len(U):
            continue
        K = count_pm(G.subgraph(set(G) - U)) if U else count_pm(G)
        zz[k] = zz.get(k, 0) + K
print("ZZ(44:38) from facial hexagons:", zz)
# all 6-cycles of G
cyc6 = set()
for c in nx.simple_cycles(G, length_bound=6):
    if len(c) == 6:
        cyc6.add(frozenset(c))
print("number of 6-cycles:", len(cyc6), " facial hexagons:", len(hexes), " non-facial:", len(cyc6 - set(hexes)))
best = 0
for k in (3,):
    n = 0
    for H in itertools.combinations(cyc6, k):
        U = set().union(*H)
        if len(U) == 6 * k:
            n += 1
            if has_pm(G, frozenset(U)):
                best = k
    print(f"disjoint {k}-sets of 6-cycles: {n}; any with perfect matching of complement: {best == k}")

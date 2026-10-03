"""Brute-force checks of the leaf-11 setup facts used by both searches.
 1. K6 v C5 has exactly 5 partitions into 9 independent sets (= 9-colourings up to colour names), each being the
    6 clique singletons plus {v}, {pair}, {pair} on C5; and none into 8 (chi = 9).
 2. Adding any chord of the C5 creates a K9 (so G[V(Q)] = K6 v C5 is induced in a K9-free G).
 3. Counting: with e(H) = 50, delta >= 9 on the 8 outside vertices and e(G) <= 102, e(G[O]) >= 20.
"""
from itertools import combinations, product
import networkx as nx
E = [(u, v) for u, v in combinations(range(11), 2) if u < 6 or v < 6] + [(6, 7), (7, 8), (8, 9), (9, 10), (6, 10)]
A = {v: set() for v in range(11)}
for u, v in E: A[u].add(v); A[v].add(u)
def partitions(k):
    out = set()
    for col in product(range(k), repeat=11):
        if all(col[u] != col[v] for u, v in E):
            cls = frozenset(frozenset(v for v in range(11) if col[v] == c) for c in range(k) if c in col)
            out.add(cls)
    return out
# 11 vertices with 9 colours: 9^11 = 3.1e10 is too many; colour the clique canonically first (0..5), valid up to names
def partitions_canon(k):
    out = set()
    for col5 in product(range(k), repeat=5):
        col = list(range(6)) + list(col5)
        if all(col[u] != col[v] for u, v in E):
            out.add(frozenset(frozenset(v for v in range(11) if col[v] == c) for c in set(col)))
    return out
P9 = partitions_canon(9); P8 = partitions_canon(8)
assert len(P8) == 0
assert len(P9) == 5, len(P9)
for P in P9:
    assert len(P) == 9 and sorted(len(c) for c in P) == [1] * 7 + [2] * 2
print("K6 v C5: 0 partitions into 8 independent sets, 5 into 9 (as used)")
G = nx.Graph(E)
n = 0
for a, b in [(6, 8), (6, 9), (7, 9), (7, 10), (8, 10)]:
    G2 = G.copy(); G2.add_edge(a, b)
    assert max(len(q) for q in nx.find_cliques(G2)) >= 9; n += 1
print("all", n, "C5 chords create K9")
ok = 0
for x in range(0, 89):
    for y in range(0, 26):
        if 50 + x + y <= 102 and x + 2 * y >= 72:
            assert y >= 20; ok += 1
print("counting: e(G[O]) >= 20 in all", ok, "feasible (cross, inner) pairs")

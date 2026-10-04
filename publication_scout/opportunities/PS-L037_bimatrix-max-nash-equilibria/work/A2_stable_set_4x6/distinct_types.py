"""Check that the 162,004 entries of Firsching's file are pairwise combinatorially distinct (so that, given the
published count 162,004, the file contains every type). Invariant: Weisfeiler-Lehman hash of the vertex-facet
incidence graph (isomorphism-invariant); distinct hashes certify non-isomorphism; any hash collision is resolved
with an exact isomorphism test (networkx VF2)."""
import sys, networkx as nx, numpy as np
from scipy.spatial import ConvexHull
from hulls import parse
def inc(F):
    G = nx.Graph()
    for i, f in enumerate(F):
        for v in f: G.add_edge(('f', i), ('v', v))
    for n in G: G.nodes[n]['t'] = n[0]
    return G
H = {}; n = 0
for line in open(sys.argv[1]):
    if not line.strip(): continue
    tag, P = parse(line)
    F = sorted(set(tuple(sorted(int(i) for i in s)) for s in ConvexHull(np.array([[float(v) for v in p] for p in P])).simplices))
    G = inc(F); h = nx.weisfeiler_lehman_graph_hash(G, node_attr='t', iterations=4)
    H.setdefault(h, []).append((tag, F)); n += 1
coll = [v for v in H.values() if len(v) > 1]
iso_pairs = 0; noniso_pairs = 0
for grp in coll:
    for i in range(len(grp)):
        for j in range(i + 1, len(grp)):
            if nx.is_isomorphic(inc(grp[i][1]), inc(grp[j][1]), node_match=lambda a, b: a['t'] == b['t']): iso_pairs += 1; print("ISOMORPHIC:", grp[i][0], grp[j][0])
            else: noniso_pairs += 1
print(f"entries: {n}; distinct WL hashes: {len(H)}; colliding groups: {len(coll)}; pairs resolved non-isomorphic: {noniso_pairs}; isomorphic pairs (duplicates): {iso_pairs}")

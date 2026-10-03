"""Structural descriptors of a fullerene (independent of the search code):
|Aut| (graph automorphisms, networkx VF2), number of pentagon-pentagon adjacencies (IPR iff 0),
and whether a non-trivial cyclic 5-edge-cut exists (via separating 5-cycles of the dual graph)."""
import sys, itertools, networkx as nx
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from clar_bruteforce import faces_nx
from networkx.algorithms.isomorphism import GraphMatcher

def graph(rot):
    return nx.Graph([(u, w) for u in rot for w in rot[u]])

def aut_order(rot):
    G = graph(rot)
    return sum(1 for _ in GraphMatcher(G, G).isomorphisms_iter())

def pentagon_adjacencies(rot):
    E, faces = faces_nx(rot)
    P = [frozenset(f) for f in faces if len(f) == 5]
    return sum(1 for a, b in itertools.combinations(P, 2) if len(a & b) == 2)

def nontrivial_cyclic_5_cut(rot):
    """A minimal edge cut of a plane graph is dual to a cycle of the dual graph. Enumerate dual 5-cycles,
    remove the 5 crossed edges, and test: two components, each containing a cycle, neither equal to a single
    pentagonal face (trivial cut).  Every cyclic 5-edge-cut of a cyclically 5-edge-connected cubic graph is
    minimal (a proper sub-cut would be a cyclic cut of size < 5 or disconnect an acyclic piece), so this is exact
    for fullerenes (UNVERIFIED reasoning, see FINDING caveats)."""
    E, faces = faces_nx(rot)
    G = graph(rot)
    he = {}
    for i, f in enumerate(faces):
        for j in range(len(f)):
            he[frozenset((f[j], f[(j + 1) % len(f)]))] = he.get(frozenset((f[j], f[(j + 1) % len(f)])), []) + [i]
    D = nx.Graph()
    shared = {}
    for e, fs in he.items():
        a, b = fs
        D.add_edge(a, b); shared[frozenset((a, b))] = tuple(e)
    facesets = [frozenset(f) for f in faces]
    found = []
    for cyc in nx.simple_cycles(D, length_bound=5):
        if len(cyc) != 5: continue
        cut = [shared[frozenset((cyc[i], cyc[(i + 1) % 5]))] for i in range(5)]
        H = G.copy(); H.remove_edges_from(cut)
        comps = list(nx.connected_components(H))
        if len(comps) != 2: continue
        if any(H.subgraph(c).number_of_edges() < len(c) for c in comps): continue  # a side is acyclic
        if any(frozenset(c) in facesets and len(c) == 5 for c in comps): continue  # trivial: isolates a pentagon
        found.append(sorted(cyc))
    return len(found) > 0

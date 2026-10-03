"""Method B (independent of work/): Clar number from the DEFINITION.
C(G) = max |H| over sets H of pairwise vertex-disjoint hexagonal faces such that G - V(H) has a perfect matching.
Faces are recomputed here from the planar embedding with an independent face tracer (left-hand walk, using
networkx PlanarEmbedding); perfect matching tested with networkx max_weight_matching (Edmonds blossom).
Search: exhaustive over subsets of hexagons by size (no pruning except disjointness), largest size first.
"""
import sys, itertools, networkx as nx

def parse_planar_code(data):
    hdr = b">>planar_code<<"
    pos = len(hdr) if data.startswith(hdr) else 0
    out = []
    while pos < len(data):
        n = data[pos]; pos += 1
        rot = {}
        for u in range(n):
            nb = []
            while data[pos] != 0:
                nb.append(data[pos] - 1); pos += 1
            pos += 1
            rot[u] = nb
        out.append(rot)
    return out

def faces_nx(rot):
    E = nx.PlanarEmbedding()
    for u, nb in rot.items():
        for i, w in enumerate(nb):
            if i == 0:
                E.add_half_edge_first(u, w)
            else:
                E.add_half_edge_cw(u, w, nb[i - 1])
    E.check_structure()
    seen = set(); faces = []
    for u, w in E.edges():
        if (u, w) in seen: continue
        f = E.traverse_face(u, w, mark_half_edges=seen)
        faces.append(tuple(f))
    return E, faces

def has_pm(G, removed):
    H = G.subgraph([x for x in G if x not in removed])
    if H.number_of_nodes() % 2: return False
    M = nx.max_weight_matching(H, maxcardinality=True)
    return 2 * len(M) == H.number_of_nodes()

def clar_bruteforce(rot, upto=None, start=None):
    """Return (C, witness). If start is given, only sizes <= start are searched (caller asserts no larger set)."""
    E, faces = faces_nx(rot)
    G = nx.Graph(E.to_undirected())
    n = G.number_of_nodes()
    assert all(G.degree(x) == 3 for x in G), "not cubic"
    assert len(faces) == n // 2 + 2
    hexes = [frozenset(f) for f in faces if len(f) == 6]
    assert sum(1 for f in faces if len(f) == 5) == 12
    kmax = n // 6 if start is None else start  # trivial bound: k disjoint hexagons need 6k <= n
    for k in range(kmax, -1, -1):
        for S in itertools.combinations(range(len(hexes)), k):
            U = set()
            ok = True
            for i in S:
                if U & hexes[i]: ok = False; break
                U |= hexes[i]
            if ok and has_pm(G, U):
                return k, [sorted(hexes[i]) for i in S]
    raise AssertionError

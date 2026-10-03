"""Red-team independent replication (PS-L077), written from scratch 2026-10-03.
Does not import or read any discovery-agent code.

- windup(): Fowler-Manolopoulos spiral -> dual triangulation (face adjacency)
- primal(): fullerene graph = triangles of the dual
- faces checked against networkx planar embedding
- unwind(): all spirals from all 6v starts, canonical = lexicographically smallest
- Clar number: (1) exhaustive enumeration of resonant hexagon sets with Edmonds
  matching (networkx), (2) SAT (pysat/CaDiCaL) exact-cover formulation.
"""
import itertools, sys
import networkx as nx


class SpiralError(Exception):
    pass


def windup(pent_pos, F):
    S = [6] * F
    for p in pent_pos:
        S[p - 1] = 5
    adj = [set() for _ in range(F)]

    def openv(i):
        return S[i] - len(adj[i])

    def connect(a, b):
        if b in adj[a] or a == b:
            raise SpiralError("multi-edge/loop")
        adj[a].add(b); adj[b].add(a)
        if openv(a) < 0 or openv(b) < 0:
            raise SpiralError("valency overflow")

    ring = [0]
    for k in range(1, F - 1):
        connect(k, ring[-1])
        if k >= 2:
            connect(k, ring[0])
            changed = True
            while changed:
                changed = False
                if len(ring) >= 2 and openv(ring[0]) == 0:
                    ring.pop(0)
                    connect(k, ring[0]); changed = True
                if len(ring) >= 2 and openv(ring[-1]) == 0:
                    ring.pop()
                    connect(k, ring[-1]); changed = True
        ring.append(k)
    last = F - 1
    for r in ring:
        if openv(r) > 0:
            connect(last, r)
    if any(openv(i) != 0 for i in range(F)):
        raise SpiralError("unfilled valency at end")
    return S, adj


def triangles(adj):
    F = len(adj)
    tris = set()
    for a in range(F):
        for b in adj[a]:
            if b > a:
                for c in adj[a] & adj[b]:
                    if c > b:
                        tris.add((a, b, c))
    return sorted(tris)


def build(pent_pos, v):
    """Return (G, faces) where faces is a list of (size, vertex tuple in cyclic order)."""
    F = v // 2 + 2
    S, adj = windup(pent_pos, F)
    E = sum(len(a) for a in adj) // 2
    assert E == 3 * F - 6, "dual not a triangulation (edge count)"
    tris = triangles(adj)
    assert len(tris) == v, f"triangle count {len(tris)} != v={v} (separating triangle?)"
    idx = {t: i for i, t in enumerate(tris)}
    G = nx.Graph()
    G.add_nodes_from(range(v))
    edge_tris = {}
    for t in tris:
        for e in itertools.combinations(t, 2):
            edge_tris.setdefault(e, []).append(idx[t])
    for e, ts in edge_tris.items():
        assert len(ts) == 2, "dual edge not in exactly 2 triangles"
        G.add_edge(*ts)
    faces = []
    for i in range(F):
        verts = [idx[t] for t in tris if i in t]
        H = G.subgraph(verts)
        assert len(verts) == S[i] and all(d == 2 for _, d in H.degree()) and nx.is_connected(H)
        cyc = [verts[0]]
        prev = None
        while len(cyc) < len(verts):
            nxt = [w for w in H[cyc[-1]] if w != prev and w not in cyc[-1:]]
            nxt = [w for w in nxt if w not in cyc] or nxt
            prev = cyc[-1]; cyc.append(nxt[0])
        faces.append((S[i], tuple(cyc)))
    return G, faces, adj, S


def check_fullerene(G, faces, v):
    assert G.number_of_nodes() == v
    assert all(d == 3 for _, d in G.degree()), "not cubic"
    assert nx.is_connected(G)
    ok, emb = nx.check_planarity(G)
    assert ok, "not planar"
    seen = set(); efaces = []
    for u, w in emb.edges():
        if (u, w) in seen:
            continue
        f = emb.traverse_face(u, w, mark_half_edges=seen)
        efaces.append(frozenset(f))
    mine = sorted(sorted(f) for _, f in faces)
    theirs = sorted(sorted(f) for f in efaces)
    assert mine == theirs, "faces from spiral != faces of planar embedding"
    sizes = [len(f) for f in efaces]
    assert sizes.count(5) == 12 and sizes.count(6) == v // 2 - 10 and len(sizes) == v // 2 + 2
    # 3-connected => embedding unique, so face set is intrinsic
    assert nx.node_connectivity(G) == 3
    return True


def unwind_all(adj, S):
    """All spirals of the dual triangulation; returns list of pentagon-position tuples (1-based)."""
    F = len(adj)
    tris = triangles(adj)
    tri_of_edge = {}
    for t in tris:
        for e in itertools.combinations(t, 2):
            tri_of_edge.setdefault(frozenset(e), []).append(t)
    out = []
    for t in tris:
        for f1, f2, f3 in itertools.permutations(t):
            order = [f1, f2, f3]
            used = {f1, f2, f3}
            cnt = {f: 0 for f in range(F)}
            # simulate windup ring with adjacency counts among placed faces
            def nconn(x):
                return sum(1 for y in adj[x] if y in used)
            ring = [f1, f2]
            # place f3 (k=2): connected to ring[-1]=f2 and ring[0]=f1
            fail = False
            ring.append(f3)
            for k in range(3, F - 1):
                last, first = ring[-1], ring[0]
                # close ring front/back with full faces is handled after placing
                e = frozenset((last, first))
                if e not in tri_of_edge:
                    fail = True; break
                cands = [c for tt in tri_of_edge[e] for c in tt if c not in e and c not in used]
                if len(cands) != 1:
                    fail = True; break
                nf = cands[0]
                used.add(nf); order.append(nf)
                changed = True
                while changed:
                    changed = False
                    if len(ring) >= 2 and nconn(ring[0]) == S[ring[0]]:
                        ring.pop(0); changed = True
                        if ring[0] not in adj[nf]:
                            fail = True
                    if len(ring) >= 2 and nconn(ring[-1]) == S[ring[-1]]:
                        ring.pop(); changed = True
                        if ring[-1] not in adj[nf]:
                            fail = True
                if fail:
                    break
                ring.append(nf)
            if fail:
                continue
            rest = [f for f in range(F) if f not in used]
            if len(rest) != 1:
                continue
            order.append(rest[0])
            pp = tuple(i + 1 for i, f in enumerate(order) if S[f] == 5)
            if len(pp) == 12:
                out.append(pp)
    return out


def has_pm(G, removed):
    H = G.subgraph([x for x in G if x not in removed])
    n = H.number_of_nodes()
    if n % 2:
        return False
    if n == 0:
        return True
    M = nx.max_weight_matching(H, maxcardinality=True)
    return 2 * len(M) == n


def clar_enum(G, hexes, cap):
    """Enumerate resonant sets (closed under subsets) up to size cap.
    Returns (max size found (<= cap), number of resonant sets per size, one witness)."""
    hs = [frozenset(h) for h in hexes]
    m = len(hs)
    counts = {}
    best = (0, ())

    def rec(start, chosen, covered):
        nonlocal best
        k = len(chosen)
        counts[k] = counts.get(k, 0) + 1
        if k > best[0]:
            best = (k, tuple(chosen))
        if k == cap:
            return
        for j in range(start, m):
            if hs[j] & covered:
                continue
            nc = covered | hs[j]
            if has_pm(G, nc):
                chosen.append(j)
                rec(j + 1, chosen, nc)
                chosen.pop()

    if not has_pm(G, frozenset()):
        return None
    rec(0, [], frozenset())
    return best[0], counts, best[1]


def clar_sat(G, hexes, k):
    """Is there a Clar cover with >= k hexagons? SAT exact-cover encoding."""
    from pysat.formula import CNF, IDPool
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver
    pool = IDPool()
    cnf = CNF()
    xh = [pool.id(("h", i)) for i in range(len(hexes))]
    edges = [tuple(sorted(e)) for e in G.edges()]
    ye = {e: pool.id(("e",) + e) for e in edges}
    for v in G:
        lits = [xh[i] for i, h in enumerate(hexes) if v in h] + \
               [ye[e] for e in edges if v in e]
        enc = CardEnc.equals(lits=lits, bound=1, vpool=pool, encoding=EncType.pairwise)
        cnf.extend(enc.clauses)
    enc = CardEnc.atleast(lits=xh, bound=k, vpool=pool, encoding=EncType.seqcounter)
    cnf.extend(enc.clauses)
    with Solver(name="cadical153", bootstrap_with=cnf.clauses) as s:
        r = s.solve()
        if not r:
            return False, None
        model = set(l for l in s.get_model() if l > 0)
        H = [i for i in range(len(hexes)) if xh[i] in model]
        M = [e for e in edges if ye[e] in model]
        return True, (H, M)


def verify_cover(G, hexes_vsets, matching):
    """Definition-level check of a Clar cover: hexagons are hexagonal faces given by caller,
    pairwise disjoint, matching edges are edges of G, matching is perfect on the rest."""
    cov = set()
    for h in hexes_vsets:
        h = set(h)
        if cov & h:
            return False, "hexagons overlap"
        cov |= h
    rest = set(G) - cov
    mv = []
    for a, b in matching:
        if not G.has_edge(a, b):
            return False, f"non-edge {a}-{b}"
        mv += [a, b]
    if len(mv) != len(set(mv)):
        return False, "matching not disjoint"
    if set(mv) != rest:
        return False, "matching does not cover exactly the complement"
    return True, "ok"


def count_pm(G):
    """Count perfect matchings (Kekule structures) by recursion on lowest vertex with memo."""
    from functools import lru_cache
    nbr = {v: frozenset(G[v]) for v in G}

    @lru_cache(maxsize=None)
    def rec(rem):
        if not rem:
            return 1
        v = min(rem)
        tot = 0
        for w in nbr[v]:
            if w in rem:
                tot += rec(rem - {v, w})
        return tot
    return rec(frozenset(G))

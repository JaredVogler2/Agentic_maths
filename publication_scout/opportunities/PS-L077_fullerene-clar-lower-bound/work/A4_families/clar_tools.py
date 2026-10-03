"""Clar-number tools for A4 (families). Solvers:
  cpsat_clar      : CP-SAT exact-cover model (same model as A1), returns value + witness (hexagons, matching)
  check_witness   : independent check from the definition (faces by networkx PlanarEmbedding, as in verification/)
  sat_cnf         : CNF 'a Clar cover with >= K hexagons exists' (exactly-one per vertex + totalizer), for CaDiCaL+DRAT
"""
import sys, itertools
sys.path.insert(0, __file__.rsplit('/', 2)[0])
sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/verification')
from fullerene_io import faces_of

def hexes_edges(adj):
    n = len(adj)
    faces = faces_of(adj)
    hexes = [f for f in faces if len(f) == 6]
    edges = sorted({(min(u, w), max(u, w)) for u in range(n) for w in adj[u]})
    return faces, hexes, edges

def cpsat_clar(adj, workers=1, time_limit=None, lb_hint=None, fix_lower=None, log=False):
    from ortools.sat.python import cp_model
    n = len(adj)
    faces, hexes, edges = hexes_edges(adj)
    m = cp_model.CpModel()
    x = [m.NewBoolVar('') for _ in hexes]
    y = [m.NewBoolVar('') for _ in edges]
    cover = [[] for _ in range(n)]
    for i, h in enumerate(hexes):
        for v in h: cover[v].append(x[i])
    for j, (a, b) in enumerate(edges):
        cover[a].append(y[j]); cover[b].append(y[j])
    for v in range(n):
        m.AddExactlyOne(cover[v])
    # valid odd-set cuts: every pentagon has an odd number of vertices, hexagons meet it in 0 or 2 vertices,
    # so at least one matching edge leaves it
    eidx = {e: j for j, e in enumerate(edges)}
    for f in faces:
        if len(f) == 5:
            fs = set(f)
            m.AddBoolOr([y[eidx[(min(u, w), max(u, w))]] for u in f for w in adj[u] if w not in fs])
    if fix_lower is not None:
        m.Add(sum(x) >= fix_lower)
    m.Maximize(sum(x))
    s = cp_model.CpSolver()
    s.parameters.num_workers = workers
    if time_limit: s.parameters.max_time_in_seconds = time_limit
    s.parameters.log_search_progress = log
    st = s.Solve(m)
    status = s.StatusName(st)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return status, None, None, None, s.BestObjectiveBound()
    val = round(s.ObjectiveValue())
    H = [hexes[i] for i in range(len(hexes)) if s.Value(x[i])]
    M = [edges[j] for j in range(len(edges)) if s.Value(y[j])]
    return status, val, H, M, s.BestObjectiveBound()

def check_witness(adj, H, M):
    """Independent check (networkx faces). Returns number of hexagons if (H, M) is a Clar cover, else raises."""
    import networkx as nx
    from clar_bruteforce import faces_nx
    rot = {u: list(r) for u, r in enumerate(adj)}
    E, faces = faces_nx(rot)
    G = nx.Graph(E.to_undirected())
    facesets = {frozenset(f) for f in faces if len(f) == 6}
    assert sum(1 for f in faces if len(f) == 5) == 12
    covered = []
    for h in H:
        assert frozenset(h) in facesets, 'not a hexagonal face'
        covered += list(h)
    for a, b in M:
        assert G.has_edge(a, b), 'not an edge'
        covered += [a, b]
    assert sorted(covered) == sorted(G.nodes()), 'not an exact cover of V'
    return len(H)

def sat_cnf(adj, K, path):
    """Write DIMACS CNF: exists Clar cover with >= K hexagons. Encoding: x_h, y_e; per vertex exactly one of the
    incident (hexagon, edge) variables (pairwise AMO + ALO clause); pentagon odd-set clauses; sum x >= K by a
    totalizer (pysat). Returns (nvars, nclauses)."""
    from pysat.card import CardEnc, EncType
    n = len(adj)
    faces, hexes, edges = hexes_edges(adj)
    nx_ = len(hexes)
    xv = list(range(1, nx_ + 1))
    yv = list(range(nx_ + 1, nx_ + len(edges) + 1))
    top = nx_ + len(edges)
    cover = [[] for _ in range(n)]
    for i, h in enumerate(hexes):
        for v in h: cover[v].append(xv[i])
    for j, (a, b) in enumerate(edges):
        cover[a].append(yv[j]); cover[b].append(yv[j])
    cls = []
    for v in range(n):
        cls.append(list(cover[v]))
        for a, b in itertools.combinations(cover[v], 2):
            cls.append([-a, -b])
    eidx = {e: j for j, e in enumerate(edges)}
    for f in faces:
        if len(f) == 5:
            fs = set(f)
            cls.append([yv[eidx[(min(u, w), max(u, w))]] for u in f for w in adj[u] if w not in fs])
    card = CardEnc.atleast(lits=xv, bound=K, top_id=top, encoding=EncType.totalizer)
    cls += card.clauses
    nv = max(top, card.nv)
    with open(path, 'w') as fh:
        fh.write(f'p cnf {nv} {len(cls)}\n')
        for c in cls:
            fh.write(' '.join(map(str, c)) + ' 0\n')
    return nv, len(cls)

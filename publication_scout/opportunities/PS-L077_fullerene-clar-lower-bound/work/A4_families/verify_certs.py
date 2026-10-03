"""Independent re-check of A4 Clar certificates (does NOT import lp_cert / bb_cert / clar_tools / fullerene_io).
For each graph in graphs/<name>.json (rotation system + Clar cover) and its certificate in certs/:
  1. faces from networkx PlanarEmbedding (verification/clar_bruteforce.faces_nx); 12 pentagons, cubic, Euler.
  2. witness: hexagons are 6-faces, pairwise disjoint, matching edges of G, exact cover of V  ->  C >= k.
  3. upper bound, exact Fractions, from the definition of a Clar cover as a 0/1 vector (x_h, y_e) with
     sum_{h ni v} x_h + sum_{e ni v} y_e = 1 for all v. For multipliers pi_v (free) and mu_S >= 0 on the
     {0,1/2}-Chvatal-Gomory cuts  sum_h floor(|h&S|/2) x_h + sum_{e in S} y_e <= floor(|S|/2)  (recomputed here),
     every cover in the box [lo,up] has  sum x <= sum pi + sum mu floor(|S|/2) + sum_j max(lo_j r_j, up_j r_j).
     LP certificate: one box [0,1]. BB certificate: a binary tree of fixings; leaves 'bound' (< C+1) or
     'infeasible' (same expression with zero objective < 0). Coverage of {0,1}^N by the tree is checked.
Prints one line per graph and 'CHECKED n certificates, m ok'."""
import sys, os, json, gzip, glob
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'verification'))
from clar_bruteforce import faces_nx
import networkx as nx

def load_graph(name):
    d = json.load(open(os.path.join(HERE, 'graphs', name + '.json')))
    rot = {u: list(r) for u, r in enumerate(d['rotation_system'])}
    E, faces = faces_nx(rot)
    G = nx.Graph(E.to_undirected())
    n = G.number_of_nodes()
    assert all(deg == 3 for _, deg in G.degree())
    assert n - G.number_of_edges() + len(faces) == 2
    assert sum(1 for f in faces if len(f) == 5) == 12 and all(len(f) in (5, 6) for f in faces)
    hexes = [frozenset(f) for f in faces if len(f) == 6]
    return d, G, hexes

def check_witness(G, hexes, H, M):
    hs = set(hexes); cov = []
    for h in H:
        assert frozenset(h) in hs; cov += list(h)
    for a, b in M:
        assert G.has_edge(a, b); cov += [a, b]
    assert sorted(cov) == sorted(G.nodes())
    return len(H)

def bound(G, hexvars, edgevars, pi, cuts, lo, up, zero_cost=False):
    """hexvars: list of frozensets, edgevars: list of (a,b); pi: dict v->Fraction; cuts: list of (set S, mu)."""
    ub = sum(pi.values(), Fraction(0))
    colh = [sum((pi.get(v, Fraction(0)) for v in h), Fraction(0)) for h in hexvars]
    cole = [pi.get(a, Fraction(0)) + pi.get(b, Fraction(0)) for a, b in edgevars]
    for S, mu in cuts:
        assert mu >= 0
        if mu == 0: continue
        ub += mu * (len(S) // 2)
        for i, h in enumerate(hexvars):
            c = len(h & S) // 2
            if c: colh[i] += mu * c
        for j, (a, b) in enumerate(edgevars):
            if a in S and b in S: cole[j] += mu
    nh = len(hexvars)
    for j in range(nh + len(edgevars)):
        c = 0 if (zero_cost or j >= nh) else 1
        r = c - (colh[j] if j < nh else cole[j - nh])
        ub += max(lo[j] * r, up[j] * r)
    return ub

def trace_faces(adj):
    # re-implementation of the A1 face order (only used to recover variable ORDER; the face SET is then compared
    # with the networkx faces)
    pos = {(u, w): i for u, r in enumerate(adj) for i, w in enumerate(r)}
    seen = set(); out = []
    for u, r in enumerate(adj):
        for w in r:
            if (u, w) in seen: continue
            f = []; a, b = u, w
            while (a, b) not in seen:
                seen.add((a, b)); f.append(a)
                c = adj[b][(pos[(b, a)] + 1) % len(adj[b])]; a, b = b, c
            out.append(f)
    return out

def check(name):
    d, G, hexes = load_graph(name)
    k = check_witness(G, hexes, d['clar_cover_hexagons'], d['clar_cover_matching'])
    lp = os.path.join(HERE, 'certs', name + '.lp.json.gz')
    bb = os.path.join(HERE, 'certs', name + '.bb.json.gz')
    edges = sorted((min(a, b), max(a, b)) for a, b in G.edges())
    if os.path.exists(lp):
        c = json.load(gzip.open(lp, 'rt'))
        C = c['C']; assert C == k
        pi = {v: Fraction(p) for v, p in enumerate(c['pi']) if Fraction(p) != 0}
        cuts = [(frozenset(x['S']), Fraction(x['mu'])) for x in c['cuts']]
        N = len(hexes) + len(edges)
        ub = bound(G, hexes, edges, pi, cuts, [0] * N, [1] * N)
        assert ub < C + 1, (name, ub)
        return f'{name}: C = {C} (witness {k}; LP certificate UB = {ub} = {float(ub):.6f} < {C + 1}, {len(cuts)} cuts)'
    if os.path.exists(bb):
        c = json.load(gzip.open(bb, 'rt'))
        C = c['C']; assert C == k
        if 'hexes' in c:
            hv = [frozenset(h) for h in c['hexes']]; ev = [tuple(e) for e in c['edges']]
        else:  # older trees: variable order = hexagons in face-tracing order of the rotation system, then sorted edges
            hv = [frozenset(f) for f in trace_faces(d['rotation_system']) if len(f) == 6]; ev = edges
        assert sorted(map(sorted, hv)) == sorted(map(sorted, hexes)) and len(set(hv)) == len(hv)
        assert sorted(ev) == edges
        cutsS = [frozenset(S) for S in c['cuts']]
        N = len(hv) + len(ev)
        nodes = {frozenset((int(j), b) for j, b in nd['fix'].items()): nd for nd in c['tree']}
        stack = [frozenset()]; leaves = 0
        while stack:
            key = stack.pop(); nd = nodes[key]
            if nd['kind'] == 'branch':
                j = nd['var']; assert all(j != jj for jj, _ in key) and 0 <= j < N
                stack += [key | {(j, 0)}, key | {(j, 1)}]; continue
            lo = [0] * N; up = [1] * N
            for j, b in key: lo[j] = up[j] = b
            pi = {int(v): Fraction(p) for v, p in nd['cert']['pi'].items()}
            cuts = [(cutsS[int(i)], Fraction(m)) for i, m in nd['cert']['mu'].items()]
            ub = bound(G, hv, ev, pi, cuts, lo, up, zero_cost=(nd['kind'] == 'infeasible'))
            assert (ub < 0) if nd['kind'] == 'infeasible' else (ub < C + 1), (name, key, ub)
            leaves += 1
        return f'{name}: C = {C} (witness {k}; branch-and-bound certificate, {len(nodes)} nodes, {leaves} leaves all closed)'
    return None

if __name__ == '__main__':
    names = sys.argv[1:] or sorted({os.path.basename(p).split('.')[0] for p in glob.glob(os.path.join(HERE, 'certs', '*.json.gz'))})
    ok = 0
    for nm in names:
        try:
            msg = check(nm)
            if msg: ok += 1; print('OK  ' + msg, flush=True)
            else: print('NOCERT ' + nm, flush=True)
        except AssertionError as e:
            print('FAIL ' + nm + ' ' + repr(e), flush=True)
    print(f'CHECKED {len(names)} certificates, {ok} ok')

"""Upper bound for the Clar number by LP duality with {0,1/2}-Chvatal-Gomory cuts, certified in exact rationals.

Primal (relaxation of the Clar exact-cover ILP): max sum_h x_h  s.t.  for every vertex v: sum_{h ni v} x_h + sum_{e ni v} y_e = 1,
0 <= x, y <= 1, plus cuts.  Cut for a vertex set S (|S| odd or not): add the cover rows of S, divide by 2, round down:
    sum_h floor(|h cap S|/2) x_h + sum_{e subset S} y_e <= floor(|S|/2)
which is valid for every integral Clar cover (Chvatal-Gomory; x,y >= 0). S ranges over vertex sets of connected unions
of faces (candidates generated below) and is added when violated by the current LP optimum (cutting-plane loop).

Certificate: any pi (free, one per vertex) and mu >= 0 (one per cut) give the bound
    UB = sum_v pi_v + sum_S mu_S floor(|S|/2) + sum_j max(0, c_j - (A^T pi + G^T mu)_j)
(the last term = duals of the bounds x_j <= 1). It is evaluated with fractions.Fraction from rationalised LP duals,
so no floating-point solver output is trusted: C(G) <= floor(UB).  Checker: check_certificate() recomputes every cut
coefficient from S and the graph."""
import json
from fractions import Fraction
import numpy as np
import highspy
from clar_tools import hexes_edges

def build(adj):
    n = len(adj); faces, hexes, edges = hexes_edges(adj)
    return n, faces, hexes, edges

def cut_row(S, hexes, edges, nx_):
    Sset = set(S)
    idx, val = [], []
    for i, h in enumerate(hexes):
        c = sum(1 for v in h if v in Sset) // 2
        if c: idx.append(i); val.append(c)
    for j, (a, b) in enumerate(edges):
        if a in Sset and b in Sset: idx.append(nx_ + j); val.append(1)
    return idx, val, len(Sset) // 2

def candidate_sets(adj, faces, maxfaces=3):
    """Vertex sets of connected unions of 1..maxfaces faces, deduplicated."""
    fsets = [frozenset(f) for f in faces]
    # face adjacency = share an edge (2 vertices)
    vf = {}
    for i, f in enumerate(faces):
        for v in f: vf.setdefault(v, []).append(i)
    nbr = [set() for _ in faces]
    for i, f in enumerate(faces):
        for j in range(len(f)):
            a, b = f[j], f[(j + 1) % len(f)]
            for k in vf[a]:
                if k != i and b in fsets[k]: nbr[i].add(k)
    seen = set(); out = []
    frontier = [frozenset([i]) for i in range(len(faces))]
    for size in range(1, maxfaces + 1):
        nxt = []
        for P in frontier:
            if P in seen: continue
            seen.add(P)
            S = frozenset().union(*[fsets[i] for i in P])
            out.append(S)
            if size < maxfaces:
                for i in P:
                    for k in nbr[i]:
                        if k not in P: nxt.append(P | {k})
        frontier = nxt
    return list({S: None for S in out}.keys())

def lp_bound(adj, cand_maxfaces=3, rounds=30, extra_sets=(), verbose=False):
    n, faces, hexes, edges = build(adj)
    nx_ = len(hexes); ne = len(edges); N = nx_ + ne
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    for i in range(N): h.addVar(0, 1)
    h.changeColsCost(nx_, np.arange(nx_, dtype=np.int32), np.array([-1.0] * nx_))
    cover = [[] for _ in range(n)]
    for i, f in enumerate(hexes):
        for v in f: cover[v].append(i)
    for j, (a, b) in enumerate(edges): cover[a].append(nx_ + j); cover[b].append(nx_ + j)
    for v in range(n): h.addRow(1, 1, len(cover[v]), np.array(cover[v], dtype=np.int32), np.ones(len(cover[v])))
    cuts = []
    cand = candidate_sets(adj, faces, cand_maxfaces) + [frozenset(s) for s in extra_sets]
    cand_rows = [cut_row(S, hexes, edges, nx_) for S in cand]
    added = set()
    hist = []
    for r in range(rounds):
        h.run()
        sol = np.array(h.getSolution().col_value)
        obj = -h.getInfo().objective_function_value
        hist.append(obj)
        if verbose: print('round', r, 'LP', obj, 'cuts', len(cuts), flush=True)
        viol = []
        for k, (idx, val, rhs) in enumerate(cand_rows):
            if k in added: continue
            lhs = float(np.dot(sol[idx], val)) if idx else 0.0
            if lhs > rhs + 1e-6: viol.append((lhs - rhs, k))
        if not viol: break
        viol.sort(reverse=True)
        for _, k in viol[:2000]:
            idx, val, rhs = cand_rows[k]
            h.addRow(-highspy.kHighsInf, rhs, len(idx), np.array(idx, dtype=np.int32), np.array(val, dtype=float))
            cuts.append(sorted(cand[k])); added.add(k)
    h.run()
    obj = -h.getInfo().objective_function_value
    sol = h.getSolution()
    rd = list(sol.row_dual)
    # highs row duals for a max problem expressed as min(-x): pi = -row_dual
    pi = [-d for d in rd[:n]]
    mu = [max(0.0, -d) for d in rd[n:]]
    return obj, pi, mu, cuts, hist

def to_frac(xs, den=10**6):
    return [Fraction(x).limit_denominator(den) for x in xs]

def exact_ub(adj, pi, mu, cuts):
    """Exact evaluation of the dual bound (all Fractions). pi: per vertex, mu: per cut (>=0)."""
    n, faces, hexes, edges = build(adj)
    nx_ = len(hexes)
    assert len(pi) == n and len(mu) == len(cuts) and all(m >= 0 for m in mu)
    col = [Fraction(0)] * (nx_ + len(edges))
    for i, hx in enumerate(hexes):
        for v in hx: col[i] += pi[v]
    for j, (a, b) in enumerate(edges):
        col[nx_ + j] += pi[a] + pi[b]
    ub = sum(pi, Fraction(0))
    for S, m in zip(cuts, mu):
        if m == 0: continue
        idx, val, rhs = cut_row(S, hexes, edges, nx_)
        ub += m * rhs
        for i, c in zip(idx, val): col[i] += m * c
    cost = [Fraction(1)] * nx_ + [Fraction(0)] * len(edges)
    ub += sum((max(Fraction(0), cost[j] - col[j]) for j in range(len(col))), Fraction(0))
    return ub

def certify(adj, C, **kw):
    """Try to prove C(G) <= C. Returns dict incl. exact UB (as string) and 'ok' = floor(UB) <= C."""
    obj, pi, mu, cuts, hist = lp_bound(adj, **kw)
    best = None
    for den in (10**3, 10**4, 10**6, 10**9):
        pf, mf = to_frac(pi, den), to_frac(mu, den)
        mf = [max(Fraction(0), m) for m in mf]
        keep = [(S, m) for S, m in zip(cuts, mf) if m > 0]
        ub = exact_ub(adj, pf, [m for _, m in keep], [S for S, _ in keep])
        if best is None or ub < best[0]:
            best = (ub, pf, keep)
        if ub < C + 1: break
    ub, pf, keep = best
    return {'ok': ub < C + 1, 'lp_float': obj, 'ub_exact': str(ub), 'ub_floor': ub.numerator // ub.denominator,
            'n_cuts_used': len(keep), 'n_cuts_total': len(cuts), 'lp_history': hist,
            'certificate': {'pi': [str(p) for p in pf], 'cuts': [{'S': S, 'mu': str(m)} for S, m in keep]}}

def check_certificate(adj, cert):
    """Independent re-evaluation of a stored certificate: returns the exact bound (Fraction)."""
    pi = [Fraction(p) for p in cert['pi']]
    cuts = [c['S'] for c in cert['cuts']]; mu = [Fraction(c['mu']) for c in cert['cuts']]
    return exact_ub(adj, pi, mu, cuts)

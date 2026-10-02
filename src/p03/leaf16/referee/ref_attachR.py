"""Referee re-implementation of the T'-attachment (Lemma C -> bases F). CEGAR, no partition enumeration.
Enumerates all labelled F = R + T' (T' = {12,13,14} independent) with: deg_F(t') >= 7, delta(F) >= 7,
55 - e(R) <= sum deg(T') <= min(29, 60 - e(R)), alpha(F) <= 3, omega(F) <= 7, chi(F) >= 8;
then keeps 8-critical F without dominated non-neighbours.  Prints: chunk line, e(Rbar), alpha(R), chi(R), #raw, #kept."""
import sys, networkx as nx
from itertools import combinations
from pysat.solvers import Glucose4
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
sys.path.insert(0, '.')
from ref_check import kcol_sat, chi_at_most

def run(Rbar):
    R = nx.complement(Rbar); n0 = 12; TT = (12, 13, 14)
    adjR = [list(R[v]) for v in range(n0)]
    chi = 6 if chi_at_most(adjR, n0, 6) else (7 if chi_at_most(adjR, n0, 7) else 8)
    alpha = max(len(c) for c in nx.find_cliques(Rbar))
    if chi != 7:
        return alpha, chi, 0, 0
    eR = R.number_of_edges()
    pool = IDPool(); x = {(t, v): pool.id((t, v)) for t in TT for v in range(n0)}
    s = Glucose4(); add = s.add_clause
    allx = list(x.values())
    hi = min(29, 60 - eR); lo = 55 - eR
    if hi < 21: return alpha, chi, 0, 0
    for c in CardEnc.atmost(allx, bound=hi, vpool=pool, encoding=EncType.totalizer).clauses: add(c)
    if lo > 0:
        for c in CardEnc.atleast(allx, bound=lo, vpool=pool, encoding=EncType.totalizer).clauses: add(c)
    for t in TT:
        for c in CardEnc.atleast([x[t, v] for v in range(n0)], bound=7, vpool=pool, encoding=EncType.totalizer).clauses: add(c)
    for v in range(n0):
        need = 7 - R.degree(v)
        if need > 3: return alpha, chi, 0, 0
        if need > 0:
            for c in CardEnc.atleast([x[t, v] for t in TT], bound=need, vpool=pool, encoding=EncType.pairwise if need==1 else EncType.totalizer).clauses: add(c)
    for K in nx.enumerate_all_cliques(R):
        if len(K) == 7:
            for t in TT: add([-x[t, v] for v in K])
    for S in nx.enumerate_all_cliques(Rbar):
        if len(S) == 3:
            for t in TT: add([x[t, v] for v in S])
    for (u, w) in Rbar.edges():
        for t1, t2 in combinations(TT, 2): add([x[t1, u], x[t1, w], x[t2, u], x[t2, w]])
    for v in range(n0): add([x[t, v] for t in TT])
    raw = kept = 0; it = 0
    while s.solve():
        it += 1
        m = set(l for l in s.get_model() if l > 0)
        nb = {t: [v for v in range(n0) if x[t, v] in m] for t in TT}
        F = nx.Graph(); F.add_nodes_from(range(15)); F.add_edges_from(R.edges())
        for t in TT:
            for v in nb[t]: F.add_edge(t, v)
        adjF = [list(F[v]) for v in range(15)]
        col = kcol_sat(adjF, 15, 7)
        if col is not None:
            cls = [[v for v in range(n0) if col[v] == c] for c in range(7)]
            assert all(cls)
            bs = []
            for t in TT:
                b = pool.id(('b', t, it))
                for S in cls: add([-b] + [x[t, v] for v in S])
                bs.append(b)
            add(bs); continue
        raw += 1
        add([-x[t, v] for t in TT for v in nb[t]] + [x[t, v] for t in TT for v in range(n0) if v not in nb[t]])
        ok = True
        for v in range(15):
            Fv = nx.convert_node_labels_to_integers(F.subgraph([u for u in range(15) if u != v]))
            if not chi_at_most([list(Fv[u]) for u in range(14)], 14, 7): ok = False; break
        if ok and any((not F.has_edge(a, b)) and set(F[a]) <= set(F[b]) for a in F for b in F if a != b): ok = False
        kept += ok
    s.delete()
    return alpha, chi, raw, kept

if __name__ == "__main__":
    chunk = sys.argv[1]; lines = [int(z) for z in sys.argv[2].split(',')]
    G6 = open(f'sms100/rall_{chunk}').read().split()
    LOG = open(f'sms100/rall_{chunk}.log').read().splitlines()
    for i in lines:
        a, c, raw, kept = run(nx.from_graph6_bytes(G6[i - 1].encode()))
        print(chunk, i, G6[i-1], 'alphaR', a, 'chiR', c, 'raw', raw, 'kept', kept, 'repo', LOG[i - 1], flush=True)

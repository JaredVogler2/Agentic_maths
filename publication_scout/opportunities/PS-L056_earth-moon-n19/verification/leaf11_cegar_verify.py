"""Independent re-check of leaf 11 (shares no code with work/A4_leaf11_exact/solve.py).

For a fixed G[O] (O = W u I, graph on 8 vertices given as a list of missing pairs M among the non-I-I pairs) decide
whether there is a 19-vertex graph G with:
  G[0..10] = K6 v C5 (Sulanke's graph, vertices 0..5 clique, 6..10 a 5-cycle, all joined), G[11..18] = K8 - I-triangle - M,
  min degree >= 9, at most 102 edges, no K9, and chromatic number >= 10.
Method: CEGAR.  Master: Glucose4 with totalizer cardinalities; no colouring clauses initially.  For each master
model the full 19-vertex graph is built and tested from scratch:
  * K9 test with networkx.find_cliques; a K9 found gives the clause "drop one of its cross edges";
  * 9-colourability by an exact DSATUR branch-and-bound (own code); a 9-colouring phi gives the (exact, sound) clause
    "some cross pair (o,h) with phi(o) = phi(h) becomes an edge" (otherwise phi remains a proper colouring).
UNSAT of the master = no such G.  A surviving model is a graph with chi >= 10 passing all constraints (reported).
Symmetry: only S6 on the clique columns is broken (column-lex, own encoding, non-increasing as integers).
"""
import sys, json, time
from itertools import combinations
import networkx as nx
from pysat.solvers import Glucose4
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

CLQ = range(6); CYC = [6, 7, 8, 9, 10]
OV = list(range(11, 19)); IV = [16, 17, 18]


def base_edges(M):
    E = set()
    for u, v in combinations(range(11), 2):
        if u in CLQ or v in CLQ:
            E.add((u, v))
    for k in range(5):
        E.add(tuple(sorted((CYC[k], CYC[(k + 1) % 5]))))
    miss = {tuple(sorted((a + 11, b + 11))) for a, b in M}
    for u, v in combinations(OV, 2):
        if u in IV and v in IV:
            continue
        if (u, v) not in miss:
            E.add((u, v))
    return E


def chromatic_le(adj, n, k):
    """exact: return a proper colouring with <= k colours or None (DSATUR backtracking)."""
    col = [-1] * n
    order_deg = [len(adj[v]) for v in range(n)]
    sys.setrecursionlimit(10000)
    def choose():
        best = -1; key = None
        for v in range(n):
            if col[v] < 0:
                sat = len({col[u] for u in adj[v] if col[u] >= 0})
                kk = (sat, order_deg[v])
                if key is None or kk > key:
                    key = kk; best = v
        return best
    def rec(maxc):
        v = choose()
        if v < 0:
            return True
        used = {col[u] for u in adj[v] if col[u] >= 0}
        for c in range(min(maxc + 2, k)):
            if c not in used:
                col[v] = c
                if rec(max(maxc, c)):
                    return True
                col[v] = -1
        return False
    return list(col) if rec(-1) else None


def check_case(M, maxiter=10**7):
    E0 = base_edges(M)
    n = 19
    adj0 = [set() for _ in range(n)]
    for u, v in E0:
        adj0[u].add(v); adj0[v].add(u)
    pool = IDPool()
    X = {(o, h): pool.id((o, h)) for o in OV for h in range(11)}
    S = Glucose4()
    # degrees
    for v in range(n):
        need = 9 - len(adj0[v])
        if need <= 0:
            continue
        lits = [X[(v, h)] for h in range(11)] if v >= 11 else [X[(o, v)] for o in OV]
        if need > len(lits):
            return {"unsat": True, "iters": 0, "reason": "degree impossible"}
        for c in CardEnc.atleast(lits, bound=need, vpool=pool, encoding=EncType.totalizer).clauses:
            S.add_clause(c)
    budget = 102 - len(E0)
    for c in CardEnc.atmost(list(X.values()), bound=budget, vpool=pool, encoding=EncType.totalizer).clauses:
        S.add_clause(c)
    # S6 column lex on clique columns: col(h) >= col(h+1), via "first difference" selector variables
    for h in range(5):
        a = [X[(o, h)] for o in OV]; b = [X[(o, h + 1)] for o in OV]
        # d[t] = columns equal on rows < t ; require d[t] -> (a[t] or not b[t])
        d = [pool.id(("d", h, t)) for t in range(9)]
        S.add_clause([d[0]])
        for t in range(8):
            S.add_clause([-d[t], a[t], -b[t]])
            S.add_clause([-d[t], -a[t], -b[t], d[t + 1]])
            S.add_clause([-d[t], a[t], b[t], d[t + 1]])
    it = 0; ncol = 0; nk9 = 0
    while it < maxiter:
        it += 1
        if not S.solve():
            S.delete()
            return {"unsat": True, "iters": it, "colour_cuts": ncol, "k9_cuts": nk9}
        model = set(l for l in S.get_model() if l > 0)
        adj = [set(s) for s in adj0]
        for (o, h), var in X.items():
            if var in model:
                adj[o].add(h); adj[h].add(o)
        Gx = nx.Graph(); Gx.add_nodes_from(range(n))
        Gx.add_edges_from((u, v) for u in range(n) for v in adj[u] if u < v)
        assert Gx.number_of_edges() <= 102 and min(d for _, d in Gx.degree()) >= 9
        k9 = None
        for Q in nx.find_cliques(Gx):
            if len(Q) >= 9:
                # sorted: H vertices (< 11) first; omega(H) = 8, so these 9 contain an O vertex and a cross edge
                k9 = sorted(Q)[:9]
                break
        if k9 is not None:
            cut = [-X[(o, h)] for o in k9 if o >= 11 for h in k9 if h < 11]
            assert cut, "K9 inside fixed part"
            S.add_clause(cut); nk9 += 1
            continue
        phi = chromatic_le(adj, n, 9)
        if phi is None:
            S.delete()
            return {"unsat": False, "iters": it, "graph": sorted(Gx.edges())}
        cut = [X[(o, h)] for o in OV for h in range(11) if phi[o] == phi[h]]
        assert cut, "colouring cannot be destroyed"
        S.add_clause(cut); ncol += 1
    return {"unsat": None, "iters": it}


if __name__ == "__main__":
    lines = [l for l in open(sys.argv[1]) if l.strip()]
    a = int(sys.argv[2]); b = int(sys.argv[3])
    for ci in range(a, min(b, len(lines))):
        case = json.loads(lines[ci]); t0 = time.time()
        r = check_case(case["M"])
        r.update({"case": ci, "M": case["M"], "sec": round(time.time() - t0, 2)})
        print(json.dumps(r), flush=True)

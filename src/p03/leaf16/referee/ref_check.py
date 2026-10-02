"""Referee re-implementation (independent of src/p03/leaf16/attach_T.py).

Given a 15-vertex base F (graph6), decide whether an independent triple T = {a,b,c} can be attached so that
J = F + T has: deg(t) >= 8, sum deg(T) <= budget, omega(J) <= 7, alpha(J) <= 3, chi(J) >= 9.

Two methods:
  cegar : Glucose4 master with totalizer cardinality; 8-colourability of each candidate J decided by a separate
          Minisat22 colouring encoding; each 8-colouring found yields the clause "some t sees every colour class of
          the colouring restricted to F". No partition enumeration at all.
  cpsat : OR-Tools CP-SAT with a static encoding over all partitions of F into 8 independent sets, enumerated by a
          bitmask "class of the lowest uncovered vertex" recursion (different from attach_T.partitions).
Base sanity is checked with an independent bitmask chromatic test.
"""
import sys, random, time
import networkx as nx
from itertools import combinations
from pysat.solvers import Glucose4, Minisat22
from pysat.card import ITotalizer, CardEnc, EncType
from pysat.formula import IDPool

N = 15
T = (0, 1, 2)


def masks(G, n):
    return [sum(1 << u for u in G[v]) for v in range(n)]


def kcol_sat(adj, n, k):
    """Return a k-colouring (list) of the graph with neighbour lists adj, or None.  Minisat22 direct encoding."""
    var = lambda v, c: v * k + c + 1
    cls = []
    for v in range(n):
        cls.append([var(v, c) for c in range(k)])
        for c1 in range(k):
            for c2 in range(c1 + 1, k):
                cls.append([-var(v, c1), -var(v, c2)])
    for v in range(n):
        for u in adj[v]:
            if u > v:
                for c in range(k):
                    cls.append([-var(v, c), -var(u, c)])
    # symmetry breaking: colour a maximal clique (greedy, from a max-degree vertex) with colours 0,1,...
    order = sorted(range(n), key=lambda v: -len(adj[v]))
    Q = []
    for v in order:
        if all(v in adj[q] for q in Q):
            Q.append(v)
    if len(Q) > k:
        return None
    for i, q in enumerate(Q):
        cls.append([var(q, i)])
    with Minisat22(bootstrap_with=cls) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
        return [next(c for c in range(k) if var(v, c) in m) for v in range(n)]


def chi_at_most(adj, n, k):
    return kcol_sat(adj, n, k) is not None


def partitions_bitmask(M, n, k):
    """All partitions of {0..n-1} into exactly k nonempty independent sets (unordered).
    Recursion: the class containing the lowest uncovered vertex u is any independent set I with min(I) = u inside the
    uncovered set."""
    out = []
    full = (1 << n) - 1

    def indep_with(u, rem):
        # all independent subsets of rem containing u (u = lowest bit of rem)
        res = []
        cand0 = rem & ~(1 << u) & ~M[u]
        def rec(cur, cand):
            res.append(cur)
            c = cand
            while c:
                w = c & -c
                i = w.bit_length() - 1
                c ^= w
                rec(cur | w, c & ~M[i])
        rec(1 << u, cand0)
        return res

    def rec(rem, classes):
        if rem == 0:
            if len(classes) == k:
                out.append(list(classes))
            return
        if len(classes) == k:
            return
        u = (rem & -rem).bit_length() - 1
        for I in indep_with(u, rem):
            classes.append(I)
            rec(rem & ~I, classes)
            classes.pop()
    rec(full, [])
    return out


def side_constraints(G):
    """omega/alpha clause data from F, computed with networkx."""
    K7 = [c for c in nx.enumerate_all_cliques(G) if len(c) == 7]
    H = nx.complement(G)
    I3 = [c for c in nx.enumerate_all_cliques(H) if len(c) == 3]
    I2 = list(H.edges())
    return K7, I3, I2


def check_base(G):
    adj = [list(G[v]) for v in range(N)]
    assert G.number_of_nodes() == N
    info = {}
    info["e"] = G.number_of_edges()
    info["chi8"] = (not chi_at_most(adj, N, 7)) and chi_at_most(adj, N, 8)
    crit = True
    for v in range(N):
        Gv = G.copy(); Gv.remove_node(v); Gv = nx.convert_node_labels_to_integers(Gv)
        if not chi_at_most([list(Gv[u]) for u in range(N - 1)], N - 1, 7):
            crit = False
    info["crit"] = crit
    info["delta"] = min(d for _, d in G.degree())
    info["omega"] = max(len(c) for c in nx.find_cliques(G))
    info["alpha"] = max(len(c) for c in nx.find_cliques(nx.complement(G)))
    info["dom"] = any((not G.has_edge(x, y)) and set(G[x]) <= set(G[y]) for x in G for y in G if x != y)
    return info


def J_from(G, nb):
    J = nx.Graph(); J.add_nodes_from(range(18)); J.add_edges_from(G.edges())
    for t in T:
        for v in nb[t]:
            J.add_edge(15 + t, v)
    return J


def verify_J(J):
    adj = [list(J[v]) for v in range(18)]
    chi9 = not chi_at_most(adj, 18, 8)
    crit = chi9 and all(chi_at_most([[u if u < v else u - 1 for u in J[w] if u != v] for w in range(18) if w != v], 17, 8)
                        for v in range(18))
    om = max(len(c) for c in nx.find_cliques(J))
    al = max(len(c) for c in nx.find_cliques(nx.complement(J)))
    return dict(e=J.number_of_edges(), chi9=chi9, crit9=crit, omega=om, alpha=al,
                degT=[J.degree(15 + t) for t in T])


def cegar(G, budget, use_side=True, max_iter=100000, want=1):
    pool = IDPool()
    x = {(t, v): pool.id(("x", t, v)) for t in T for v in range(N)}
    s = Glucose4()
    allx = [x[t, v] for t in T for v in range(N)]
    tot = ITotalizer(lits=allx, ubound=budget + 1, top_id=pool.top)
    pool.occupy(pool.top + 1, tot.top_id)
    for c in tot.cnf.clauses:
        s.add_clause(c)
    if budget < len(allx):
        s.add_clause([-tot.rhs[budget]])  # at most budget
    for t in T:
        enc = CardEnc.atleast([x[t, v] for v in range(N)], bound=8, vpool=pool, encoding=EncType.totalizer)
        for c in enc.clauses:
            s.add_clause(c)
    if use_side:
        K7, I3, I2 = side_constraints(G)
        for K in K7:
            for t in T:
                s.add_clause([-x[t, v] for v in K])
        for S in I3:
            for t in T:
                s.add_clause([x[t, v] for v in S])
        for (u, w) in I2:
            for t1, t2 in combinations(T, 2):
                s.add_clause([x[t1, u], x[t1, w], x[t2, u], x[t2, w]])
        for v in range(N):
            s.add_clause([x[t, v] for t in T])
    it = 0
    found = []
    while it < max_iter:
        it += 1
        if not s.solve():
            break
        m = set(l for l in s.get_model() if l > 0)
        nb = {t: [v for v in range(N) if x[t, v] in m] for t in T}
        J = J_from(G, nb)
        col = kcol_sat([list(J[v]) for v in range(18)], 18, 8)
        if col is None:
            found.append((nb, verify_J(J)))
            if len(found) >= want:
                break
            s.add_clause([-x[t, v] for t in T for v in nb[t]] + [x[t, v] for t in T for v in range(N) if v not in nb[t]])
            continue
        classes = [[v for v in range(N) if col[v] == c] for c in range(8)]
        classes = [c for c in classes if c]
        assert len(classes) == 8  # chi(F) = 8
        bs = []
        for t in T:
            b = pool.id(("b", t, it))
            for S in classes:
                s.add_clause([-b] + [x[t, v] for v in S])
            bs.append(b)
        s.add_clause(bs)
    s.delete()
    return it, found


def cpsat(G, budget, P, use_side=True, timeout=600):
    from ortools.sat.python import cp_model
    md = cp_model.CpModel()
    x = {(t, v): md.NewBoolVar(f"x{t}_{v}") for t in T for v in range(N)}
    md.Add(sum(x.values()) <= budget)
    for t in T:
        md.Add(sum(x[t, v] for v in range(N)) >= 8)
    for i, part in enumerate(P):
        bs = []
        for t in T:
            b = md.NewBoolVar("")
            for S in part:
                vs = [v for v in range(N) if S >> v & 1]
                md.AddBoolOr([x[t, v] for v in vs]).OnlyEnforceIf(b)
            bs.append(b)
        md.AddBoolOr(bs)
    if use_side:
        K7, I3, I2 = side_constraints(G)
        for K in K7:
            for t in T:
                md.AddBoolOr([x[t, v].Not() for v in K])
        for S in I3:
            for t in T:
                md.AddBoolOr([x[t, v] for v in S])
        for (u, w) in I2:
            for t1, t2 in combinations(T, 2):
                md.AddBoolOr([x[t1, u], x[t1, w], x[t2, u], x[t2, w]])
        for v in range(N):
            md.AddBoolOr([x[t, v] for t in T])
    sv = cp_model.CpSolver()
    sv.parameters.num_workers = 1
    sv.parameters.max_time_in_seconds = timeout
    st = sv.Solve(md)
    if st == cp_model.INFEASIBLE:
        return "UNSAT", None
    if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        nb = {t: [v for v in range(N) if sv.Value(x[t, v])] for t in T}
        return "SAT", verify_J(J_from(G, nb))
    return sv.StatusName(st), None


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--method", default="cegar")
    ap.add_argument("--budget", type=int, default=0)
    ap.add_argument("--noside", action="store_true")
    ap.add_argument("--only", type=str, default="")
    a = ap.parse_args()
    lines = [l.strip() for l in open(a.file) if l.strip()]
    idx = list(range(len(lines)))
    if a.sample:
        random.seed(a.seed)
        idx = sorted(random.sample(idx, a.sample))
    if a.only:
        idx = [int(i) for i in a.only.split(",")]
    for i in idx:
        G = nx.from_graph6_bytes(lines[i].encode())
        t0 = time.time()
        bi = check_base(G)
        budget = a.budget or min(29, 84 - bi["e"])
        out = [i + 1, lines[i], bi["e"], f"chi8={bi['chi8']}", f"crit={bi['crit']}", f"d={bi['delta']}",
               f"om={bi['omega']}", f"al={bi['alpha']}", f"dom={bi['dom']}", f"budget={budget}"]
        if a.method in ("cpsat", "both"):
            M = masks(G, N)
            P = partitions_bitmask(M, N, 8)
            r, info = cpsat(G, budget, P, use_side=not a.noside)
            out += [f"nparts={len(P)}", f"cpsat={r}", info]
        if a.method in ("cegar", "both"):
            it, found = cegar(G, budget, use_side=not a.noside)
            out += [f"cegar_iters={it}", f"cegar_J={len(found)}", found[0][1] if found else ""]
        out.append(f"{time.time() - t0:.1f}s")
        print(*out, flush=True)

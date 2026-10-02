"""P03 n = 19, leaf 16: attach an independent triple T to a 15-vertex base F.

Setting (research/P03_LEAF16_ALPHA3_2026-10-02.md): G = K1 v J, J 9-critical on 18 vertices, e(J) <= 84,
omega(J) <= 7, alpha(J) <= 3; for every independent triple T of J, F = J - T is 8-critical with
e(F) = e(J) - sum_T deg <= 60.

Input: lines "[(u,v),...]" (candidate F, 15 vertices), or graph6 lines (then each log line carries the graph6 key).  For each F:
  1. keep F only if it is 8-critical (chi(F) = 8 and chi(F - v) <= 7 for all v);
  2. enumerate every partition of V(F) into 8 independent sets (all 8-colourings up to colour names);
  3. SAT over x[t][v] (t in T = {15,16,17}, v in F): J = F + T with T independent, deg(t) >= 8,
     sum deg(T) <= min(29, 84 - e(F)), J not 8-colourable (for every partition some t sees all 8 classes),
     omega(J) <= 7, alpha(J) <= 3;
  4. each model is decoded, re-checked from scratch (chi(J) = 9, 9-criticality, alpha, omega, edges, degrees) and
     reported; it is then blocked and the search continues.
Output: one line per F with the number of partitions and surviving J.
"""
import sys
from ast import literal_eval
from itertools import combinations
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

N = 15


def adj_of(edges, n):
    A = [set() for _ in range(n)]
    for u, v in edges:
        A[u].add(v); A[v].add(u)
    return A


def colourable(A, verts, k):
    """Is the induced subgraph on verts k-colourable?  DSATUR-style backtracking."""
    verts = list(verts)
    col = {}
    def pick():
        best, bs = None, -1
        for v in verts:
            if v in col:
                continue
            s = len({col[u] for u in A[v] if u in col})
            if s > bs:
                best, bs = v, s
        return best
    def rec(used):
        v = pick()
        if v is None:
            return True
        forb = {col[u] for u in A[v] if u in col}
        for c in range(min(used + 1, k)):
            if c not in forb:
                col[v] = c
                if rec(max(used, c + 1)):
                    return True
                del col[v]
        return False
    return rec(0)


def partitions(A, n, k):
    """All partitions of range(n) into exactly k nonempty independent sets (colour classes unlabelled)."""
    out = []
    order = sorted(range(n), key=lambda v: -len(A[v]))
    classes = []
    def rec(i):
        if n - i < k - len(classes):
            return
        if i == n:
            if len(classes) == k:
                out.append([frozenset(c) for c in classes])
            return
        v = order[i]
        for c in classes:
            if not (A[v] & c):
                c.add(v); rec(i + 1); c.remove(v)
        if len(classes) < k:
            classes.append({v}); rec(i + 1); classes.pop()
    rec(0)
    return out


def cliques_of_size(A, n, s):
    res = []
    def rec(cur, cand):
        if len(cur) == s:
            res.append(tuple(cur)); return
        for v in sorted(cand):
            if v > (cur[-1] if cur else -1):
                rec(cur + [v], cand & A[v])
    rec([], set(range(n)))
    return res


def indep_sets(A, n, s):
    res = []
    def rec(cur, cand):
        if len(cur) == s:
            res.append(tuple(cur)); return
        for v in sorted(cand):
            if v > (cur[-1] if cur else -1):
                rec(cur + [v], cand - A[v] - {v})
    rec([], set(range(n)))
    return res


def check_J(edgesJ):
    n = 18
    A = adj_of(edgesJ, n)
    e = len(edgesJ)
    info = {"e": e, "delta": min(len(a) for a in A)}
    info["chi8"] = colourable(A, range(n), 8)
    info["critical"] = all(colourable(A, [u for u in range(n) if u != v], 8) for v in range(n))
    info["alpha4"] = len(indep_sets(A, n, 4)) > 0
    info["K8"] = len(cliques_of_size(A, n, 8)) > 0
    return info


def solve_F(edges):
    A = adj_of(edges, N)
    eF = len(edges)
    if colourable(A, range(N), 7):
        return "chi<8", 0, []
    if not all(colourable(A, [u for u in range(N) if u != v], 7) for v in range(N)):
        return "not_critical", 0, []
    P = partitions(A, N, 8)
    T = [0, 1, 2]
    pool = IDPool()
    x = {(t, v): pool.id(("x", t, v)) for t in T for v in range(N)}
    cl = []
    budget = int(__import__("os").environ.get("BUDGET", min(29, 84 - eF)))
    if budget < 24:
        return "budget", len(P), []
    allx = [x[t, v] for t in T for v in range(N)]
    enc = CardEnc.atmost(allx, bound=budget, vpool=pool, encoding=EncType.seqcounter)
    cl += enc.clauses
    for t in T:
        enc = CardEnc.atleast([x[t, v] for v in range(N)], bound=8, vpool=pool, encoding=EncType.seqcounter)
        cl += enc.clauses
    # not 8-colourable: for every partition, some t sees every class
    for part in P:
        bs = []
        for t in T:
            b = pool.id(("b", t, id(part)))
            for S in part:
                cl.append([-b] + [x[t, v] for v in S])
            bs.append(b)
        cl.append(bs)
    # omega(J) <= 7: no t adjacent to a K7 of F
    for K in cliques_of_size(A, N, 7):
        for t in T:
            cl.append([-x[t, v] for v in K])
    # alpha(J) <= 3
    for S in indep_sets(A, N, 3):          # t + independent triple of F
        for t in T:
            cl.append([x[t, v] for v in S])
    for S in indep_sets(A, N, 2):          # two t's + independent pair
        for t1, t2 in combinations(T, 2):
            cl.append([x[t1, v] for v in S] + [x[t2, v] for v in S])
    for v in range(N):                     # all of T + one vertex
        cl.append([x[t, v] for t in T])
    # symmetry: N(t0) <=lex ... skipped (sound without it)
    sols = []
    with Cadical153(bootstrap_with=cl) as s:
        while s.solve():
            m = set(l for l in s.get_model() if l > 0)
            nb = {t: [v for v in range(N) if x[t, v] in m] for t in T}
            edgesJ = list(edges) + [(v, 15 + t) for t in T for v in nb[t]]
            info = check_J(edgesJ)
            sols.append((nb, info))
            s.add_clause([-x[t, v] for t in T for v in nb[t]] + [x[t, v] for t in T for v in range(N) if v not in nb[t]])
            if len(sols) >= 50:
                break
    return "ok", len(P), sols


if __name__ == "__main__":
    k = 0
    for line in open(sys.argv[1]):
        line = line.strip()
        if line.startswith("["):
            edges, key = literal_eval(line), ""
        elif line:  # graph6 (15 vertices); the log line is keyed by the graph6 string
            import networkx as nx
            edges, key = [tuple(e) for e in nx.from_graph6_bytes(line.encode()).edges()], line
        else:
            continue
        k += 1
        status, npart, sols = solve_F(edges)
        print(k, len(edges), status, npart, len(sols), key, sols[:2] if sols else "", flush=True)

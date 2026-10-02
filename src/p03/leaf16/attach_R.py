"""P03 leaf 16, bases F with alpha(F) = 3: attach an independent triple T' to a 12-vertex graph R = F - T'.

R has 12 vertices, chi(R) = 7, alpha(R) <= 3, omega(R) <= 7, delta(R) >= 4 and e(R) <= 39
(research/P03_LEAF16_ALPHA3_2026-10-02.md, Lemma C).  Input: complements of the candidate R, as graph6.
Attach T' = {12, 13, 14} (independent) to get every F with:
  chi(F) >= 8 (exact: every partition of R into 7 independent sets is blocked by some t' seeing all 7 classes),
  delta(F) >= 7, deg_F(t') >= 7, sum deg_F(T') <= 29, 55 <= e(F) <= 60, alpha(F) <= 3, omega(F) <= 7.
Every F found is then filtered (8-critical, no dominated non-neighbour); survivors are written as edge lists
(the input format of attach_T.py).  stdout: one line per R: index, e(complement of R), number of F written.
"""
import sys
import networkx as nx
from itertools import combinations
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from attach_T import colourable, partitions, cliques_of_size, indep_sets, adj_of

n0 = 12


def process(Rbar):
    R = nx.complement(Rbar)
    A = [set(R[v]) for v in range(n0)]
    eR = R.number_of_edges()
    if colourable(A, range(n0), 6) or not colourable(A, range(n0), 7):
        return []  # chi(R) = 7 exactly (chi(J - T - T') = 7)
    P = partitions(A, n0, 7)
    T = [12, 13, 14]
    pool = IDPool()
    x = {(t, v): pool.id(("x", t, v)) for t in T for v in range(n0)}
    cl = []
    allx = [x[t, v] for t in T for v in range(n0)]
    cl += CardEnc.atmost(allx, bound=min(29, 60 - eR), vpool=pool, encoding=EncType.seqcounter).clauses
    if 55 - eR > 0:
        cl += CardEnc.atleast(allx, bound=55 - eR, vpool=pool, encoding=EncType.seqcounter).clauses
    for t in T:
        cl += CardEnc.atleast([x[t, v] for v in range(n0)], bound=7, vpool=pool, encoding=EncType.seqcounter).clauses
    for v in range(n0):  # delta(F) >= 7
        need = 7 - len(A[v])
        if need > 0:
            cl += CardEnc.atleast([x[t, v] for t in T], bound=need, vpool=pool, encoding=EncType.seqcounter).clauses
    for i, part in enumerate(P):
        bs = []
        for t in T:
            b = pool.id(("b", t, i))
            for S in part:
                cl.append([-b] + [x[t, v] for v in S])
            bs.append(b)
        cl.append(bs)
    for K in cliques_of_size(A, n0, 7):
        for t in T:
            cl.append([-x[t, v] for v in K])
    for S in indep_sets(A, n0, 3):
        for t in T:
            cl.append([x[t, v] for v in S])
    for S in indep_sets(A, n0, 2):
        for t1, t2 in combinations(T, 2):
            cl.append([x[t1, v] for v in S] + [x[t2, v] for v in S])
    for v in range(n0):
        cl.append([x[t, v] for t in T])
    out = []
    with Cadical153(bootstrap_with=cl) as s:
        while s.solve():
            m = set(l for l in s.get_model() if l > 0)
            nb = {t: [v for v in range(n0) if x[t, v] in m] for t in T}
            s.add_clause([-x[t, v] for t in T for v in nb[t]] + [x[t, v] for t in T for v in range(n0) if v not in nb[t]])
            edges = sorted(R.edges()) + [(v, t) for t in T for v in nb[t]]
            AF = adj_of(edges, 15)
            if colourable(AF, range(15), 7):
                raise RuntimeError("encoding error: F is 7-colourable")
            if not all(colourable(AF, [u for u in range(15) if u != v], 7) for v in range(15)):
                continue
            if any(u not in AF[v] and AF[u] <= AF[v] for u in range(15) for v in range(15) if u != v):
                continue
            out.append(edges)
    return out


if __name__ == "__main__":
    k = 0
    fo = open(sys.argv[2], "w")
    for line in open(sys.argv[1]):
        Rbar = nx.from_graph6_bytes(line.strip().encode())
        k += 1
        res = process(Rbar)
        for e in res:
            fo.write(str([tuple(sorted(p)) for p in e]).replace(" ", "") + "\n")
        fo.flush()
        print(k, Rbar.number_of_edges(), len(res), flush=True)

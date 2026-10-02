"""P03, n = 19, leaf 16: the case where a maximum family of pairwise disjoint independent triples of J has size k.

J has 18 vertices, is 9-critical, alpha(J) <= 3, omega(J) <= 7, delta(J) >= 8, 76 <= e(J) <= 84, and no
non-adjacent x, y with N(x) contained in N(y).  Vertices 3i, 3i+1, 3i+2 (i < k) form the k triples; R is the rest.
Maximality: J[R] has no independent triple.  chi(J) >= 9 and the k triples as colour classes: a matching of size
10 - 2k in the complement of J[R] would give a colouring with 18 - 2k - (10 - 2k) = 8 classes, so it is forbidden.
Lemma 2 (got-p03/research/T16_DEGREE_SUM_LEMMA.md): every independent triple has J-degree sum <= 29.
Usage: leaf16k.py OUT.enc k [nolemma2]
"""
import sys
from itertools import combinations
from pysms.graph_builder import GraphEncodingBuilder

k = int(sys.argv[2])
n = 18
g = GraphEncodingBuilder(n)
g.maxIndependentSet(3)
g.maxClique(7)
g.minDegree(8)
g.numEdgesLow(76)
g.numEdgesUpp(84)
g.noSubsumingNeighborhoods()
E = g.var_edge
for i in range(k):
    for u, v in combinations(range(3 * i, 3 * i + 3), 2):
        g.append([-E(u, v)])
R = list(range(3 * k, n))
for x, y, z in combinations(R, 3):
    g.append([E(x, y), E(x, z), E(y, z)])
mu = 10 - 2 * k


def matchings(vs, size):
    if size == 0:
        yield []
        return
    if len(vs) < 2 * size:
        return
    a = vs[0]
    yield from matchings(vs[1:], size)
    for j in range(1, len(vs)):
        rest = vs[1:j] + vs[j + 1:]
        for m in matchings(rest, size - 1):
            yield [(a, vs[j])] + m


cnt = 0
for m in matchings(R, mu):
    g.append([E(a, b) for a, b in m])
    cnt += 1
if not (len(sys.argv) > 3 and sys.argv[3] == "nolemma2"):
    CU = 15
    ge = {v: g.counterFunction([E(v, u) for u in g.V if u != v], CU) for v in g.V}
    for x, y, z in combinations(g.V, 3):
        for a in range(8, CU + 1):
            for b in range(8, CU + 1):
                c = 30 - a - b
                if 8 <= c <= CU:
                    g.append([E(x, y), E(x, z), E(y, z), -ge[x][a - 1], -ge[y][b - 1], -ge[z][c - 1]])
g.print_dimacs(open(sys.argv[1], "w"))
print("k", k, "matching clauses", cnt, "partition", " ".join(["3"] * k + [str(len(R))]))

"""P03, n = 19, leaf 11 as an SMS instance.

Vertices 0..5 = K6, 6..10 = C5 (6-7-8-9-10-6), with H = K6 v C5 induced on 0..10; W = 11..15; I = 16..18 independent.
G: delta >= 9, e(G) <= 102, omega <= 8 (K9-free), no non-adjacent x, y with N(x) contained in N(y);
chi(G) >= 10 is checked by SMS (--min-chromatic-number 10).
"strong" adds two consequences of the degree/edge count (see the research note):
  e(G[W u I]) >= 20 and e(V(H), W u I) <= 32.
Usage: leaf11.py OUT.enc [strong]
"""
import sys
from itertools import combinations
from pysms.graph_builder import GraphEncodingBuilder

n = 19
g = GraphEncodingBuilder(n)
C = [6, 7, 8, 9, 10]
I = range(16, 19)
base = set()
for u, v in combinations(range(11), 2):
    if u < 6 or v < 6:
        base.add((u, v))
for i in range(5):
    a, b = C[i], C[(i + 1) % 5]
    base.add((min(a, b), max(a, b)))
for u, v in combinations(range(11), 2):
    g.append([g.var_edge(u, v) if (u, v) in base else -g.var_edge(u, v)])
for u, v in combinations(I, 2):
    g.append([-g.var_edge(u, v)])
g.minDegree(9)
g.numEdgesUpp(102)
g.maxClique(8)
g.noSubsumingNeighborhoods()
if len(sys.argv) > 2 and sys.argv[2] == "strong":
    out = range(11, 19)
    g.counterFunction([g.var_edge(u, v) for u, v in combinations(out, 2)], 20, atLeast=20)
    g.counterFunction([g.var_edge(u, v) for u in range(11) for v in out], 32, atMost=32)
g.print_dimacs(open(sys.argv[1], "w"))
print(len(base), "base edges; written", sys.argv[1])

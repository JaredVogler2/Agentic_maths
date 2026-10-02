"""Filter geng complements: F = complement(H) with chi(F) >= 8, omega(F) <= 7, no dominated non-neighbour in F."""
import sys, networkx as nx
sys.path.insert(0, '.')
from attach_T import colourable, adj_of
out = open(sys.argv[2], "w"); k = 0
for line in open(sys.argv[1]):
    H = nx.from_graph6_bytes(line.strip().encode())
    F = nx.complement(H)
    A = [set(F[v]) for v in range(15)]
    if colourable(A, range(15), 7):
        continue
    if max(len(c) for c in nx.find_cliques(F)) > 7:
        continue
    if any(u not in A[v] and A[u] <= A[v] for u in range(15) for v in range(15) if u != v):
        continue
    out.write(str(sorted(tuple(sorted(e)) for e in F.edges())).replace(" ", "") + "\n"); k += 1
print(k, "kept")

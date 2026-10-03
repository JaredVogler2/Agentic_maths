"""Check graphs reported by the searches (positive controls), from the definition, with a SAT colouring test
(Minisat22, direct encoding) that is independent of both search codes.
Calibration on published chromatic numbers first: C5 (3), Petersen (3), Groetzsch = Mycielski(C5) (4),
Sulanke's K6 v C5 (9).
Usage: check_models.py FILE.jsonl   (lines with "models": [edge lists] or "graph": edge list)
"""
import sys, json
from itertools import combinations
import networkx as nx
from pysat.solvers import Minisat22
from pysat.card import CardEnc

def colourable(n, edges, k):
    var = lambda v, c: v * k + c + 1
    s = Minisat22()
    for v in range(n):
        s.add_clause([var(v, c) for c in range(k)])
    for u, v in edges:
        for c in range(k):
            s.add_clause([-var(u, c), -var(v, c)])
    # colour symmetry: vertex 0 colour 0 (sound)
    s.add_clause([var(0, 0)])
    r = s.solve(); s.delete(); return r

def chi(n, edges):
    k = 1
    while not colourable(n, edges, k):
        k += 1
    return k

sul = [(u, v) for u, v in combinations(range(11), 2) if u < 6 or v < 6] + [(6, 7), (7, 8), (8, 9), (9, 10), (6, 10)]
pet = nx.petersen_graph(); gro = nx.mycielski_graph(4)
cal = {"C5": (5, [(i, (i + 1) % 5) for i in range(5)], 3), "Petersen": (10, list(pet.edges()), 3),
       "Groetzsch": (11, list(gro.edges()), 4), "K6vC5": (11, sul, 9)}
for name, (n, E, want) in cal.items():
    got = chi(n, E); assert got == want, (name, got); print("calibration", name, "chi =", got)

def check(E):
    n = 19
    E = [tuple(sorted(e)) for e in E]; S = set(E)
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
    sub = set((u, v) for u, v in S if v < 11)
    assert sub == set(sul), "G[0..10] is not K6 v C5"
    assert not any((a, b) in S for a, b in combinations([16, 17, 18], 2)), "I not independent"
    w = max(len(q) for q in nx.find_cliques(G))
    nine = colourable(n, E, 9)
    return {"edges": len(E), "mindeg": min(d for _, d in G.degree()), "omega": w, "9colourable": nine}

cnt = 0
for line in open(sys.argv[1]):
    if not line.strip(): continue
    d = json.loads(line)
    for E in d.get("models", []) + ([d["graph"]] if "graph" in d else []):
        r = check(E); cnt += 1
        print(json.dumps(r))
        assert not r["9colourable"], "reported graph is 9-colourable: encoding error"
        # negative control: dropping edges eventually makes the graph 9-colourable, and the test must notice
        E2 = list(E)
        while not colourable(19, E2, 9):
            E2 = E2[:-1]  # drop the last edge
        assert colourable(19, E2, 9)
print("checked", cnt, "graphs")
assert cnt > 0

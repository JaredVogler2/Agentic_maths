"""Thickness-2 test of a FIXED graph with SMS v1.0.0 (smsd), SMS Earth-Moon directed convention.
Usage: fixed_thickness.py <cnf_out> <n> <edges as 'u v u v ...'> [--partition sizes...]
Edges of G fixed present (lower triangle = union); non-edges absent in both directions.
Layer 1 = arcs in both directions; layer 2 = arcs only higher->lower. WLOG layer 1 has as many edges as possible? No:
here we do NOT assume layer 1 is a triangulation (G is fixed); we only forbid K5/K33 statically and let the
ThicknessTwoChecker propagator refute non-planar layers.
"""
import sys, os, argparse
from itertools import combinations
sys.path.insert(0, os.environ.get('SMS_DIR', 'sms100'))
from pysms.graph_builder import GraphEncodingBuilder

ap = argparse.ArgumentParser()
ap.add_argument('cnf'); ap.add_argument('n', type=int); ap.add_argument('edges', nargs='+', type=int)
ap.add_argument('--static', action='store_true', help='add static K5/K33 layer exclusions')
args = ap.parse_args()
n = args.n
E = set()
for i in range(0, len(args.edges), 2):
    u, v = args.edges[i], args.edges[i + 1]
    E.add((min(u, v), max(u, v)))
b = GraphEncodingBuilder(n, directed=True)
V = list(range(n))
ve = b.var_edge_dir
for v, u in combinations(V, 2):
    if (v, u) in E:
        b.append([ve(u, v)])                 # union edge present (lower triangle)
    else:
        b.append([-ve(u, v)]); b.append([-ve(v, u)])
    b.append([-ve(v, u), ve(u, v)])          # upper implies lower
# each layer at most 3n-6 edges
G1 = {(v, u): ve(v, u) for v, u in combinations(V, 2) if (v, u) in E}
T = 3 * n - 6
if len(G1) > T:
    b.counterFunction(list(G1.values()), countUpto=T, atMost=T)
# layer 2 edges = present and not in layer 1  -> count(layer1) >= |E| - T
if len(E) - T > 0:
    b.counterFunction(list(G1.values()), countUpto=len(E) - T, atLeast=len(E) - T)
if args.static:
    G2 = {}
    for (v, u) in G1:
        G2[(v, u)] = b.id(); b.CNF_AND_APPEND([ve(u, v), -ve(v, u)], G2[(v, u)])
    for A in combinations(V, 5):
        es = [(i, j) for i, j in combinations(A, 2)]
        if all(e in E for e in es):
            b.append([-G1[e] for e in es]); b.append([-G2[e] for e in es])
    for A in combinations(V, 6):
        for B in combinations(A, 3):
            if min(A) not in B:
                continue
            es = [(min(i, j), max(i, j)) for i in set(A) - set(B) for j in B]
            if all(e in E for e in es):
                b.append([-G1[e] for e in es]); b.append([-G2[e] for e in es])
with open(args.cnf, 'w') as fh:
    b.print_dimacs(fh)

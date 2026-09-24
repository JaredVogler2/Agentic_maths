"""SMS (v1.0.0, smsd) encoding for the residual Gallai cases of the Earth-Moon problem.

Search: a biplanar graph G on n = a + nF vertices, given as a directed graph (SMS Earth-Moon convention:
an edge present in both directions lies in layer G1, an edge present only from the higher to the lower
vertex lies in layer G2), such that
  * vertices 0..a-1 ("apexes") are adjacent in G to every other vertex        [G = K_a v F]
  * chi(G) >= chi (lazy colouring clauses, --min-chromatic-number)
  * G1 is a triangulation (WLOG, adding edges keeps every other constraint)
  * min degree >= chi-1, e(G) >= emin, K_{9-a} not contained in F (omega(G) <= 8 since K_9 has thickness 3)
  * K_5 and K_{3,3} forbidden statically in each layer (redundant with the thickness-2 propagator)
Symmetry breaking: SMS minimality check with initial partition [a, nF].
"""
import sys, os, argparse
from itertools import combinations
sys.path.insert(0, os.environ.get('SMS_DIR', 'sms100'))
from pysms.graph_builder import GraphEncodingBuilder

ap = argparse.ArgumentParser()
ap.add_argument('--n', type=int, required=True)
ap.add_argument('--a', type=int, required=True)
ap.add_argument('--chi', type=int, default=10)
ap.add_argument('--emin', type=int, default=0, help='lower bound on e(G)')
ap.add_argument('--emax', type=int, default=None, help='upper bound on e(G)')
ap.add_argument('--omega-free', type=int, default=None, help='forbid K_s among F-vertices (default 9-a)')
ap.add_argument('--no-static-kuratowski', action='store_true')
ap.add_argument('--cnf', required=True)
args = ap.parse_args()

n, a = args.n, args.a
b = GraphEncodingBuilder(n, directed=True)
V = list(range(n))
var_edge = b.var_edge_dir
G = [[None] * n for _ in V]
G1 = [[None] * n for _ in V]
G2 = [[None] * n for _ in V]
for v, u in combinations(V, 2):          # v < u
    G[v][u] = G[u][v] = var_edge(u, v)   # lower triangle: union
    G1[v][u] = G1[u][v] = var_edge(v, u) # upper triangle: layer 1
for v, u in combinations(V, 2):
    G2[v][u] = G2[u][v] = b.id()
    b.CNF_AND_APPEND([+var_edge(u, v), -var_edge(v, u)], G2[v][u])
    b.append([-var_edge(v, u), +var_edge(u, v)])   # upper implies lower
# layer 1 triangulation, layer 2 at most a triangulation
T = 3 * (n - 2)
b.counterFunction([G1[i][j] for i, j in combinations(V, 2)], countUpto=T, atMost=T, atLeast=T)
b.counterFunction([G2[i][j] for i, j in combinations(V, 2)], countUpto=T, atMost=T)
# min degree
for i in V:
    b.counterFunction([G[i][j] for j in V if j != i], countUpto=args.chi - 1, atLeast=args.chi - 1)
# apexes adjacent to everything
for i in range(a):
    for j in V:
        if j != i:
            b.append([G[i][j]])
# total edges
allE = [G[i][j] for i, j in combinations(V, 2)]
if args.emin:
    b.counterFunction(allE, countUpto=args.emin, atLeast=args.emin)
emax = args.emax if args.emax is not None else 6 * n - 12
b.counterFunction(allE, countUpto=emax, atMost=emax)
# clique bound inside F
s = args.omega_free if args.omega_free is not None else 9 - a
Fv = list(range(a, n))
if s <= len(Fv):
    for S in combinations(Fv, s):
        b.append([-G[i][j] for i, j in combinations(S, 2)])
# static Kuratowski exclusions per layer (as in SMS v1.0.0 Earth-Moon encoding)
if not args.no_static_kuratowski:
    for A in combinations(V, 5):
        b.append([-G1[i][j] for i, j in combinations(A, 2)])
        b.append([-G2[i][j] for i, j in combinations(A, 2)])
    for A in combinations(V, 6):
        for B in combinations(A, 3):
            if min(A) not in B:
                continue
            b.append([-G1[i][j] for i in set(A) - set(B) for j in B])
            b.append([-G2[i][j] for i in set(A) - set(B) for j in B])
with open(args.cnf, 'w') as fh:
    b.print_dimacs(fh)
print('wrote', args.cnf, 'clauses', len(b))

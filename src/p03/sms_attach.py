"""Engine E2 for the n=19 attachment problems: SMS (smsg, v1.0.0) with its chromatic-number propagator.

Encodes graphs G on B u W u I (|B|=t, |W|=s=16-t, |I|=3) with
  * G[B] = H (fixed base, unit clauses), I independent,
  * min degree >= 9, e(G) <= 102,
  * K9-free (static clauses over 9-sets not inside B; H itself is K9-free),
  * degree-9 vertices induce no C4 and no diamond (Gallai: low-vertex subgraph of a critical graph is a Gallai forest)
    -- optional, --gallai (encoded with degree-exactly-9 indicator variables),
  * chi(G) >= 10 via --min-chromatic-number (lazy colouring clauses inside SMS).
Symmetry breaking: SMS minimality check with initial partition [1]*t + [s] + [3]: only permutations inside W and inside
I are used, which is sound because the base labelling is fixed.
All solutions are enumerated (--all-graphs); each must then pass the counting filters (F1, F2) and a thickness-2 test.
"""
import sys, os, argparse, ast, itertools
sys.path.insert(0, os.environ.get('SMS_DIR', 'sms100'))
from pysms.graph_builder import GraphEncodingBuilder

ap = argparse.ArgumentParser()
ap.add_argument('--base', required=True, help='SMS edge-list line of H (file, first line starting with [)')
ap.add_argument('--line', type=int, default=0, help='which base line to use')
ap.add_argument('--t', type=int, required=True)
ap.add_argument('--gallai', action='store_true')
ap.add_argument('--cnf', required=True)
args = ap.parse_args()
lines = [l for l in open(args.base) if l.startswith('[')]
H = set(tuple(sorted(e)) for e in ast.literal_eval(lines[args.line].strip()))
t = args.t; s = 16 - t; n = 19
B = list(range(t)); W = list(range(t, t + s)); I = list(range(t + s, n)); V = list(range(n))
b = GraphEncodingBuilder(n, directed=False)
E = b.var_edge
for u, v in itertools.combinations(B, 2):
    b.append([E(u, v)] if (u, v) in H else [-E(u, v)])
for u, v in itertools.combinations(I, 2):
    b.append([-E(u, v)])
for v in V:
    b.counterFunction([E(v, u) for u in V if u != v], countUpto=9, atLeast=9)
allE = [E(u, v) for u, v in itertools.combinations(V, 2)]
b.counterFunction(allE, countUpto=102, atMost=102)
for S in itertools.combinations(V, 9):
    if all(x in B for x in S):
        continue
    if sum(1 for x in S if x in I) > 1:
        continue  # I independent: no clique contains two I-vertices
    b.append([-E(u, v) for u, v in itertools.combinations(S, 2)])
if args.gallai:
    low = {}
    for v in V:
        low[v] = b.id()
        # low[v] -> deg(v) <= 9  (deg >= 9 already).  Encode deg(v) >= 10 -> not low: via counter
        cnt = b.counterFunction([E(v, u) for u in V if u != v], countUpto=10)
        # cnt[k-1] is true iff at least k true (pysms counter convention: list of 'at least i' literals)
        b.append([-low[v], -cnt[9]])   # low -> not(at least 10)
        b.append([low[v], cnt[9]])     # not low -> at least 10
    for Q in itertools.combinations(V, 4):
        a0, a1, a2, a3 = Q
        # the three ways to form a 4-cycle on Q
        for (p, q, r, w) in ((a0, a1, a2, a3), (a0, a1, a3, a2), (a0, a2, a1, a3)):
            cyc = [(p, q), (q, r), (r, w), (w, p)]
            chords = [(p, r), (q, w)]
            lowlits = [-low[x] for x in Q]
            # induced C4: all cycle edges, no chords
            b.append(lowlits + [-E(x, y) for x, y in cyc] + [E(x, y) for x, y in chords])
            # diamond: all cycle edges, exactly one chord
            b.append(lowlits + [-E(x, y) for x, y in cyc] + [-E(*chords[0]), E(*chords[1])])
            b.append(lowlits + [-E(x, y) for x, y in cyc] + [E(*chords[0]), -E(*chords[1])])
with open(args.cnf, 'w') as fh:
    b.print_dimacs(fh)
print('wrote', args.cnf, len(b), 'clauses; initial partition:', ' '.join(['1'] * t + [str(s), '3']))

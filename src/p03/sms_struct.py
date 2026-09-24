"""Structured SMS encodings for the n = 19, alpha >= 3 leaves (engine E2; run with the patched smsg that has
--biplanar-counting, and with --min-chromatic-number 10).

Vertex layout (19 vertices):
  [0, u)            universal part of the 9-critical Q (adjacent to every vertex of B = V(Q))   (--universal u)
  [u, t)            factor part F of Q (or, with --base, the fixed base H on [0, t))
  [t, 16)           W  (s = 16 - t vertices)
  [16, 19)          I  (independent triple)
Constraints (all valid in the leaf, see research/P03_SMALL_ORDER_NOTES.md section 3):
  * I independent; every degree >= 9; e(G) <= 102; no K9;
  * hmin <= e(G[B]) <= hmax;
  * with --universal: vertices [0,u) adjacent to all of B; fmin <= e(G[F]); delta(G[F]) >= fdeg;
  * with --base FILE: G[B] equals the given graph (vertices relabelled onto [0,t));
  * optional --gallai: degree-9 vertices induce no C4 and no diamond (Gallai 1963, low-vertex subgraph of a critical
    graph is a Gallai forest);
  * optional --alpha3: no independent 4-set (valid only after the t = 11 leaf is closed, see notes);
  * chi(G) >= 10 and the counting bounds are enforced lazily by smsg (--min-chromatic-number 10 --biplanar-counting).
The script prints the --initial-partition to use (blocks of interchangeable vertices).
"""
import sys, os, argparse, ast, itertools
sys.path.insert(0, os.environ.get('SMS_DIR', 'sms100'))
from pysms.graph_builder import GraphEncodingBuilder

ap = argparse.ArgumentParser()
ap.add_argument('--t', type=int, required=True)
ap.add_argument('--hmin', type=int, required=True)
ap.add_argument('--hmax', type=int, required=True)
ap.add_argument('--universal', type=int, default=None)
ap.add_argument('--fmin', type=int, default=0)
ap.add_argument('--fdeg', type=int, default=0)
ap.add_argument('--base', default=None, help='file with SMS edge-list lines of fixed bases H')
ap.add_argument('--line', type=int, default=0)
ap.add_argument('--gallai', action='store_true')
ap.add_argument('--alpha3', action='store_true')
ap.add_argument('--cnf', required=True)
args = ap.parse_args()
n = 19; t = args.t; s = 16 - t
B = list(range(t)); W = list(range(t, 16)); I = [16, 17, 18]; V = list(range(n))
g = GraphEncodingBuilder(n)
E = g.var_edge
def pairs(S):
    return list(itertools.combinations(S, 2))
for u, v in pairs(I):
    g.append([-E(u, v)])
for v in V:
    g.counterFunction([E(v, x) for x in V if x != v], countUpto=9, atLeast=9)
g.counterFunction([E(u, v) for u, v in pairs(V)], countUpto=102, atMost=102)
hb = [E(u, v) for u, v in pairs(B)]
g.counterFunction(hb, countUpto=args.hmax, atMost=args.hmax)
if args.hmin > 0:
    g.counterFunction(hb, countUpto=args.hmin, atLeast=args.hmin)
if args.base:
    lines = [l for l in open(args.base) if l.startswith('[')]
    H = set(tuple(sorted(e)) for e in ast.literal_eval(lines[args.line].strip()))
    assert max(max(e) for e in H) < t
    assert args.hmin <= len(H) <= args.hmax, f'base has {len(H)} edges, outside [{args.hmin},{args.hmax}]'
    for u, v in pairs(B):
        g.append([E(u, v)] if (u, v) in H else [-E(u, v)])
    partition = ['1'] * t
else:
    u0 = args.universal
    Fv = list(range(u0, t))
    for a in range(u0):
        for b in B:
            if b != a:
                g.append([E(a, b)])
    fe = [E(x, y) for x, y in pairs(Fv)]
    if args.fmin > 0:
        g.counterFunction(fe, countUpto=args.fmin, atLeast=args.fmin)
    if args.fdeg > 0:
        for x in Fv:
            g.counterFunction([E(x, y) for y in Fv if y != x], countUpto=args.fdeg, atLeast=args.fdeg)
    partition = ([str(u0)] if u0 > 0 else []) + [str(len(Fv))]
if s > 0:
    partition.append(str(s))
partition.append('3')
# no K9 (a clique contains at most one vertex of the independent set I)
for S in itertools.combinations(V, 9):
    if sum(1 for x in S if x in I) > 1:
        continue
    if args.base and all(x in B for x in S):
        continue
    g.append([-E(x, y) for x, y in pairs(S)])
if args.alpha3:
    for S in itertools.combinations(V, 4):
        g.append([E(x, y) for x, y in pairs(S)])
if args.gallai:
    low = {}
    for v in V:
        low[v] = g.id()
        cnt = g.counterFunction([E(v, x) for x in V if x != v], countUpto=10)
        g.append([-low[v], -cnt[9]])
        g.append([low[v], cnt[9]])
    for Q in itertools.combinations(V, 4):
        a0, a1, a2, a3 = Q
        for (p, q, r, w) in ((a0, a1, a2, a3), (a0, a1, a3, a2), (a0, a2, a1, a3)):
            cyc = [(p, q), (q, r), (r, w), (w, p)]
            ch = [(p, r), (q, w)]
            L = [-low[x] for x in Q]
            g.append(L + [-E(x, y) for x, y in cyc] + [E(*ch[0]), E(*ch[1])])
            g.append(L + [-E(x, y) for x, y in cyc] + [-E(*ch[0]), E(*ch[1])])
            g.append(L + [-E(x, y) for x, y in cyc] + [E(*ch[0]), -E(*ch[1])])
with open(args.cnf, 'w') as fh:
    g.print_dimacs(fh)
print(' '.join(partition))

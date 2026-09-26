"""Random cyclic (Z_m-voltage) lifts of small snarks, filtered to girth >= 7, tested for 3-edge-colourability.
(A lift of a 3-edge-colourable base is colourable, so only class-2 bases are worth lifting.)"""
import random, time, sys, json
import networkx as nx
from snarklib import *
from shrink_helpers import has_short_cycle
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 90
bases = {'Petersen': petersen(), 'J5': flower(5), 'J7': flower(7)}
plan = [('Petersen', m) for m in (5, 7, 9, 11, 13, 15, 19, 23, 29)] + [('J5', m) for m in (3, 5, 7, 9, 14)] + [('J7', m) for m in (2, 3, 5, 7, 10)]
t0 = time.time(); summary = []
per = budget / len(plan)
for name, m in plan:
    n0, E0 = bases[name]
    T = set(tuple(sorted(e)) for e in nx.minimum_spanning_edges(nx.Graph(E0), data=False))
    tried = g7 = uncol = 0; t1 = time.time(); best_girth = 0
    while time.time() - t1 < per and g7 < 60:
        tried += 1
        volt = {e: (0 if e in T else rng.randrange(m)) for e in E0}
        E = [(u * m + i, v * m + (i + volt[(u, v)]) % m) for (u, v) in E0 for i in range(m)]
        E = [tuple(sorted(e)) for e in E]
        n = n0 * m
        if has_short_cycle(n, E, 7): continue
        g7 += 1
        ok, col, dt = colour_sat(n, E)
        if not ok:
            st = check_struct(n, E)
            uncol += 1
            open('lift_uncolourable_%s_%d_%d.edges' % (name, m, uncol), 'w').write(to_edgelist_text(n, E, 'lift %s Z_%d; struct: %s' % (name, m, st['raw'].replace(chr(10), ' | '))))
    summary.append((name, m, n0 * m, tried, g7, uncol))
    print('%-8s Z_%-3d n=%-4d voltage samples=%-6d girth>=7 lifts=%-3d uncolourable=%d' % (name, m, n0 * m, tried, g7, uncol), flush=True)
json.dump(summary, open('lifts_summary.json', 'w'))
print('total %.1fs' % (time.time() - t0))

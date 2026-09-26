import time, json, sys
from snarklib import *
from kmns import *
Q = build_Q(); n, E, W, par = Q
deg = [0] * n
for a, b in E: deg[a] += 1; deg[b] += 1
print('Q: n=%d m=%d slots=%d deg-hist=%s params=%s' % (n, len(E), len(W), {d: deg.count(d) for d in set(deg)}, par))
okf, dtf = flow_sat(n, E, 'glucose4'); print('Q has NZ Z2^2-flow (glucose4):', okf, '%.2fs' % dtf)
okf2, dtf2 = flow_sat(n, E, 'cadical195'); print('Q has NZ Z2^2-flow (cadical195):', okf2, '%.2fs' % dtf2)
pm = pole_mcgee()
G = expand(Q, {s: pm for s in W}, {s: [0, 1, 2, 3, 4] for s in W})
gn, gE = G
st = check_struct(gn, gE); print('all-McGee expansion:', st['raw'].replace('\n', ' | '), st['secs'], 's')
print('python girth:', girth_py(gn, gE))
ok, col, dt = colour_sat(gn, gE, 'cadical195'); print('3-edge-colourable (cadical195):', ok, '%.2fs' % dt)
open('kmns_mcgee_506.edges', 'w').write(to_edgelist_text(gn, gE, 'T2-N05 pilot: KMNS/Kochol-type superposition, all 20 slots = McGee minus a 2-path; n=%d' % gn))
write_dimacs(colour_cnf(gn, gE), '/tmp/claude-0/-home-user-Agentic-maths/47c967c1-85b1-5b9c-9c0d-c04b1d770cc1/scratchpad/n05/kmns506.cnf')
json.dump({'n': n, 'E': E, 'W': W, 'params': [list(map(list, x)) if isinstance(x, tuple) and isinstance(x[0], tuple) else x for x in par.values()]}, open('kmns_Q.json', 'w'))

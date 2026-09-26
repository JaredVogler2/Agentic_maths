"""Validation of the T2-N05 checker on known graphs (girth, cyclic connectivity, colourability)."""
from snarklib import *
cases = [('Petersen', petersen()), ('flower J5', flower(5)), ('flower J7', flower(7)), ('flower J9', flower(9)),
         ('McGee (3,7)-cage', mcgee()), ('Coxeter', coxeter())]
# trivial girth>=7 uncolourable graph with 3-cuts: Petersen, decycling set {0,2,6}? find one, inflate by McGee-minus-vertex
def inflate_vertices(base, S, pole_graph):
    n0, E0 = base; pn, pE = pole_graph
    # pole = pole_graph minus vertex 0; dangling ends at the 3 neighbours of 0
    nb = [v for e in pE for v in e if 0 in e and v != 0]
    idx = {}; n = 0
    for v in range(n0):
        if v not in S: idx[('b', v)] = n; n += 1
    E = []
    for s in S:
        for w in range(1, pn): idx[(s, w)] = n; n += 1
        E += [(idx[(s, a)], idx[(s, b)]) for a, b in pE if a != 0 and b != 0]
    used = {s: 0 for s in S}
    for u, v in E0:
        ends = []
        for x in (u, v):
            if x in S: ends.append(idx[(x, nb[used[x]])]); used[x] += 1
            else: ends.append(idx[('b', x)])
        E.append(tuple(ends))
    return n, sorted(tuple(sorted(e)) for e in E)
n0, E0 = petersen()
import networkx as nx
for S in itertools.combinations(range(10), 3):
    G = nx.Graph(E0); G.remove_nodes_from(S)
    if all(not G0 for G0 in [0]) and nx.is_forest(G) and all(not (a in S and b in S) for a, b in E0):
        break
print('decycling independent set of Petersen used:', S)
cases.append(('Petersen with decycling set inflated by McGee-minus-vertex (trivial, has 3-cuts)', inflate_vertices(petersen(), set(S), mcgee())))
for name, (n, E) in cases:
    st = check_struct(n, E, five=(len(E) <= 120))
    ok, col, dt = colour_sat(n, E)
    okf, dtf = flow_sat(n, E)
    print('%-80s n=%3d girth=%s(py %d) cubic=%s cyc4=%s cyc5=%s | 3-col SAT(cadical195)=%s %.3fs | NZ Z2^2-flow SAT(glucose4)=%s %.3fs'
          % (name, n, st.get('girth'), girth_py(n, E), st.get('cubic'), st.get('cyc4'), st.get('cyc5', '-'), ok, dt, okf, dtf))

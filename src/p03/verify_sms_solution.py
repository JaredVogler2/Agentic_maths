"""Independent check of an SMS Earth-Moon solution line.

Input: the directed edge list printed by smsd, e.g. [(0,6),(1,0),...].
Convention: an edge present in both directions is in layer 1; present only from higher to lower in layer 2.
Checks: layers partition the union's edges; both layers planar (networkx); chromatic number >= chi (exact SAT).
"""
import sys, ast, itertools
import networkx as nx
from pysat.solvers import Solver
from pysat.formula import IDPool


def decode(line):
    arcs = set(ast.literal_eval(line.strip()))
    n = 1 + max(max(a) for a in arcs)
    L1, L2 = set(), set()
    for (u, v) in arcs:
        if (v, u) in arcs:
            L1.add((min(u, v), max(u, v)))
        else:
            assert u > v, f'single arc {(u, v)} not from higher to lower vertex'
            L2.add((v, u))
    assert not (L1 & L2)
    return n, sorted(L1), sorted(L2)


def colourable(n, edges, k):
    pool = IDPool(); cl = []
    for v in range(n):
        cl.append([pool.id((v, c)) for c in range(k)])
    for u, v in edges:
        for c in range(k):
            cl.append([-pool.id((u, c)), -pool.id((v, c))])
    with Solver(name='cadical195', bootstrap_with=cl) as s:
        return s.solve()


if __name__ == '__main__':
    chi = int(sys.argv[1])
    for line in sys.stdin:
        if not line.startswith('['):
            continue
        n, L1, L2 = decode(line)
        E = L1 + L2
        ok1 = nx.check_planarity(nx.Graph(L1))[0]
        ok2 = nx.check_planarity(nx.Graph(L2))[0]
        col = colourable(n, E, chi - 1)
        G = nx.Graph(E)
        print(f'n={n} |L1|={len(L1)} |L2|={len(L2)} e={len(E)} planar1={ok1} planar2={ok2} '
              f'{chi-1}-colourable={col} => chi>={chi}: {not col}  maxclique={max(len(c) for c in nx.find_cliques(G))}')

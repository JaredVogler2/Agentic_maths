"""Re-check the fixed bases H used for the n = 19, alpha >= 3 leaves (research/P03_SMALL_ORDER_NOTES.md, section 3).

File format: "t m u1 v1 u2 v2 ...".  For each file, check that H has t vertices, m distinct edges and chi(H) = 9 (via
SAT: 8-colourable is UNSAT, 9-colourable is SAT), delta(H) >= 8, omega(H) <= 8, and e(H) in the admissible window
for t.  Also check pairwise non-isomorphism within each t (networkx), and the expected counts 1 / 4 / 10.
"""
import glob, itertools, os, sys
import networkx as nx
from pysat.solvers import Solver

WINDOW = {11: (50, 55), 12: (56, 57), 15: (68, 69)}
EXPECT = {11: 1, 12: 4, 15: 10}


def load(fn):
    tok = open(fn).read().split()
    t, m = int(tok[0]), int(tok[1])
    E = {(min(int(tok[2 + 2 * k]), int(tok[3 + 2 * k])), max(int(tok[2 + 2 * k]), int(tok[3 + 2 * k]))) for k in range(m)}
    assert len(E) == m, fn
    G = nx.Graph(); G.add_nodes_from(range(t)); G.add_edges_from(E)
    return t, G


def colourable(G, k):
    n = G.number_of_nodes(); v = lambda x, c: x * k + c + 1
    with Solver(name='cadical195') as S:
        for x in range(n):
            S.add_clause([v(x, c) for c in range(k)])
        for a, b in G.edges():
            for c in range(k):
                S.add_clause([-v(a, c), -v(b, c)])
        S.add_clause([v(0, 0)])
        return S.solve()


here = os.path.dirname(os.path.abspath(__file__))
by_t = {}
ok = True
for fn in sorted(glob.glob(os.path.join(here, 'base*_*.txt'))):
    t, G = load(fn)
    m = G.number_of_edges(); lo, hi = WINDOW[t]
    delta = min(d for _, d in G.degree()); omega = max(len(c) for c in nx.find_cliques(G))
    chi9 = colourable(G, 9) and not colourable(G, 8)
    good = G.number_of_nodes() == t and lo <= m <= hi and delta >= 8 and omega <= 8 and chi9
    ok &= good
    by_t.setdefault(t, []).append(G)
    print(f'{os.path.basename(fn)}: t={t} e={m} delta={delta} omega={omega} chi=9:{chi9} {"OK" if good else "FAIL"}')
for t, Gs in sorted(by_t.items()):
    noniso = all(not nx.is_isomorphic(a, b) for a, b in itertools.combinations(Gs, 2))
    cnt = len(Gs) == EXPECT[t]
    ok &= noniso and cnt
    print(f't={t}: {len(Gs)} bases (expected {EXPECT[t]}), pairwise non-isomorphic: {noniso}')
print('ALL OK' if ok else 'FAILURES')
sys.exit(0 if ok else 1)

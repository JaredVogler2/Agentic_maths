"""Prototype: Schnyder 3-order SAT encoding of planarity, validated against networkx.

G planar  <=>  exist 3 linear orders <_0,<_1,<_2 on V such that for every edge {u,v}
and every w not in {u,v} some order has u <_i w and v <_i w   (Schnyder 1989).
"""
import itertools, random, sys
import networkx as nx
from pysat.solvers import Solver
from pysat.formula import IDPool


class Enc:
    def __init__(self):
        self.pool = IDPool()
        self.clauses = []

    def var(self, *key):
        return self.pool.id(key)

    def add(self, cl):
        self.clauses.append(list(cl))


def add_orders(enc, V, tag):
    """3 linear orders on V; returns before(i,u,v) literal function."""
    V = list(V)
    idx = {v: k for k, v in enumerate(V)}

    def before(i, u, v):
        if idx[u] < idx[v]:
            return enc.var(tag, 'p', i, u, v)
        return -enc.var(tag, 'p', i, v, u)

    for i in range(3):
        for u, v, w in itertools.permutations(V, 3):
            enc.add([-before(i, u, v), -before(i, v, w), before(i, u, w)])
    return before


def add_planar_layer(enc, V, edge_lit, tag):
    """edge_lit(u,v) -> literal (or True/False) meaning edge uv is in this layer."""
    before = add_orders(enc, V, tag)
    for u, v in itertools.combinations(V, 2):
        e = edge_lit(u, v)
        if e is False:
            continue
        for w in V:
            if w == u or w == v:
                continue
            aux = []
            for i in range(3):
                a = enc.var(tag, 'a', i, u, v, w)
                enc.add([-a, before(i, u, w)])
                enc.add([-a, before(i, v, w)])
                aux.append(a)
            if e is True:
                enc.add(aux)
            else:
                enc.add([-e] + aux)


def planar_sat(G):
    enc = Enc()
    V = list(G.nodes())
    E = set(frozenset(e) for e in G.edges())
    add_planar_layer(enc, V, lambda u, v: True if frozenset((u, v)) in E else False, 'L')
    with Solver(name='cadical195', bootstrap_with=enc.clauses) as s:
        return s.solve()


if __name__ == '__main__':
    from networkx.generators.atlas import graph_atlas_g
    bad = 0
    cnt = 0
    for G in graph_atlas_g():
        if G.number_of_nodes() < 3:
            continue
        cnt += 1
        a = planar_sat(G)
        b = nx.check_planarity(G)[0]
        if a != b:
            bad += 1
            print('MISMATCH', G.number_of_nodes(), list(G.edges()), a, b)
    print('atlas graphs', cnt, 'mismatches', bad)
    rnd = random.Random(12345)
    bad2 = 0
    for t in range(400):
        n = rnd.randint(8, 13)
        m = rnd.randint(int(1.5 * n), 3 * n - 3)
        G = nx.gnm_random_graph(n, m, seed=rnd.randint(0, 10**9))
        a = planar_sat(G)
        b = nx.check_planarity(G)[0]
        if a != b:
            bad2 += 1
            print('MISMATCH random', n, m, a, b)
    print('random graphs 400, mismatches', bad2)

#!/usr/bin/env python3
"""PS-L040 pilot: exact price of stability (PoS), price of anarchy, potential-optimal PoS/PoA of small undirected
Shapley (fair cost sharing) network design games, by exhaustive enumeration of all pure strategy profiles
(strategy = simple s_i-t_i path; Nash condition checked against every alternative simple path, exact rationals).
Exploratory pilot, not a result."""
import itertools
from fractions import Fraction
import networkx as nx


def ekey(u, v):
    return (u, v) if str(u) <= str(v) else (v, u)


def simple_paths(G, s, t):
    if s == t:
        return [frozenset()]
    return [frozenset(ekey(p[i], p[i + 1]) for i in range(len(p) - 1)) for p in nx.all_simple_paths(G, s, t)]


def H(j):
    return sum(Fraction(1, i) for i in range(1, j + 1))


def analyze(edges, players):
    """edges: dict {(u,v): Fraction cost}; players: list of (s_i, t_i). Returns a dict of exact quantities."""
    G = nx.Graph()
    w = {}
    for (u, v), c in edges.items():
        G.add_edge(u, v)
        w[ekey(u, v)] = Fraction(c)
    S = [simple_paths(G, s, t) for s, t in players]
    k = len(players)
    rows = []
    for prof in itertools.product(*S):
        cnt = {}
        for p in prof:
            for e in p:
                cnt[e] = cnt.get(e, 0) + 1
        cost = sum(w[e] for e in cnt)
        pot = sum(w[e] * H(cnt[e]) for e in cnt)
        pc = [sum(w[e] / cnt[e] for e in p) for p in prof]
        ne = True
        for i in range(k):
            for q in S[i]:
                dev = sum(w[e] / (cnt.get(e, 0) - (1 if e in prof[i] else 0) + 1) for e in q)
                if dev < pc[i]:
                    ne = False
                    break
            if not ne:
                break
        rows.append((prof, cost, pot, ne))
    opt = min(r[1] for r in rows)
    ne_rows = [r for r in rows if r[3]]
    minpot = min(r[2] for r in rows)
    potmin = [r for r in rows if r[2] == minpot]
    return {
        'n_profiles': len(rows), 'n_paths': [len(s) for s in S], 'opt': opt,
        'n_NE': len(ne_rows), 'best_NE': min(r[1] for r in ne_rows), 'worst_NE': max(r[1] for r in ne_rows),
        'PoS': min(r[1] for r in ne_rows) / opt, 'PoA': max(r[1] for r in ne_rows) / opt,
        'POPoS': min(r[1] for r in potmin) / opt, 'POPoA': max(r[1] for r in potmin) / opt,
        'NE_profiles': [sorted(sorted(map(str, e)) for e in r[0][0]) for r in ne_rows][:3],
        'rows': rows, 'weights': w, 'paths': S,
    }


def disser_fig2b():
    # Disser-Feldmann-Klimm-Mihalak, TCS 562 (2015), Fig. 2(b), read from the published figure (2026-09-27)
    T13 = 't1=t3'
    edges = {('s1', T13): 549, ('s1', 's2'): 113, (T13, 't2'): 318, (T13, 's3'): 664,
             ('s2', 't2'): 556, ('t2', 's3'): 418, ('s2', 's3'): 277}
    players = [('s1', T13), ('s2', 't2'), ('s3', T13)]
    return edges, players


def disser_fig2a(eps):
    T13, S12 = 't1=t3', 's1=s2'
    edges = {(T13, 't2'): 209 + eps, (T13, S12): 396, (S12, 't2'): 374, (T13, 's3'): 374,
             ('t2', 's3'): 282 + eps, (S12, 's3'): 209 + eps}
    players = [(S12, T13), (S12, 't2'), ('s3', T13)]
    return edges, players


def triangle_two_players(delta):
    # our own 2-player family (derived in the deep dive): PoS = 2 / (3/2 + delta) -> 4/3 as delta -> 0+
    edges = {('u', 'v'): 1, ('u', 'w'): 1, ('v', 'w'): Fraction(1, 2) + delta}
    players = [('u', 'v'), ('u', 'w')]
    return edges, players


if __name__ == '__main__':
    import time
    t0 = time.time()
    e, p = disser_fig2b()
    r = analyze(e, p)
    print('Fig.2(b): paths per player', r['n_paths'], 'profiles', r['n_profiles'], 'OPT', r['opt'], '#NE', r['n_NE'],
          'best NE', r['best_NE'], 'PoS', r['PoS'], '=', float(r['PoS']), 'PoA', r['PoA'], 'POPoS', r['POPoS'])
    print('   NE profile(s):', r['NE_profiles'])
    for eps in [Fraction(1, 100), Fraction(1, 10000)]:
        e, p = disser_fig2a(eps)
        r = analyze(e, p)
        print(f'Fig.2(a) eps={eps}: OPT', r['opt'], 'PoS', r['PoS'], 'POPoS', r['POPoS'], '=', float(r['POPoS']),
              ' (286/175 =', float(Fraction(286, 175)), ')', 'POPoA', r['POPoA'])
    for d in [Fraction(1, 10), Fraction(1, 1000)]:
        e, p = triangle_two_players(d)
        r = analyze(e, p)
        print(f'2-player triangle delta={d}: OPT', r['opt'], 'PoS', r['PoS'], '=', float(r['PoS']), '#NE', r['n_NE'])
    e, p = triangle_two_players(Fraction(0))
    r = analyze(e, p)
    print('2-player triangle delta=0: PoS', r['PoS'], '(tie makes OPT an equilibrium; 4/3 is only a supremum)')
    print(f'{time.time()-t0:.2f}s')

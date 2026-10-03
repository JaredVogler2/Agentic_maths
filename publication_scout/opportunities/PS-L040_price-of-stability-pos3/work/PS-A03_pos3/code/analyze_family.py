#!/usr/bin/env python3
"""Mechanism of an exact family (PS-A03, task 5): at the limit costs x0 (delta = 0, exact rationals) list
  * the edges of N (target equilibrium), of O (optimum) and the remaining edges;
  * the tight Nash constraints of N (alternative paths that cost N's player exactly her current share);
  * for every profile cheaper than N (at small delta > 0): its cost and the deviation of largest gain at x0, and
    whether that gain is 0 at x0 (i.e. the profile is destabilised only through the margin delta).
Usage: python3 analyze_family.py <family.json> [names s1,T,s2,t2,s3 for vertices 0..4]"""
import sys
import json
import itertools
from fractions import Fraction as F


def main():
    Fm = json.load(open(sys.argv[1]))
    names = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    E = [tuple(e) for e in Fm['edges']]
    nm = (lambda v: names[v]) if names else (lambda v: f'v{v}')
    en = lambda e: f'{nm(e[0])}-{nm(e[1])}'
    x0 = [F(v) for v in Fm['x0']]
    x1 = [F(v) for v in Fm['x1']]
    pairs = [tuple(p) for p in Fm['pairs']]
    import networkx as nx
    G = nx.Graph()
    G.add_edges_from(E)
    eid = {tuple(sorted(e)): i for i, e in enumerate(E)}
    paths = [[frozenset(eid[tuple(sorted((p[j], p[j + 1])))] for j in range(len(p) - 1))
              for p in nx.all_simple_paths(G, s, t)] for s, t in pairs]
    Nset = [frozenset(eid[tuple(sorted(e))] for e in P) for P in Fm['N_paths']]
    N = tuple(paths[i].index(Nset[i]) for i in range(3))
    Oedges = {eid[tuple(sorted(e))] for e in Fm['O_edges']}
    den = 1
    for v in x0:
        den = den * v.denominator // __import__('math').gcd(den, v.denominator)
    print(f"limit value v0 = {Fm['v0']} = {float(F(Fm['v0'])):.10f};  slope v1 = {Fm['v1']}")
    print(f'limit costs x0 (times {den}):')
    for i, e in enumerate(E):
        role = 'N' if any(i in s for s in Nset) else ('O' if i in Oedges else '-')
        print(f'   {en(e):10s} {str(x0[i] * den):>8s}   role {role}')

    def cost(U, x):
        return sum(x[e] for e in U)

    def gains(prof, x):
        load = [0] * len(E)
        for i in range(3):
            for e in paths[i][prof[i]]:
                load[e] += 1
        out = []
        for i in range(3):
            own = sum(x[e] / load[e] for e in paths[i][prof[i]])
            for q, Q in enumerate(paths[i]):
                if q != prof[i]:
                    dev = sum(x[e] / (load[e] - (1 if e in paths[i][prof[i]] else 0) + 1) for e in Q)
                    out.append((own - dev, i, q))
        return out
    print('tight Nash constraints of N at x0 (deviation cost = current share):')
    for g, i, q in gains(N, x0):
        if g == 0:
            print(f'   player {i + 1}: {"-".join(en(E[e]) for e in sorted(paths[i][q]))}')
    UN = set().union(*[paths[i][N[i]] for i in range(3)])
    cN0, cN1 = cost(UN, x0), cost(UN, x1)
    rows = []
    for prof in itertools.product(*[range(len(p)) for p in paths]):
        U = set().union(*[paths[i][prof[i]] for i in range(3)])
        c0, c1 = cost(U, x0), cost(U, x1)
        if (c0, c1) < (cN0, cN1) and U != UN:
            best = max(gains(prof, x0))
            rows.append((c0, prof, best))
    rows.sort()
    n_tight = sum(1 for r in rows if r[2][0] == 0)
    print(f'{len(rows)} profiles cheaper than N; {n_tight} of them are destabilised only through the margin '
          f'(largest gain exactly 0 at x0):')
    for c0, prof, (g, i, q) in rows:
        tag = 'TIGHT' if g == 0 else f'gain {float(g):.4f}'
        pp = ' | '.join('-'.join(en(E[e]) for e in sorted(paths[j][prof[j]])) for j in range(3))
        print(f'   cost {float(c0):.4f}  [{pp}]  best deviation: player {i + 1} -> '
              f'{"-".join(en(E[e]) for e in sorted(paths[i][q]))}  ({tag})')


if __name__ == '__main__':
    main()

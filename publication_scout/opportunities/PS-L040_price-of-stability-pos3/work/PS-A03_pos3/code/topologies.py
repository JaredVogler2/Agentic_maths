#!/usr/bin/env python3
"""Enumerate (graph, 3-player terminal assignment) pairs for the PS-A03 systematic search.

* Graphs: all connected graphs of networkx.graph_atlas_g() with n vertices (atlas index recorded).
* Terminal assignments: multisets of 3 unordered pairs {s_i, t_i} of distinct vertices (pairs may share vertices and a
  pair may be repeated), up to graph automorphism (players are interchangeable, pairs are unordered: the game is
  undirected and the PoS does not depend on player labels).
* Reductions (each one maps the instance to an equivalent game on a graph that is enumerated anyway):
  R1  every edge lies on some simple s_i-t_i path (otherwise delete it: same strategy sets, same PoS);
  R2  no non-terminal vertex of degree 2 with non-adjacent neighbours (series reduction to n-1 vertices, costs add);
  R0  at least one player has >= 2 simple paths (otherwise PoS = 1).
  Non-terminal vertices of degree 2 with adjacent neighbours are kept: they encode parallel edges.
Usage: python3 topologies.py <n_min> <n_max>   -> prints counts; writes ../results/instances_n<n>.csv"""
import sys
import os
import csv
import itertools
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')


def simple_paths_edges(G, s, t):
    out = []
    for p in nx.all_simple_paths(G, s, t):
        out.append(frozenset(tuple(sorted((p[j], p[j + 1]))) for j in range(len(p) - 1)))
    return out


def automorphisms(G):
    return [tuple(m[v] for v in range(G.number_of_nodes())) for m in GraphMatcher(G, G).isomorphisms_iter()]


def canon_terms(T, autos):
    best = None
    for s in autos:
        img = tuple(sorted(tuple(sorted((s[a], s[b]))) for a, b in T))
        if best is None or img < best:
            best = img
    return best


def reduced(G, T, paths):
    used = set()
    for P in paths:
        for p in P:
            used |= p
    if len(used) != G.number_of_edges():
        return False, 'R1'
    terms = {x for pr in T for x in pr}
    for v in G.nodes():
        if v in terms:
            continue
        if G.degree(v) == 2:
            a, b = list(G.neighbors(v))
            if not G.has_edge(a, b):
                return False, 'R2'
    if all(len(P) == 1 for P in paths):
        return False, 'R0'
    return True, ''


def enumerate_instances(n):
    atlas = nx.graph_atlas_g()
    out = []
    stats = {'graphs': 0, 'assign': 0, 'R0': 0, 'R1': 0, 'R2': 0, 'kept': 0}
    for gi, G in enumerate(atlas):
        if G.number_of_nodes() != n or not nx.is_connected(G):
            continue
        stats['graphs'] += 1
        autos = automorphisms(G)
        pairs = list(itertools.combinations(range(n), 2))
        seen = set()
        pcache = {}
        for T in itertools.combinations_with_replacement(pairs, 3):
            c = canon_terms(T, autos)
            if c in seen:
                continue
            seen.add(c)
            stats['assign'] += 1
            paths = []
            for pr in c:
                if pr not in pcache:
                    pcache[pr] = simple_paths_edges(G, *pr)
                paths.append(pcache[pr])
            ok, why = reduced(G, c, paths)
            if not ok:
                stats[why] += 1
                continue
            stats['kept'] += 1
            npaths = [len(P) for P in paths]
            out.append({'atlas': gi, 'n': n, 'm': G.number_of_edges(),
                        'edges': ' '.join(f'{a}-{b}' for a, b in sorted(tuple(sorted(e)) for e in G.edges())),
                        'pairs': ' '.join(f'{a}-{b}' for a, b in c),
                        'npaths': ','.join(map(str, npaths)),
                        'profiles': npaths[0] * npaths[1] * npaths[2], 'aut': len(autos)})
    return out, stats


if __name__ == '__main__':
    n0, n1 = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs(RES, exist_ok=True)
    for n in range(n0, n1 + 1):
        inst, st = enumerate_instances(n)
        with open(os.path.join(RES, f'instances_n{n}.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(inst[0].keys()))
            w.writeheader()
            w.writerows(inst)
        prof = sorted(x['profiles'] for x in inst)
        print(f'n={n}: {st}; profiles min {prof[0]} median {prof[len(prof)//2]} max {prof[-1]} '
              f'total {sum(prof)}', flush=True)

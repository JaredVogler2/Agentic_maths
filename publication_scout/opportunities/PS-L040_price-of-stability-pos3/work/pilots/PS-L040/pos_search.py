#!/usr/bin/env python3
"""PS-L040 pilot: naive local search over edge costs for 3-player undirected Shapley games on a fixed small topology
(float evaluator, vectorised with numpy; every improvement is re-verified exactly with pos_exact.analyze).
Exploratory only. Usage: python3 pos_search.py <topology> <seconds> <seed>"""
import sys, time, itertools
import numpy as np
from fractions import Fraction
import networkx as nx
from pos_exact import analyze, simple_paths, ekey, disser_fig2b


def build(edges_list, players):
    G = nx.Graph(); G.add_edges_from(edges_list)
    E = [ekey(u, v) for u, v in edges_list]
    pos = {e: i for i, e in enumerate(E)}
    inc = []
    for s, t in players:
        P = simple_paths(G, s, t)
        M = np.zeros((len(P), len(E)))
        for a, p in enumerate(P):
            for e in p:
                M[a, pos[e]] = 1
        inc.append(M)
    grids = np.array(list(itertools.product(*[range(len(M)) for M in inc])))
    return E, inc, grids


def pos_float(w, inc, grids, tol=1e-9, margin=0.0):
    k = len(inc)
    U = [inc[i][grids[:, i]] for i in range(k)]            # N x m usage per player
    cnt = sum(U)
    cost = (cnt > 0) @ w
    safe = np.where(cnt > 0, cnt, 1)
    ne = np.ones(len(grids), dtype=bool)
    for i in range(k):
        own = (U[i] * (w / safe)).sum(axis=1)
        base = cnt - U[i]
        dev = (w / (base + 1)) @ inc[i].T                   # N x |S_i|
        ne &= own <= dev.min(axis=1) + tol * (1 + own) + margin   # margin > 0: near-equilibria count as equilibria (robust)
    opt = cost.min()
    return cost[ne].min() / opt


def search(edges_list, players, w0, seconds, seed, margin=0.0):
    rng = np.random.default_rng(seed)
    E, inc, grids = build(edges_list, players)
    w = np.array(w0, dtype=float); w /= w.sum()
    best = pos_float(w, inc, grids, margin=margin); bw = w.copy()
    t0 = time.time(); it = 0; step = 0.2
    while time.time() - t0 < seconds:
        it += 1
        cand = bw * np.exp(step * rng.standard_normal(len(bw)))
        cand /= cand.sum()
        v = pos_float(cand, inc, grids, margin=margin)
        if v > best + 1e-12:
            best, bw = v, cand
        if it % 2000 == 0:
            step = max(0.002, step * 0.7)
    return best, bw, E, it


if __name__ == '__main__':
    topo, seconds, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    e, players = disser_fig2b()
    if topo == 'fig2b-local':          # start from the published weights, small perturbations
        edges_list = list(e.keys()); w0 = [e[k] for k in edges_list]
    elif topo == 'fig2b-random':       # same topology, random start
        edges_list = list(e.keys()); w0 = np.random.default_rng(seed).uniform(0.1, 1, len(edges_list))
    elif topo == 'K5-random':          # complete graph on the same 5 terminal vertices, random start
        V = ['s1', 's2', 's3', 't2', 't1=t3']
        edges_list = list(itertools.combinations(V, 2)); w0 = np.random.default_rng(seed).uniform(0.1, 1, 10)
    else:
        raise SystemExit('unknown topology')
    best, bw, E, it = search(edges_list, players, w0, seconds, seed)
    print(f'{topo} seed={seed}: {it} evaluations, best float PoS = {best:.6f} (1769/1126 = {1769/1126:.6f})')
    # exact re-verification of the best weights (rounded to rationals with denominator <= 10^4)
    q = {E[i]: Fraction(float(bw[i] / bw.min())).limit_denominator(10000) for i in range(len(E))}
    r = analyze(q, players)
    print('   exact re-check of rounded weights: PoS =', r['PoS'], '=', float(r['PoS']), ' #NE', r['n_NE'])

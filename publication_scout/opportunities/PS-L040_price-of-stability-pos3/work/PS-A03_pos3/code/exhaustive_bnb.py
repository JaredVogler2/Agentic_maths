#!/usr/bin/env python3
"""Exhaustive pattern branch and bound on the complete graph K_n for one 3-player terminal structure (PS-A03,
strategy B).  Numerical (float LP) evidence, not a proof.

Why K_n suffices for all graphs on <= n vertices: an instance on a subgraph H of K_n keeps its equilibria, its optimum
and its PoS when the missing edges are added with cost UB = 6 * OPT (every profile using such an edge costs more than
the best NE, every deviation through it costs >= 2 * OPT >= any player's share, the optimum does not use it), and
the margins of the pattern LP are preserved.  So sup PoS over all graphs on <= n vertices with these terminals is at
most the sup over K_n (equality by the same argument in reverse is not needed).

For every pattern (N, O) -- N a profile (target best NE), O a minimal union mask (optimum), N's union != O -- up to
the symmetry group {(sigma, pi): vertex permutation sigma, player permutation pi with sigma(pair_i) = pair_pi(i)}, run
BnB (engine.py) with a fixed incumbent tau.  A pattern whose search is exhausted without a leaf has value <= tau (at
margin d, up to LP tolerances).  Patterns hitting the node/time limit are listed as not exhausted.
Usage: python3 exhaustive_bnb.py <n> "<s1-t1 s2-t2 s3-t3>" <tau> <out.jsonl> [node_limit] [time_limit]"""
import os
import sys
import json
import time
import itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import Game, BnB, polish  # noqa: E402


def symmetry_group(g):
    n = g.n
    pairs = [tuple(sorted(p)) for p in g.pairs]
    eidx = {e: i for i, e in enumerate(g.E)}
    pdict = [{int(mk): a for a, mk in enumerate(g.pmask[i])} for i in range(3)]
    udict = {int(u): j for j, u in enumerate(g.Uuniq)}
    group = []
    for sig in itertools.permutations(range(n)):
        if any(tuple(sorted((sig[a], sig[b]))) not in eidx for (a, b) in g.E):
            continue                       # sigma must be an automorphism of the graph
        img = [tuple(sorted((sig[a], sig[b]))) for a, b in pairs]
        for pi in itertools.permutations(range(3)):
            if all(img[i] == pairs[pi[i]] for i in range(3)):
                ep = [eidx[tuple(sorted((sig[a], sig[b])))] for (a, b) in g.E]

                def pm(mask, ep=ep):
                    out = 0
                    for e in range(g.m):
                        if mask >> e & 1:
                            out |= 1 << ep[e]
                    return out
                pmap = [np.array([pdict[pi[i]][pm(int(mk))] for mk in g.pmask[i]]) for i in range(3)]
                umap = np.array([udict[pm(int(u))] for u in g.Uuniq])
                group.append((pi, pmap, umap))
    return group


def canonical(g, group, N, O):
    a = g.unflat(N)
    S1, S2, S3 = g.S
    best = (N, O)
    for pi, pmap, umap in group:
        img = [0, 0, 0]
        for i in range(3):
            img[pi[i]] = int(pmap[i][a[i]])
        N2 = img[0] * S2 * S3 + img[1] * S3 + img[2]
        cand = (N2, int(umap[O]))
        if cand < best:
            return False
    return True


def main():
    n = int(sys.argv[1])
    pairs = [tuple(map(int, p.split('-'))) for p in sys.argv[2].split()]
    tau = float(sys.argv[3])
    out = sys.argv[4]
    node_limit = int(sys.argv[5]) if len(sys.argv) > 5 else 20000
    time_limit = float(sys.argv[6]) if len(sys.argv) > 6 else 60.0
    E = list(itertools.combinations(range(n), 2))
    t0 = time.time()
    g = Game(n, E, pairs)
    group = symmetry_group(g)
    done_N = -1
    if os.path.exists(out):
        for line in open(out):
            J = json.loads(line)
            if J.get('type') == 'progress':
                done_N = max(done_N, J['N_upto'])
    fo = open(out, 'a')
    fo.write(json.dumps({'type': 'start', 'n': n, 'pairs': sys.argv[2], 'tau': tau, 'nprof': g.nprof,
                         'minimal': len(g.minimal), 'group': len(group), 'node_limit': node_limit,
                         'time_limit': time_limit, 'setup_s': round(time.time() - t0, 2)}) + '\n')
    fo.flush()
    inc = tau
    stats = {'patterns': 0, 'root_pruned': 0, 'nodes': 0, 'not_exhausted': 0, 'leaves': 0}
    chunk_t = time.time()
    for N in range(done_N + 1, g.nprof):
        for O in g.minimal:
            O = int(O)
            if g.prof2U[N] == O or not canonical(g, group, N, O):
                continue
            stats['patterns'] += 1
            b = BnB(g, N, O, incumbent=tau, node_limit=node_limit, time_limit=time_limit)
            val, x = b.run()
            stats['nodes'] += b.nodes
            stats['root_pruned'] += (b.nodes == 1)
            if not b.exhausted:
                stats['not_exhausted'] += 1
                fo.write(json.dumps({'type': 'not_exhausted', 'N': N, 'O': O, 'nodes': b.nodes}) + '\n')
            if x is not None:
                stats['leaves'] += 1
                xp, vp = polish(g, x)
                rec = {'type': 'leaf', 'N': N, 'O': O, 'lp_value': val, 'polished': vp, 'x': list(map(float, xp))}
                fo.write(json.dumps(rec) + '\n')
                inc = max(inc, vp)
            fo.flush()
        if N % 64 == 63 or N == g.nprof - 1:
            fo.write(json.dumps({'type': 'progress', 'N_upto': N, 'elapsed_chunk_s': round(time.time() - chunk_t, 1),
                                 **stats, 'best_leaf': inc}) + '\n')
            fo.flush()
    fo.write(json.dumps({'type': 'done', **stats, 'best_leaf': inc, 'total_s': round(time.time() - t0, 1)}) + '\n')
    fo.flush()


if __name__ == '__main__':
    main()

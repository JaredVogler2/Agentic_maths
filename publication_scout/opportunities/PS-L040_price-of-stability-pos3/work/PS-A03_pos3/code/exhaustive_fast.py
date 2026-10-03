#!/usr/bin/env python3
"""Exhaustive pattern branch and bound on K_n (or any given graph) for one terminal structure -- fast version of
exhaustive_bnb.py (same logic; see its docstring for why K_n covers every graph on <= n vertices).
Root LPs are screened with a persistent HiGHS model per N (fastroot.py); only patterns whose root value exceeds tau get
the full branch and bound (engine.BnB).  Numerical (float LP) evidence, not a proof.
Usage: python3 exhaustive_fast.py <n> "<s1-t1 s2-t2 s3-t3>" <tau> <out.jsonl> [node_limit] [time_limit] [edges] [Nmode]
  edges (optional): "a-b c-d ..." or "K" (default: all pairs = K_n)
  Nmode (optional): all (default) | direct (N = every player on its own edge s_i t_i) | short2 (paths of <= 2 edges)"""
import os
import sys
import json
import time
import itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import Game, BnB, polish  # noqa: E402
from fastroot import FastRoot, FastBnB  # noqa: E402
from exhaustive_bnb import symmetry_group  # noqa: E402

D = float(os.environ.get('PS_MARGIN', '1e-5'))     # LP margin d (deviation / NE margins)


def main():
    n = int(sys.argv[1])
    pairs = [tuple(map(int, p.split('-'))) for p in sys.argv[2].split()]
    tau = float(sys.argv[3])
    out = sys.argv[4]
    node_limit = int(sys.argv[5]) if len(sys.argv) > 5 else 20000
    time_limit = float(sys.argv[6]) if len(sys.argv) > 6 else 60.0
    if len(sys.argv) > 7 and sys.argv[7] != 'K':
        E = [tuple(map(int, e.split('-'))) for e in sys.argv[7].split()]
    else:
        E = list(itertools.combinations(range(n), 2))
    nmode = sys.argv[8] if len(sys.argv) > 8 else 'all'
    t0 = time.time()
    g = Game(n, E, pairs)
    group = symmetry_group(g)
    S1, S2, S3 = g.S

    def image(N, el):
        pi, pmap, umap = el
        a = g.unflat(N)
        img = [0, 0, 0]
        for i in range(3):
            img[pi[i]] = int(pmap[i][a[i]])
        return img[0] * S2 * S3 + img[1] * S3 + img[2]

    done_N = -1
    if os.path.exists(out):
        for line in open(out):
            J = json.loads(line)
            if J.get('type') == 'progress':
                done_N = max(done_N, J['N_upto'])
    fo = open(out, 'a')
    fo.write(json.dumps({'type': 'start', 'n': n, 'pairs': sys.argv[2], 'm': g.m, 'tau': tau, 'nprof': g.nprof,
                         'minimal': len(g.minimal), 'group': len(group), 'node_limit': node_limit,
                         'time_limit': time_limit, 'Nmode': nmode, 'margin': D, 'setup_s': round(time.time() - t0, 2)}) + '\n')
    fo.flush()
    stats = {'N_canonical': 0, 'patterns': 0, 'root_pruned': 0, 'bnb_nodes': 0, 'not_exhausted': 0, 'leaves': 0}
    best = tau
    chunk_t = time.time()
    plen = [np.array([len(p) for p in g.plist[i]]) for i in range(3)]
    for N in range(done_N + 1, g.nprof):
        if nmode != 'all':
            a = g.unflat(N)
            lim = 1 if nmode == 'direct' else 2
            if any(plen[i][a[i]] > lim for i in range(3)):
                continue
        imgs = [(image(N, el), el) for el in group]
        if any(N2 < N for N2, _ in imgs):
            pass
        else:
            stab = [el for N2, el in imgs if N2 == N]
            stats['N_canonical'] += 1
            fr = FastRoot(g, N, dN=D)
            for O in g.minimal:
                O = int(O)
                if g.prof2U[N] == O:
                    continue
                if any(int(el[2][O]) < O for el in stab):
                    continue
                stats['patterns'] += 1
                b = FastBnB(fr, O, tau, d=D, node_limit=node_limit, time_limit=time_limit)
                val, xb = b.run()
                if b.nodes == 1 and xb is None:
                    stats['root_pruned'] += 1
                    continue
                v = None
                stats['bnb_nodes'] += b.nodes
                if not b.exhausted:
                    stats['not_exhausted'] += 1
                    fo.write(json.dumps({'type': 'not_exhausted', 'N': N, 'O': O, 'nodes': b.nodes,
                                         'root': v}) + '\n')
                if xb is not None:
                    stats['leaves'] += 1
                    xp, vp = polish(g, xb, D, D)
                    best = max(best, vp)
                    fo.write(json.dumps({'type': 'leaf', 'N': N, 'O': O, 'lp_value': val, 'polished': vp,
                                         'x': list(map(float, xp))}) + '\n')
                fo.flush()
        if N % 256 == 255 or N == g.nprof - 1:
            fo.write(json.dumps({'type': 'progress', 'N_upto': N, 'elapsed_chunk_s': round(time.time() - chunk_t, 1),
                                 **stats, 'best_leaf': best}) + '\n')
            fo.flush()
    fo.write(json.dumps({'type': 'done', **stats, 'best_leaf': best, 'total_s': round(time.time() - t0, 1)}) + '\n')
    fo.flush()


if __name__ == '__main__':
    main()

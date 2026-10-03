#!/usr/bin/env python3
"""Exhaustive pattern branch and bound (ALL target equilibria N, all optima O, up to the automorphisms of the
instance) over every (graph, terminal) instance with n vertices and at most m_max edges (PS-A03, strategy B).
In-process loop (no subprocess per instance).  tau: only patterns with value > tau are looked for.
Records per instance: canonical patterns, root-pruned, unresolved (node/time limit), leaves above tau.
Numerical (float LP, margin 1e-5) evidence, not a proof.
Usage: python3 exhaustive_all.py <n> <m_max> <tau> <out.jsonl> [node_limit] [time_limit] [shard] [nshards]"""
import os
import sys
import csv
import json
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import Game, polish  # noqa: E402
from fastroot import FastRoot, FastBnB  # noqa: E402
from exhaustive_bnb import symmetry_group  # noqa: E402


def run_instance(n, edges, pairs, tau, node_limit, time_limit):
    g = Game(n, edges, pairs)
    group = symmetry_group(g)
    S1, S2, S3 = g.S

    def image(N, el):
        pi, pmap, umap = el
        a = g.unflat(N)
        img = [0, 0, 0]
        for i in range(3):
            img[pi[i]] = int(pmap[i][a[i]])
        return img[0] * S2 * S3 + img[1] * S3 + img[2]
    rec = {'profiles': g.nprof, 'minimal': len(g.minimal), 'group': len(group), 'N_canonical': 0, 'patterns': 0,
           'root_pruned': 0, 'unresolved': 0, 'leaves': []}
    for N in range(g.nprof):
        imgs = [(image(N, el), el) for el in group]
        if any(N2 < N for N2, _ in imgs):
            continue
        stab = [el for N2, el in imgs if N2 == N]
        rec['N_canonical'] += 1
        fr = None
        for O in g.minimal:
            O = int(O)
            if g.prof2U[N] == O or any(int(el[2][O]) < O for el in stab):
                continue
            rec['patterns'] += 1
            if fr is None:
                fr = FastRoot(g, N)
            b = FastBnB(fr, O, tau, node_limit=node_limit, time_limit=time_limit)
            val, x = b.run()
            if b.nodes == 1 and x is None:
                rec['root_pruned'] += 1
                continue
            if not b.exhausted:
                rec['unresolved'] += 1
            if x is not None:
                xp, vp = polish(g, x)
                rec['leaves'].append({'N': N, 'O': O, 'value': vp, 'x': [float(t) for t in xp]})
    return rec


def main():
    n, mmax, tau, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    node_limit = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    time_limit = float(sys.argv[6]) if len(sys.argv) > 6 else 2.0
    shard = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    nsh = int(sys.argv[8]) if len(sys.argv) > 8 else 1
    src = os.environ.get('PS_CSV', os.path.join(HERE, '..', 'results', f'instances_n{n}.csv'))
    rows = list(csv.DictReader(open(src)))
    rows = [r for r in rows if int(r['m']) <= mmax and int(r['n']) == n]
    rows.sort(key=lambda r: int(r['profiles']))
    done = set()
    if os.path.exists(out):
        for line in open(out):
            J = json.loads(line)
            done.add((J['atlas'], J['pairs']))
    fo = open(out, 'a')
    for k, row in enumerate(rows):
        if k % nsh != shard or (int(row['atlas']), row['pairs']) in done:
            continue
        t0 = time.time()
        edges = [tuple(map(int, e.split('-'))) for e in row['edges'].split()]
        pairs = [tuple(map(int, p.split('-'))) for p in row['pairs'].split()]
        rec = run_instance(n, edges, pairs, tau, node_limit, time_limit)
        rec.update({'atlas': int(row['atlas']), 'pairs': row['pairs'], 'm': int(row['m']), 'edges': row['edges'],
                    'time': round(time.time() - t0, 3)})
        fo.write(json.dumps(rec) + '\n')
        fo.flush()


if __name__ == '__main__':
    main()

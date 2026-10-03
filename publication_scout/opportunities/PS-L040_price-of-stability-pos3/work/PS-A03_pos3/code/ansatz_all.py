#!/usr/bin/env python3
"""Shortest-hop ansatz over ALL (graph, terminal) instances with n vertices (PS-A03, strategy B, n = 6 coverage).
For every instance of ../results/instances_n<n>.csv: target equilibria N = every profile in which each player uses a
path with the minimum number of edges among her paths (her direct edge s_i t_i when it exists); for every such N and
every minimal union mask O: pattern branch and bound (fastroot.FastBnB) at incumbent tau with a node / time limit.
Records per instance: patterns, root-pruned, unresolved, leaves (value > tau).  Numerical evidence, not a proof.
Usage: python3 ansatz_all.py <n> <tau> <out.jsonl> [node_limit] [time_limit] [shard] [nshards]"""
import os
import sys
import csv
import json
import time
import itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import Game, polish  # noqa: E402
from fastroot import FastRoot, FastBnB  # noqa: E402


def main():
    n, tau, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    node_limit = int(sys.argv[4]) if len(sys.argv) > 4 else 500
    time_limit = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0
    shard = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    nsh = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'results', f'instances_n{n}.csv'))))
    done = set()
    if os.path.exists(out):
        for line in open(out):
            J = json.loads(line)
            done.add((J['atlas'], J['pairs']))
    fo = open(out, 'a')
    for k, row in enumerate(rows):
        if k % nsh != shard:
            continue
        key = (int(row['atlas']), row['pairs'])
        if key in done:
            continue
        t0 = time.time()
        edges = [tuple(map(int, e.split('-'))) for e in row['edges'].split()]
        pairs = [tuple(map(int, p.split('-'))) for p in row['pairs'].split()]
        g = Game(n, edges, pairs)
        short = []
        for i in range(3):
            L = np.array([len(p) for p in g.plist[i]])
            short.append(np.nonzero(L == L.min())[0])
        rec = {'atlas': key[0], 'pairs': key[1], 'profiles': g.nprof, 'N_count': 0, 'patterns': 0,
               'root_pruned': 0, 'unresolved': 0, 'leaves': []}
        for a in itertools.product(*short):
            N = int(a[0] * g.S[1] * g.S[2] + a[1] * g.S[2] + a[2])
            rec['N_count'] += 1
            fr = FastRoot(g, N)
            for O in g.minimal:
                O = int(O)
                if g.prof2U[N] == O:
                    continue
                rec['patterns'] += 1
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
        rec['time'] = round(time.time() - t0, 3)
        fo.write(json.dumps(rec) + '\n')
        fo.flush()


if __name__ == '__main__':
    main()

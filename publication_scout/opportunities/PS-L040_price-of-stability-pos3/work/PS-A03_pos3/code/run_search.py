#!/usr/bin/env python3
"""Systematic heuristic search over (graph, terminal assignment) instances (PS-A03, strategies A+B).
For every instance of ../results/instances_n<n>.csv in this shard: heuristic_search (random patterns, first-leaf DFS
over disjuncts above the incumbent, LP polish, hill climbing, polish), then integer rounding and exact certification
with check3.  One JSON line per instance is appended to the output file (resumable).
Usage: python3 run_search.py <n> <shard> <nshards> <seconds_per_instance> <out.jsonl> [max_profiles]"""
import os
import sys
import csv
import json
import time
import zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine import Game, heuristic_search  # noqa: E402
from certify import certify  # noqa: E402


def main():
    n, shard, nsh, secs, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    maxprof = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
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
        if key in done or int(row['profiles']) > maxprof:
            continue
        t0 = time.time()
        edges = [tuple(map(int, e.split('-'))) for e in row['edges'].split()]
        pairs = [tuple(map(int, p.split('-'))) for p in row['pairs'].split()]
        g = Game(n, edges, pairs)
        seed = zlib.crc32(f"{row['atlas']}:{row['pairs']}".encode())
        v, x, tries, leaves = heuristic_search(g, secs, seed, bnb_frac=float(os.environ.get('BNB_FRAC', '0.5')))
        rec = {'atlas': key[0], 'pairs': key[1], 'n': n, 'm': g.m, 'edges': row['edges'], 'npaths': row['npaths'],
               'profiles': g.nprof, 'float_pos': v, 'tries': tries, 'leaves': leaves, 'seed': seed}
        if x is not None and v > 1 + 1e-6:
            J, r = certify(g, x, v)
            rec.update({'exact_pos': J['PoS'], 'exact_float': float(r['PoS']), 'n_NE': r['n_NE'],
                        'scale': J['scale'], 'instance': J})
        else:
            rec.update({'exact_pos': None})
        rec['time'] = round(time.time() - t0, 3)
        fo.write(json.dumps(rec) + '\n')
        fo.flush()


if __name__ == '__main__':
    main()

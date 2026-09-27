#!/usr/bin/env python3
"""Second exact checker for the table instances: re-computes every certified instance of
results/certified_instances_n<n>.jsonl with the pilot checker C1 (pos_exact.analyze; networkx simple paths, every
deviation enumerated, Fractions) and compares with the check3 value stored by the search.
Writes results/table_certification_n<n>.csv.  Usage: python3 certify_table.py <n> [max_profiles]"""
import os
import sys
import csv
import json
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'DEEP_DIVES', 'pilots', 'PS-L040'))
sys.path.insert(0, PILOT)
from pos_exact import analyze  # noqa: E402
import networkx as nx  # noqa: E402

n = int(sys.argv[1])
maxp = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
shard = int(sys.argv[3]) if len(sys.argv) > 3 else 0
nsh = int(sys.argv[4]) if len(sys.argv) > 4 else 1
RES = os.path.join(HERE, '..', 'results')
rows = [json.loads(l) for l in open(os.path.join(RES, f'certified_instances_n{n}.jsonl'))]
rows = [r for k, r in enumerate(rows) if k % nsh == shard]
agree = disagree = skipped = 0
t0 = time.time()
suffix = '' if nsh == 1 else f'_shard{shard}of{nsh}'
with open(os.path.join(RES, f'table_certification_n{n}{suffix}.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['atlas', 'pairs', 'claimed_PoS_check3', 'C1_PoS', 'C1_nNE', 'agree'])
    for J in rows:
        edges = {tuple(k.split('|')): Fraction(v) for k, v in J['edges'].items()}
        players = [tuple(p) for p in J['players']]
        G = nx.Graph()
        G.add_edges_from(edges)
        npf = 1
        for s_, t_ in players:
            npf *= sum(1 for _ in nx.all_simple_paths(G, s_, t_))
        if npf > maxp:
            skipped += 1
            w.writerow([J['atlas'], J['pairs_code'], J['PoS'], 'skipped (profiles > %d)' % maxp, '', ''])
            continue
        r = analyze(edges, players)
        ok = r['PoS'] == Fraction(J['PoS'])
        agree += ok
        disagree += (not ok)
        w.writerow([J['atlas'], J['pairs_code'], J['PoS'], str(r['PoS']), r['n_NE'], ok])
print(f'n={n} shard {shard}/{nsh}: {agree} agree, {disagree} disagree, {skipped} skipped; {time.time() - t0:.1f}s')
sys.exit(1 if disagree else 0)

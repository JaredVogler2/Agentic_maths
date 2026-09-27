#!/usr/bin/env python3
"""Build the result tables of the systematic search (PS-A03) from the JSONL logs:
  results/table_instances_n<n>.csv   one row per (graph, terminal assignment): heuristic value and certified exact PoS
  results/table_graphs.csv           one row per graph (atlas index): best certified PoS over its terminal assignments
  results/certified_instances_n<n>.jsonl  every certified instance (JSON per line; integer costs; exact PoS by check3)
  results/table_exhaustive.csv       summary of the exhaustive pattern branch-and-bound runs"""
import os
import csv
import json
import glob
from collections import Counter
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')


def structure(pairs):
    P = [tuple(sorted(map(int, p.split('-')))) for p in pairs.split()]
    deg = Counter(v for p in P for v in p)
    mult = Counter(P)
    if len(mult) == 1:
        return 'triple'
    if len(mult) == 2:
        (a, _), (b, _) = mult.most_common()
        return 'double+K2' if not set(a) & set(b) else 'doubleP3'
    nv = len(deg)
    if nv == 6:
        return '3K2'
    if nv == 5:
        return 'P3+K2'
    if nv == 3:
        return 'triangle'
    return 'star' if max(deg.values()) == 3 else 'P4'


def main():
    graphs = {}
    for n in (4, 5, 6):
        path = os.path.join(RES, f'search_n{n}.jsonl')
        if not os.path.exists(path):
            continue
        rows = [json.loads(l) for l in open(path)]
        with open(os.path.join(RES, f'table_instances_n{n}.csv'), 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['atlas', 'n', 'm', 'edges', 'pairs', 'structure', 'npaths', 'profiles', 'heuristic_float',
                        'certified_PoS', 'certified_float', 'n_NE', 'search_s'])
            for r in rows:
                w.writerow([r['atlas'], r['n'], r['m'], r['edges'], r['pairs'], structure(r['pairs']), r['npaths'],
                            r['profiles'], f"{r['float_pos']:.7f}", r.get('exact_pos') or '1',
                            f"{r.get('exact_float') or 1.0:.7f}", r.get('n_NE', ''), r['time']])
                key = r['atlas']
                v = Fraction(r['exact_pos']) if r.get('exact_pos') else Fraction(1)
                if key not in graphs or v > graphs[key][0]:
                    graphs[key] = (v, r['n'], r['m'], r['edges'], r['pairs'], structure(r['pairs']))
        with open(os.path.join(RES, f'certified_instances_n{n}.jsonl'), 'w') as f:
            for r in rows:
                if r.get('instance'):
                    J = dict(r['instance'])
                    J['atlas'] = r['atlas']
                    J['pairs_code'] = r['pairs']
                    f.write(json.dumps(J) + '\n')
        print(f'n={n}: {len(rows)} instances, {sum(1 for r in rows if r.get("exact_pos"))} certified > 1, '
              f'max certified {max((float(Fraction(r["exact_pos"])) for r in rows if r.get("exact_pos")), default=1):.7f}')
    # topologies where the exhaustive pattern B&B + exact family gave a larger certified value than the heuristic
    overrides = {48: 'pos3_dfkm_topology_delta1e-12.json', 50: 'pos3_K5minus2_8edges_delta1e-12.json'}
    method = {k: 'heuristic search (run_search.py)' for k in graphs}
    for k, fn in overrides.items():
        J = json.load(open(os.path.join(RES, '..', 'certificates', fn)))
        v = Fraction(J['PoS'])
        if k in graphs and v > graphs[k][0]:
            old = graphs[k]
            graphs[k] = (v, old[1], old[2], old[3], '(see certificate; P3+K2)', 'P3+K2')
            method[k] = f'exhaustive pattern B&B + exact family: certificates/{fn}'
    with open(os.path.join(RES, 'table_graphs.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['atlas', 'n', 'm', 'edges', 'best_certified_PoS', 'best_float', 'best_pairs', 'best_structure',
                    'method'])
        for k in sorted(graphs):
            v, n, m, e, p, s = graphs[k]
            w.writerow([k, n, m, e, str(v), f'{float(v):.7f}', p, s, method[k]])
    with open(os.path.join(RES, 'table_exhaustive.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['file', 'graph', 'pairs', 'Nmode', 'margin', 'tau', 'run', 'verdict', 'N_canonical', 'patterns',
                    'root_pruned', 'bnb_nodes', 'not_exhausted', 'leaves', 'best_leaf_value', 'node_limit',
                    'time_limit_s', 'total_s'])
        for path in sorted(glob.glob(os.path.join(RES, 'exhaustive_K5_*.jsonl')) +
                           glob.glob(os.path.join(RES, 'K6_direct_*.jsonl'))):
            L = [json.loads(l) for l in open(path)]
            st = [r for r in L if r['type'] == 'start']
            done = [r for r in L if r['type'] == 'done']
            prog = [r for r in L if r['type'] == 'progress']
            last = done[-1] if done else (prog[-1] if prog else {})
            s0 = st[0]
            w.writerow([os.path.basename(path), f"K{s0['n']}", s0['pairs'], s0.get('Nmode', 'all'),
                        s0.get('margin', 1e-5), s0['tau'], 'finished' if done else 'stopped early',
                        ('all patterns resolved' if done and last.get('not_exhausted') == 0 else
                         f"{last.get('not_exhausted', '?')} patterns unresolved at the node/time limit"
                         + ('' if done else '; run stopped')),
                        last.get('N_canonical', ''), last.get('patterns', ''), last.get('root_pruned', ''),
                        last.get('bnb_nodes', ''), last.get('not_exhausted', ''), last.get('leaves', ''),
                        last.get('best_leaf', ''), s0['node_limit'], s0['time_limit'], last.get('total_s', '')])


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""PS-L040 pilot: local search from the published Fig. 2(b) weights, then an integer-weight instance verified exactly.
Usage: python3 pos_refine.py <seconds> <seed> <scale>"""
import sys, json
import numpy as np
from fractions import Fraction
from pos_exact import analyze, disser_fig2b
from pos_search import search

seconds, seed, scale = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
margin = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
e, players = disser_fig2b()
edges_list = list(e.keys())
best, bw, E, it = search(edges_list, players, [e[k] for k in edges_list], seconds, seed, margin)
print(f'float search: {it} evaluations, best PoS {best:.7f}')
wi = {E[i]: max(1, int(round(bw[i] / bw.sum() * scale))) for i in range(len(E))}
r = analyze(wi, players)
print('integer instance (edge: cost):', {f'{u}-{v}': c for (u, v), c in wi.items()})
print('exact: OPT', r['opt'], ' best NE', r['best_NE'], ' #NE', r['n_NE'], ' PoS =', r['PoS'], '=', float(r['PoS']),
      '  > 1769/1126 ?', r['PoS'] > Fraction(1769, 1126))
json.dump({'players': players, 'edges': {f'{u}|{v}': c for (u, v), c in wi.items()}, 'PoS': str(r['PoS']),
           'opt': str(r['opt']), 'best_NE': str(r['best_NE']), 'n_NE': r['n_NE']},
          open(f'instance_seed{seed}_scale{scale}_margin{margin}.json', 'w'), indent=1)

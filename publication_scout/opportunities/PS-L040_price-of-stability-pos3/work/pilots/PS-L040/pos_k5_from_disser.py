#!/usr/bin/env python3
"""PS-L040 pilot: embed the polished Fig. 2(b)-type instance in K5 (two extra edges s1-t2, s1-s3 start expensive),
hill-climb with a robustness margin, LP-polish, verify exactly. Usage: python3 pos_k5_from_disser.py <seconds> <seed>"""
import sys, json, itertools
import numpy as np
from fractions import Fraction
from pos_exact import analyze, ekey
from pos_search import search
from pos_lp_polish import polish

seconds, seed = float(sys.argv[1]), int(sys.argv[2])
J = json.load(open('instance_lp_polish_scale1000000.json'))
players = [tuple(p) for p in J['players']]
base = {ekey(*k.split('|')): v for k, v in J['edges'].items()}
V = ['s1', 's2', 's3', 't2', 't1=t3']
edges_list = [ekey(u, v) for u, v in itertools.combinations(V, 2)]
w0 = [base.get(e, 10 ** 6) for e in edges_list]
best, bw, E, it = search(edges_list, players, w0, seconds, seed, margin=1e-5)
print(f'K5 hill-climb: {it} evaluations, robust float PoS {best:.7f}')
Jk = {'players': players, 'edges': {f'{u}|{v}': float(bw[i]) for i, (u, v) in enumerate(E)}}
w, E2, _ = polish(Jk, 1e-5, rounds=4)
wi = {E2[i]: max(1, int(round(w[i] * 10 ** 6))) for i in range(len(E2))}
r = analyze(wi, players)
print('K5 integer instance:', {f'{u}-{v}': c for (u, v), c in wi.items()})
print('exact PoS =', r['PoS'], '=', float(r['PoS']), '#NE', r['n_NE'], 'profiles', r['n_profiles'])
json.dump({'players': players, 'edges': {f'{u}|{v}': c for (u, v), c in wi.items()}, 'PoS': str(r['PoS'])},
          open(f'instance_k5_seed{seed}.json', 'w'), indent=1)

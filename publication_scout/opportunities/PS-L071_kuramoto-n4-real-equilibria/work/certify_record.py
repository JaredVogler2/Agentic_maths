#!/usr/bin/env python3
"""Rationalise a screening record and certify its real count exactly. usage: certify_record.py JSONL [min_nreal] [denominator]"""
import sys, os, json
import sympy as sp, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'verification'))
import exact_count as ec
PAIRS = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
L = [json.loads(l) for l in open(sys.argv[1])]
mn = int(sys.argv[2]) if len(sys.argv) > 2 else 0
den = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
n = 0
for r in L:
    if r['nreal'] < mn: continue
    p = [sp.Rational(round(v * den), den) for v in r['p']]
    b = {pq: p[i] for i, pq in enumerate(PAIRS)}
    out = ec.certify(b, p[6:], verbose=False)
    out['screen_nreal'] = r['nreal']; out['mode'] = r['mode']
    print(json.dumps(out)); n += 1
print('objects checked', n)

#!/usr/bin/env python3
"""Shrink an interval certificate to the support closure of one top-colour interval (Lemma L2):
keep the top interval; for every kept interval of FF colour c and every j<c keep one neighbour of
colour j (preferring an already-kept one, else the shortest).  The output is re-checked by the checker,
so this script is untrusted.
usage: shrink_cert.py IN.json OUT.json"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../verification'))
from check_ff_certificate import first_fit
from fractions import Fraction
d = json.load(open(sys.argv[1])); iv = [tuple(x) for x in d['intervals']]
col = first_fit([(Fraction(a), Fraction(b)) for a, b in iv])
top = max(range(len(iv)), key=lambda i: col[i])
inter = lambda a, b: a[0] <= b[1] and b[0] <= a[1]
bycol = {}
for t in range(len(iv)):
    bycol.setdefault(col[t], []).append(t)
keep = {top}; todo = [top]
while todo:
    i = todo.pop()
    for j in range(1, col[i]):
        cands = [t for t in bycol[j] if inter(iv[t], iv[i])]
        if any(t in keep for t in cands):
            continue
        t = min(cands, key=lambda t: iv[t][1] - iv[t][0])
        keep.add(t); todo.append(t)
sel = sorted(keep, key=lambda t: (col[t], iv[t][0]))
pts = sorted(set(x for t in sel for x in iv[t])); rk = {p: i for i, p in enumerate(pts)}
out = [[rk[iv[t][0]], rk[iv[t][1]]] for t in sel]
json.dump(dict(d, intervals=out), open(sys.argv[2], 'w'))
print(f"kept {len(out)} of {len(iv)} intervals")

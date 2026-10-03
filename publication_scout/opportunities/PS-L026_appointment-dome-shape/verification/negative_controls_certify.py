"""Negative controls for the Krawczyk certifier (work/A3_certify/certify.py): with Newton refinement switched off,
a midpoint moved by 1e-6 (box radius 1e-40) must NOT certify; the unperturbed stored midpoint must certify.
Uses the first 20 V1 certificates."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'A3_certify'))
from certify import certify
rows = [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'A3_certify', 'cert_V1.jsonl'))][:20]
pos = neg = 0
for r in rows:
    inst = (r['n'], r['wW'], r['wI'], r['wO'], r['T'])
    x = [float(v) for v in r['x']]
    good = certify(inst, r['x'], newton_steps=8)
    y = list(x); y[0] += 1e-6
    bad = certify(inst, y, newton_steps=0)
    pos += good['verdict'] != 'NOT_CERTIFIED'
    neg += bad['verdict'] == 'NOT_CERTIFIED'
print('checked %d instances: %d positive controls certified, %d perturbed controls rejected' % (len(rows), pos, neg))
assert len(rows) == 20 and pos == 20 and neg == 20
print('ALL NEGATIVE CONTROLS PASSED')

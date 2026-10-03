#!/usr/bin/env python3
"""Negative controls / boundary tests for rt_packing.py (red team, PS-L075).
Each mutation of a committed certificate must be REJECTED (or, for the 'undilated' boundary test,
must show that the dilation is what separates the discs)."""
import json, sys, copy, os
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(__file__))
import rt_packing as R

CSV = sys.argv[1]
CERTS = sys.argv[2:]
cases = R.load_cases(CSV)


def scale(cert, f):
    c = copy.deepcopy(cert)
    c['u'] = [str(Fr(x) * f) for x in c['u']]; c['v'] = [str(Fr(x) * f) for x in c['v']]
    for d in c['discs']:
        d['x'] = str(Fr(d['x']) * f); d['y'] = str(Fr(d['y']) * f)
    return c


def mutations(cert):
    out = []
    out.append(('lattice shrunk by 1e-8', scale(cert, Fr(1) - Fr(1, 10**8))))
    out.append(('undilated (divide by 1+1e-9): contacts become ~0', scale(cert, 1 / (Fr(1) + Fr(1, 10**9)))))
    c = copy.deepcopy(cert); c['discs'][1]['x'] = str(Fr(c['discs'][1]['x']) + Fr(1, 10**5)); out.append(('disc 1 moved 1e-5 in x', c))
    c = copy.deepcopy(cert); c['discs'][1]['x'] = str(Fr(c['discs'][1]['x']) - Fr(1, 10**5)); out.append(('disc 1 moved -1e-5 in x', c))
    c = copy.deepcopy(cert)
    i = [k for k, d in enumerate(c['discs']) if d['radius'] == 's'][0]
    c['discs'][i]['radius'] = '1'; out.append(('an s-disc relabelled as unit disc', c))
    c = copy.deepcopy(cert); c['discs'].append(copy.deepcopy(c['discs'][0])); out.append(('duplicate disc', c))
    c = copy.deepcopy(cert); c['discs'] = []; out.append(('empty disc list', c))
    c = copy.deepcopy(cert); c['v'] = list(c['u']); out.append(('degenerate lattice', c))
    c = copy.deepcopy(cert); c['discs'][0]['radius'] = 'r'; out.append(('unknown label', c))
    return out


total = 0; rejected = 0
for p in CERTS:
    cert = json.load(open(p))
    for name, m in mutations(cert):
        total += 1
        try:
            res = R.check(m, cases)
            ok = res['ok']; why = res.get('reason', '')
        except Exception as e:
            ok = False; why = 'ERROR ' + str(e)[:80]
        rejected += (not ok)
        print('%-28s %-50s %s %s' % (os.path.basename(p), name, 'ACCEPTED' if ok else 'rejected', why[:90]))
# boundary: wrong-case pinning (use case 78 certificate with case 123's s)
c = json.load(open(CERTS[0])); c['case'] = 123
total += 1
try:
    res = R.check(c, cases); ok = res['ok']; why = res.get('reason', '')
except Exception as e:
    ok = False; why = 'ERROR ' + str(e)[:80]
rejected += (not ok)
print('%-28s %-50s %s %s' % ('case78 cert', 'claimed as case 123', 'ACCEPTED' if ok else 'rejected', why[:90]))
print('negative controls: %d mutated certificates, %d rejected' % (total, rejected))
if total == 0:
    sys.exit(1)

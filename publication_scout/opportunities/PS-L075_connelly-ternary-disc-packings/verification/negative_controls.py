#!/usr/bin/env python3
"""Negative controls for verify_packing.py: mutated certificates must be rejected (overlap / not denser / error)."""
import json, sys, os, copy
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(__file__))
import verify_packing as V

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = [os.path.join(HERE, '..', 'work', 'A2_b2_flow_certificates', 'certificates', f) for f in ('case78_r9-r2.json', 'case123_r2-1.json')]

def scaled(cert, f):
    c = copy.deepcopy(cert)
    sc = lambda z: str(Q(z) * f)
    c['u'] = [sc(z) for z in c['u']]; c['v'] = [sc(z) for z in c['v']]
    for d in c['discs']: d['x'] = sc(d['x']); d['y'] = sc(d['y'])
    return c

def run(c, tag):
    p = f'/tmp/l075_negctl_{tag}.json'; json.dump(c, open(p, 'w'))
    try:
        res = V.main(p)
    except AssertionError as e:
        print(f"  -> assertion: {e}"); res = False
    return res

n = 0; bad = 0
for path in CERTS:
    cert = json.load(open(path)); base = os.path.basename(path)
    muts = {
        'shrink_1e-6': scaled(cert, Q(1) - Q(1, 10**6)),            # overlaps at former contacts
        'dilate_2pct': scaled(cert, Q(102, 100)),                   # valid packing but ~4% less dense -> NOT_DENSER
    }
    m = copy.deepcopy(cert); m['discs'][3]['x'] = str(Q(m['discs'][3]['x']) + Q(1, 1000)); muts['move_disc3'] = m
    m = copy.deepcopy(cert)
    k = [i for i, d in enumerate(m['discs']) if d['radius'] == 's'][0]; m['discs'][k]['radius'] = '1'; muts['grow_s_to_1'] = m
    m = copy.deepcopy(cert); m['discs'] = []; muts['empty'] = m
    m = copy.deepcopy(cert); m['s_upper'] = str(Q(m['s_upper']) + Q(1, 10**3)); m['s_lower'] = str(Q(m['s_lower']) + Q(1, 10**3)); muts['wrong_s_bracket'] = m
    for tag, c in muts.items():
        n += 1
        print(f"{base} / {tag}:")
        if run(c, tag):
            bad += 1; print("  !! NOT REJECTED")
print(f"negative controls: {n} mutated certificates, {n-bad} rejected, {bad} accepted")
sys.exit(1 if bad or n == 0 else 0)

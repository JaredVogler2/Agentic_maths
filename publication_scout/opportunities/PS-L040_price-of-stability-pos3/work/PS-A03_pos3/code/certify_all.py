#!/usr/bin/env python3
"""Final exact certification of instance files by all three independent checkers (PS-A03):
  C1 pilot pos_exact.analyze (run only when the profile count is <= C1_MAX, it enumerates every deviation),
  C2 pilot verify_independent.py (subprocess),
  C3 verify/check3.py.
Each instance JSON must carry its claimed exact "PoS".  Prints one line per file and writes a summary JSON.
Usage: python3 certify_all.py <out_summary.json> <instance.json> [...]"""
import os
import re
import sys
import json
import time
import subprocess
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'DEEP_DIVES', 'pilots', 'PS-L040'))
sys.path.insert(0, os.path.join(HERE, '..', 'verify'))
sys.path.insert(0, PILOT)
import check3  # noqa: E402
from pos_exact import analyze  # noqa: E402

C1_MAX = 20000


def run(path):
    J = json.load(open(path))
    claim = Fraction(str(J['PoS']))
    out = {'file': os.path.relpath(path, os.path.join(HERE, '..')), 'claimed': str(claim)}
    t0 = time.time()
    r3 = check3.check(J, want_potential=False)
    out.update({'C3': str(r3['PoS']), 'C3_nNE': r3['n_NE'], 'profiles': r3['n_profiles'],
                'C3_s': round(time.time() - t0, 2)})
    t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(PILOT, 'verify_independent.py'), path],
                       capture_output=True, text=True, timeout=7200)
    m = re.search(r'PoS=(\S+)', p.stdout)
    nne = re.search(r'#NE=(\d+)', p.stdout)
    out.update({'C2': m.group(1) if m else 'ERROR:' + p.stderr[-200:], 'C2_nNE': int(nne.group(1)) if nne else None,
                'C2_s': round(time.time() - t0, 2)})
    if r3['n_profiles'] <= C1_MAX:
        t0 = time.time()
        edges = {tuple(k.split('|')): Fraction(str(v)) for k, v in J['edges'].items()}
        r1 = analyze(edges, [tuple(q) for q in J['players']])
        out.update({'C1': str(r1['PoS']), 'C1_nNE': r1['n_NE'], 'C1_s': round(time.time() - t0, 2)})
    else:
        out['C1'] = 'skipped (profiles > %d)' % C1_MAX
    vals = [out[k] for k in ('C1', 'C2', 'C3') if not str(out[k]).startswith(('skipped', 'ERROR'))]
    out['n_checkers'] = len(vals)
    out['all_agree_with_claim'] = all(Fraction(v) == claim for v in vals) and len(vals) >= 2
    return out


if __name__ == '__main__':
    res = []
    for path in sys.argv[2:]:
        o = run(path)
        res.append(o)
        print(json.dumps(o), flush=True)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    bad = [o for o in res if not o['all_agree_with_claim']]
    print(f'{len(res)} instances, {len(res) - len(bad)} certified by >= 2 checkers in agreement, {len(bad)} not')
    sys.exit(1 if bad else 0)

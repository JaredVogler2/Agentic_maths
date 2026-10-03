#!/usr/bin/env python3
"""PS-L055 cross-implementation checks (AI-written algorithmic cross-checks, not independent human verification).

  --c BIN        red_team/replication_2026-10-03/irdcs_check.c (compiled): an independent IRDCS checker in C that
                 knows nothing about Theorem M. It is fed the congruences of the object built by check_definition.py
                 (one "C m a" line per class) and must print "PASS n=45t classes=20t minmod=(23t+1)/2". Mutated inputs
                 (dropped class, duplicated modulus, shifted residue, wrong n) must FAIL.
  --generator PY results/P05/mps1_construction/explicit_k45.py (the project's original generator) writes
                 certificates; check_definition.py --certs re-checks each from the definitions and requires it to be
                 identical (as a set of congruences) to the object built independently from the statement.
  --tc T...      t values for the C checker;  --tg T...  t values for the generator comparison.
  --json OUT
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_definition as cd  # noqa: E402


def parse_args(argv):
    opts = {'c': None, 'generator': None, 'tc': [], 'tg': [], 'json': None}
    key = None
    for a in argv:
        if a.startswith('--'):
            key = a[2:]
            continue
        if key in ('tc', 'tg'):
            opts[key].append(int(a))
        else:
            opts[key] = a
    return opts


def run_c(binary, n, cong):
    data = '%d %d\n' % (n, len(cong)) + ''.join('C %d %d\n' % (m, a) for a, m in cong)
    p = subprocess.run([binary], input=data, capture_output=True, text=True)
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''
    return p.returncode, last


def main(argv):
    o = parse_args(argv)
    ev = {'crosscheck': 'crosscheck.py'}
    bad = []
    if o['c']:
        ok_t = []
        for t in o['tc']:
            n, objs = cd.build_object(t)
            cong = cd.to_congruences(objs)
            rc, last = run_c(o['c'], n, cong)
            want = 'PASS n=%d classes=%d minmod=%d' % (45 * t, 20 * t, (23 * t + 1) // 2)
            if rc != 0 or last != want:
                bad.append({'stage': 'C', 't': t, 'got': last, 'want': want})
            else:
                ok_t.append(t)
        # C negative controls at small t
        neg = []
        for t in (5, 7, 11, 13):
            n, objs = cd.build_object(t)
            cong = cd.to_congruences(objs)
            muts = {'drop class 0': cong[1:],
                    'duplicate modulus': [(cong[0][0], cong[1][1])] + cong[1:],
                    'shift residue': [((cong[2][0] % cong[2][1]) + 1, cong[2][1])] + cong[:2] + cong[3:],
                    'extra class': cong + [(1, 31 * t + (t - 1) // 2 + 1)]}
            for label, mut in muts.items():
                rc, last = run_c(o['c'], n, mut)
                neg.append({'t': t, 'label': label, 'got': last})
                if rc == 0 or not last.startswith('FAIL'):
                    bad.append({'stage': 'C-negative', 't': t, 'label': label, 'got': last})
            for nn in (n - 1, n + 1):
                rc, last = run_c(o['c'], nn, cong)
                neg.append({'t': t, 'label': 'n=%d' % nn, 'got': last})
                if rc == 0 or not last.startswith('FAIL'):
                    bad.append({'stage': 'C-negative', 't': t, 'label': 'n=%d' % nn, 'got': last})
        print('[C checker] %d objects PASS with n=45t, 20t classes, minmod=(23t+1)/2 (t in %d..%d); '
              '%d mutated inputs, all FAIL as required' % (len(ok_t), min(o['tc']), max(o['tc']), len(neg))
              if ok_t else '[C checker] zero objects passed')
        if not ok_t:
            bad.append({'stage': 'C', 'reason': 'zero objects checked'})
        ev['c_checker'] = {'objects_pass': len(ok_t), 't_values': ok_t, 'negative_controls': len(neg),
                           'negative_detail': neg}
    if o['generator']:
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, o['generator'], '--write', d] + [str(t) for t in o['tg']],
                               capture_output=True, text=True)
            if p.returncode != 0:
                bad.append({'stage': 'generator', 'stderr': p.stderr[-2000:]})
            files = sorted(os.path.join(d, f) for f in os.listdir(d))
            recs, fails = [], []
            for f in files:
                try:
                    recs.append(cd.check_cert(f))
                except cd.CheckFailure as e:
                    fails.append({'file': os.path.basename(f), 'reason': str(e)})
            if fails or sorted(r['t'] for r in recs) != sorted(o['tg']):
                bad.append({'stage': 'generator', 'fails': fails, 'checked': len(recs), 'expected': len(o['tg'])})
            print('[generator] %d certificates written by explicit_k45.py, each passes the definition-level check and '
                  'equals the independently built object; %d failures' % (len(recs), len(fails)))
            ev['generator'] = {'certificates_checked': len(recs), 't_values': [r['t'] for r in recs], 'failures': fails}
    ev['problems'] = bad
    if o['json']:
        with open(o['json'], 'w') as f:
            json.dump(ev, f, indent=1)
            f.write('\n')
    for b in bad[:10]:
        print('CROSSCHECK FAIL', b)
    if not (o['c'] or o['generator']):
        print('FAIL: nothing to cross-check')
        return 1
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

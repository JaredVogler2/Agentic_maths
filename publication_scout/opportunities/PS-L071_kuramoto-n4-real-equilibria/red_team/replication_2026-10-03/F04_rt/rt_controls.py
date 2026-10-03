#!/usr/bin/env python3
"""Controls / boundary / sensitivity tests for the F04 replication (uses rt_f04 and rt_numeric)."""
import json, os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_f04, rt_numeric

HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, 'f04_params.json')))

def write(name, b, P):
    fn = os.path.join(HERE, 'ctl_' + name + '.json')
    json.dump({'b': {k: str(v) for k, v in b.items()}, 'P': [str(p) for p in P]}, open(fn, 'w'))
    return fn

def frac(d):
    return {k: Fr(v) for k, v in d.items()}

cases = []
b0 = frac(base['b']); P0 = [Fr(p) for p in base['P']]
# C1 MNMH 2016 Table I (as transcribed by discovery agent; expected 16)
cases.append(('mnmh', {'14': Fr(403, 250), '24': Fr(-4649, 1000), '34': Fr(-684, 125), '12': Fr(-938, 125),
                        '13': Fr(201, 20), '23': Fr(-13571, 1000)}, [0, 0, 0], 'expect 16'))
# C2 F02 (expected 18)
f02 = json.load(open(os.path.join(HERE, '../../../findings/F02_certified-18-real-p0/certificate_params.json')))
cases.append(('f02', frac(f02['b']), [Fr(p) for p in f02['P']], 'expect 18'))
# C3 negative: F04 couplings, P scaled x100 (beyond any sync) -> expect 0 real
cases.append(('bigP', b0, [100 * p for p in P0], 'expect 0'))
# C4 uniform coupling b=1, small generic P: HHS max 10 -> expect <= 10
cases.append(('uniform', {k: Fr(1) for k in b0}, [Fr(1, 10), Fr(-3, 100), Fr(7, 100)], 'expect <=10'))
# C5 symmetry theta -> -theta: P -> -P must give same count (16)
cases.append(('negP', b0, [-p for p in P0], 'expect 16 (symmetry)'))
# C6 relabel nodes: permutation (1 2 3 4) -> (4 3 2 1); same count expected (16)
perm = {1: 4, 2: 3, 3: 2, 4: 1}
P4 = -sum(P0); Pall = P0 + [P4]
bp = {}
for k, v in b0.items():
    i, j = perm[int(k[0])], perm[int(k[1])]
    bp[f'{min(i,j)}{max(i,j)}'] = v
Pp = [None] * 4
for i in range(1, 5): Pp[perm[i] - 1] = Pall[i - 1]
cases.append(('relabel', bp, Pp[:3], 'expect 16 (relabel)'))
# C7 gauge sign flip: theta_1 -> theta_1 + pi flips b12,b13,b14 sign, same P -> expect 16
bs = dict(b0)
for k in ('12', '13', '14'): bs[k] = -bs[k]
cases.append(('signflip1', bs, P0, 'expect 16 (gauge)'))
# C8 sensitivity: perturb P and b by relative 1e-6, 1e-4, 1e-3
for eps in (Fr(1, 10**6), Fr(1, 10**4), Fr(1, 10**3)):
    for sgn in (1, -1):
        cases.append((f'pertP_{sgn}_{eps.denominator}', b0, [p * (1 + sgn * eps * (i + 1)) for i, p in enumerate(P0)], 'sensitivity'))
        cases.append((f'pertB_{sgn}_{eps.denominator}', {k: v * (1 + sgn * eps * (n + 1)) for n, (k, v) in enumerate(b0.items())}, P0, 'sensitivity'))

results = []
for name, b, P, exp in cases:
    fn = write(name, b, P)
    r = rt_f04.main(fn, 'ctl_' + name, refs=(4,), do_singular=(name in ('mnmh', 'f02', 'uniform')))
    nr, _, _ = rt_numeric.main(fn, 1500)
    results.append((name, exp, r['msolve_real_ref4'], nr['n_real_found'], nr['n_real_krawczyk_certified'], nr['total_found']))
print('\nname | expectation | msolve_real | numeric_real | krawczyk_cert | numeric_total')
for row in results:
    print(' | '.join(str(x) for x in row))

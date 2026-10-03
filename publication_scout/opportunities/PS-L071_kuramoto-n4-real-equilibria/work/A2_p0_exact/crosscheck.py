#!/usr/bin/env python3
"""Cross-check reduce.py (sextic + Heron admissibility) against verification/exact_count.py on random rational b."""
import sys, random, json
sys.path.insert(0, '../../verification')
import sympy as sp
import exact_count as ec
import reduce as rd
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20
cases = [('MNMH', rd.mnmh()), ('F02', rd.load('../../findings/F02_certified-18-real-p0/certificate_params.json'))]
for t in range(N):
    cases.append((f'rand{t}', {e: sp.Rational(rng.randint(-60, 60) or 7, rng.randint(1, 12)) for e in (12,13,14,23,24,34)}))
agree = 0
for name, b in cases:
    r = rd.count(b)
    bb = {(e//10, e%10): v for e, v in b.items()}
    ex = ec.certify(bb, [0, 0, 0], seed=3, verbose=False)
    ok = (ex['D'] == 20 and ex['squarefree'] and r['squarefree'] and r['deg'] == 6 and ex['n_real'] == r['total_real_equilibria'])
    agree += ok
    print(name, json.dumps(r), 'exact_count:', ex['D'], ex['squarefree'], ex['n_real'], 'AGREE' if ok else 'MISMATCH')
print(f'objects checked: {len(cases)} instances; agree: {agree}/{len(cases)}')

#!/usr/bin/env python3
"""Compare exact brute force (brute_force.py output) with the B&B driver (certify.py)."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../work/A1_exact_bnb'))
from certify import optimal, minimax, fmt
n = 0
for line in open(os.path.join(here, 'bruteforce_xcheck.jsonl')):
    b = json.loads(line)
    K, p0, p1, al, be, Nb, cap = b['K'], b['p0'], b['p1'], b['alpha'], b['beta'], b['Nb'], b['inccap']
    st, best, en, meta = optimal(K, p0, p1, al, be, Nb, cap, M=50)
    assert st == 'certified' and str(en) == b['optimal']['EN_exact'], (b, en)
    assert sorted(fmt(x[1]) for x in best) == sorted(b['optimal']['designs']), (best, b)
    st, best, en, meta, N = minimax(K, p0, p1, al, be, Nb, cap, M=50)
    assert st == 'certified' and N == b['minimax']['N'] and str(en) == b['minimax']['EN_exact']
    assert sorted(fmt(x[1]) for x in best) == sorted(b['minimax']['designs']), (best, b)
    n += 1
    print('agree', K, p0, p1, al, be, 'Nb', Nb, 'inccap', cap, 'enumerated', b['designs_enumerated'])
assert n == 6
print('ALL AGREE; instances checked:', n)

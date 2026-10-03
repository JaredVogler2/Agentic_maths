"""How often is each exceptional candidate admissible? (exact, random decreasing rational speeds)"""
import random
from fractions import Fraction as F
from exceptional import exceptional_orbits
random.seed(7)
cnt = {}; N = 0
for _ in range(1500):
    vals = set()
    while len(vals) < 3:
        vals.add(F(random.randint(1001, 200000), 1000) if random.random() < 0.7 else 1 + F(random.randint(1, 50), 10000))
    v = sorted(vals, reverse=True) + [F(1)]
    N += 1
    for name, val in exceptional_orbits(v).items():
        key = (name, bool(val and val[0])); cnt[key] = cnt.get(key, 0) + 1
print('speed vectors', N)
for k in sorted(cnt): print(' ', k, cnt[k])

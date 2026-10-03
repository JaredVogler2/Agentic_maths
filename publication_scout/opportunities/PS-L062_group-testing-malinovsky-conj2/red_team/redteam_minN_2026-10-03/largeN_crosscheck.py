"""Cross-check gscan at N = 8, 9, 10 against exact Python: OPT via verification/opt_multiset.py (multiset DP),
GPTA* via an exact value-sequence recursion over all distinct orders (front reading)."""
import sys, subprocess
sys.dont_write_bytecode = True
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
sys.path.insert(0, '../../verification'); import opt_multiset
cases = [(1000, [300]*5 + [375]*3), (1000, [300]*4 + [375]*4), (1000, [300]*5 + [375]*4), (1000, [330]*7 + [340]*3)]
out = subprocess.run(['nice', './gscan', '0'], input='\n'.join(f"{M} {len(k)} " + ' '.join(map(str, k)) for M, k in cases) + '\n',
                     capture_output=True, text=True, check=True).stdout.split('\n')
@lru_cache(maxsize=None)
def t(seq):
    if len(seq) == 0: return F(0)
    if len(seq) == 1: return F(1)
    x, y, rest = seq[0], seq[1], seq[2:]
    tu, ou = (x, y) if x <= y else (y, x)          # smaller p (larger q) tested
    return 2 - (1 - tu) * (1 - ou) + tu * t((ou,) + rest) + (1 - tu) * t(rest)
n = 0
for (M, ks), ln in zip(cases, out):
    tk = ln.split(); N = len(ks)
    o, g = F(int(tk[2+N]), M**N), F(int(tk[3+N]), M**N)
    p = [F(k, M) for k in ks]
    oc = opt_multiset.opt(p); gc = min(t(s) for s in set(permutations(p)))
    assert o == oc and g == gc, ks
    n += 1
    print(f"N={N} p={ks}/{M}: OPT {o} (C == Python multiset DP), GPTA* {g} (C == Python), gap {g - o}")
print(f"largeN cross-check: {n}/{len(cases)} instances agree exactly")

"""Test the empirical rule found at N=7: violation iff p_(4) < p_(5) (sorted ascending), and analogous candidate
rules at N=8 on the full grid data. Prints counts."""
import sys
from collections import Counter
for fn in sys.argv[1:]:
    c = Counter(); n = 0
    import gzip
    for ln in (gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn)):
        t = ln.split(); N = int(t[1]); ks = list(map(int, t[2:2+N])); gap = int(t[5+N]); n += 1
        if N == 7: key = ('p4<p5', ks[3] < ks[4])
        elif N == 8: key = ('p5<p6', ks[4] < ks[5])
        c[(key, gap > 0)] += 1
    assert n > 0
    print(fn, n, dict(c))

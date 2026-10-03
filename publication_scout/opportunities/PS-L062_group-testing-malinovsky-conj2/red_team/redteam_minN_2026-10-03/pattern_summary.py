"""Summarise a two-valued pattern scan: per (number of low units j) count instances and violations, extreme gaps."""
import sys
from fractions import Fraction as F
from collections import defaultdict
st = defaultdict(lambda: [0, 0, None, None])
for ln in sys.stdin:
    t = ln.split(); M, N = int(t[0]), int(t[1]); ks = list(map(int, t[2:2+N])); gap = int(t[5+N])
    lo = ks[0]; j = ks.count(lo); s = st[(N, j)]; s[0] += 1
    if gap > 0:
        s[1] += 1; g = F(gap, M**N)
        if s[2] is None or g > s[2][0]: s[2] = (g, ks[0], ks[-1], M)
        if s[3] is None or g < s[3][0]: s[3] = (g, ks[0], ks[-1], M)
assert st
for (N, j), (n, v, mx, mn) in sorted(st.items()):
    line = f"N={N} low-count j={j} (high-count {N-j}): instances {n}, violations {v}"
    if v: line += (f"; max gap {float(mx[0]):.6e} at (a,b)=({mx[1]},{mx[2]})/{mx[3]};"
                   f" min gap {float(mn[0]):.6e} at ({mn[1]},{mn[2]})/{mn[3]}")
    print(line)

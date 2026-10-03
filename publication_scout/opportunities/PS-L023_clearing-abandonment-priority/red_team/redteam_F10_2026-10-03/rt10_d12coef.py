"""D12 = V(serve 1, then 2 if any, then SP1) - V(serve 2, then SP1) is linear in (w1, w2): D12 = w1*d1 - w2*d2.
Check the sign of the w1-coefficient d1 (if d1 > 0, 'D12 >= 0 at r = max(c0,c1)' implies it for all larger r)."""
import random
from collections import Counter
from gmpy2 import mpq
from rt10_dp import solve, expect_after
from rt10_check import rand_rat
st = Counter(); rng = random.Random(5); N = 30
for s in range(60):
    a, b = rand_rat(rng), rand_rat(rng)
    if a == b: continue
    for (w1, w2, key) in ((mpq(1), mpq(0), 'd1'), (mpq(0), mpq(1), 'd2')):
        V, C1, C2 = solve(a, b, mpq(1), mpq(1), w1, w2, N, N, 'sp1')
        f = [[(w2 + C2[i][j-1]) if (i >= 1 and j >= 1) else V[i][j] for j in range(N+1)] for i in range(N+1)]
        E1f = expect_after(f, a, mpq(1), mpq(1), N, N)
        for n1 in range(1, N+1):
            for n2 in range(1, N+1):
                d = (w1 + E1f[n1-1][n2]) - (w2 + C2[n1][n2-1])
                if key == 'd1':
                    st[f'd1 states ({"a>b" if a > b else "a<b"})'] += 1
                    if d <= 0: st[f'd1 <= 0 ({"a>b" if a > b else "a<b"})'] += 1
for k in sorted(st): print(f'{k}: {st[k]}')

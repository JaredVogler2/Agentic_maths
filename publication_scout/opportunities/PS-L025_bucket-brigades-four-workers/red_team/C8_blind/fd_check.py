"""Exact finite-difference check (true map, not face formula) of the period-map linear part at v=(4,3,2,1)."""
from fractions import Fraction as F
from bbmap import reset_min, gaps
from exceptional import exceptional_orbits, d_to_x
v = [F(4), F(3), F(2), F(1)]
exc = exceptional_orbits(v)
for name, per in [('one-zero', 4), ('adjacent', 4), ('opposite', 2), ('fixed(empty)', 1)]:
    p = [F(0)] + list(exc[name][1][0]); d0 = gaps(p)
    free = [k for k in range(4) if d0[k] != 0]
    eps = F(1, 10**9)
    cols = []
    for f in free[:-1]:
        d = list(d0); d[f] += eps; d[free[-1]] -= eps
        x = d_to_x(d)
        for _ in range(per): x = reset_min(x, v)
        dd = gaps(x)
        cols.append([(dd[g] - d0[g]) / eps for g in free[:-1]])
    m = len(cols)
    A = [[cols[j][i] for j in range(m)] for i in range(m)]
    if m == 1: print(name, 'linear part', A[0][0])
    elif m == 2: print(name, 'trace', A[0][0]+A[1][1], 'det', A[0][0]*A[1][1]-A[0][1]*A[1][0])
    else:
        import itertools
        tr = sum(A[i][i] for i in range(3))
        det = (A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1]) - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0]) + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]))
        print(name, 'trace', tr, 'det', det, '(expected charpoly lam^3+2lam^2+3lam+4: trace -2, det -4)')

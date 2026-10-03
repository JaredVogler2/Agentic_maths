"""NC: with gamma1 != gamma2 the type-1 coefficient A = L(n1; mu1/g1, mu2/g1) still holds (it only involves
type-1 clearing and the thinning of type-1 jobs at rate g1), but the closed form of B (which uses that a waiting
type-2 job survives a type-1 clearing period T with prob e^{-T}) must fail."""
import random
from collections import Counter
from gmpy2 import mpq
from rt10_dp import solve, gain_table
from rt10_check import L, B_closed, rand_rat
st = Counter(); rng = random.Random(91); N = 8
for s in range(40):
    a, b = rand_rat(rng), rand_rat(rng)
    g2 = mpq(rng.choice([2, 3, 5]), rng.choice([3, 4, 7]))
    if g2 == 1: g2 = mpq(2)
    VA, A1, A2 = solve(a, b, mpq(1), g2, mpq(1), mpq(0), N, N, 'sp1')
    VB, B1, B2 = solve(a, b, mpq(1), g2, mpq(0), mpq(1), N, N, 'sp1')
    GA = gain_table(VA, A1, A2, mpq(1), mpq(0), N, N); GB = gain_table(VB, B1, B2, mpq(0), mpq(1), N, N)
    st['sets'] += 1
    if all(GA[m] == L(m[0], a, b) for m in GA): st['A = L(n1; mu1/g1, mu2/g1) holds for all states (gamma2 free)'] += 1
    if any(-GB[m] != B_closed(m[0], m[1], a, b) for m in GB if m[1] >= 2): st['B closed form broken for n2>=2 (expected)'] += 1
    if all(-GB[(n1, 1)] == B_closed(n1, 1, a, b) for n1 in range(1, N+1)): st['B closed form still exact at n2=1 (expected: single type-2 job survives w.p. E e^{-g2 T})?'] += 1
for k in sorted(st): print(f'{k}: {st[k]}')

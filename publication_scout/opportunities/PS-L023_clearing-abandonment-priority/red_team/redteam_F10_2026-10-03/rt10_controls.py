"""Negative controls + Theorem 1(b) spot check + sB limit (float strip). Own code only."""
import random, sys
from collections import Counter
from gmpy2 import mpq
from rt10_dp import solve, gain_table
from rt10_check import L, rand_rat

st = Counter(); rng = random.Random(77)
N = 25
for s in range(40):
    a, b = rand_rat(rng), rand_rat(rng)
    if a == b: continue
    g1 = mpq(1); g2 = mpq(rng.choice([2, 3, 5]), rng.choice([3, 4, 7]))  # gamma1 != gamma2
    for tag, (G1, G2, m1, m2) in {'gamma1!=gamma2': (g1, g2, a, b),
                                  'mutant in-service abandonment': (g1, g1, a+1, b+1)}.items():
        # mutant: job in service may abandon at rate gamma (service ends at rate mu+gamma), a and b in L kept as mu/gamma
        VA, A1, A2 = solve(m1, m2, G1, G2, mpq(1), mpq(0), N, N, 'sp1')
        GA = gain_table(VA, A1, A2, mpq(1), mpq(0), N, N)
        bad = any(GA[(n1, n2)] != L(n1, a, b) for (n1, n2) in GA)
        st[f'NC {tag}: sets'] += 1
        if bad: st[f'NC {tag}: A=L(n1) broken (expected)'] += 1
    # C1 violated by 30%, C2 true (needs c0 > c1, i.e. a < b): expect a negative G (strict suboptimality) in box 40
    if a < b:
        c0, c1 = b/a, (b+1)/(a+1); r = max(c1, c0*mpq(7, 10))
        if r < c1: r = c1
        VA, A1, A2 = solve(a, b, mpq(1), mpq(1), mpq(1), mpq(0), 40, 40, 'sp1')
        VB, B1, B2 = solve(a, b, mpq(1), mpq(1), mpq(0), mpq(1), 40, 40, 'sp1')
        GA = gain_table(VA, A1, A2, mpq(1), mpq(0), 40, 40); GB = gain_table(VB, B1, B2, mpq(0), mpq(1), 40, 40)
        if r < c0:
            st['NC C1 violated (r=max(c1,0.7c0)<c0): sets'] += 1
            if any(r*GA[m] + GB[m] < 0 for m in GA): st['NC C1 violated: some G<0 in box 40 (expected)'] += 1
# Theorem 1(b) (general rates): Delta_opt(1,n) <= w1 - w2 L(n), L with alpha2=mu2/g2 as 'a', alpha1=mu1/g2 as thinning
for s in range(60):
    mu1, mu2, g1, g2 = (rand_rat(rng) for _ in range(4)); w1, w2 = rand_rat(rng), rand_rat(rng)
    R, C1, C2 = solve(mu1, mu2, g1, g2, w1, w2, 1, 40, 'opt')
    D = gain_table(R, C1, C2, w1, w2, 1, 40)
    for n in range(1, 41):
        st['Thm1(b) bound'] += 1
        if D[(1, n)] > w1 - w2*L(n, mu2/g2, mu1/g2): st['Thm1(b) bound FAIL'] += 1
for k in sorted(st): print(f'{k}: {st[k]}')

# sB: T(n1, n2) -> c0 as n2 -> inf (float strip n1 <= 3), relative gap
def strip(a, b, n1max, N2):
    import numpy as np
    def sp1(w1, w2):
        V = [[0.0]*(N2+1) for _ in range(n1max+1)]; C1 = [[0.0]*(N2+1) for _ in range(n1max+1)]; C2 = [[0.0]*(N2+1) for _ in range(n1max+1)]
        for i in range(n1max+1):
            for j in range(N2+1):
                v = (w1 + C1[i-1][j]) if i else ((w2 + C2[i][j-1]) if j else 0.0)
                V[i][j] = v
                for C, mu in ((C1, a), (C2, b)):
                    num = mu*v + (i*C[i-1][j] if i else 0) + (j*C[i][j-1] if j else 0)
                    C[i][j] = num/(mu+i+j)
        return V, C1, C2
    VA, A1, A2 = sp1(1.0, 0.0); VB, B1, B2 = sp1(0.0, 1.0)
    out = {}
    for n1 in range(1, n1max+1):
        for n2 in (1, 10, 100, 1000, N2):
            A = (1 + A1[n1-1][n2]) - A2[n1][n2-1]; B = -((B1[n1-1][n2]) - (1 + B2[n1][n2-1]))
            out[(n1, n2)] = B/A
    return out
for (a, b) in ((1.0, 3.0), (2.0, 0.5), (0.5, 2.0), (3.0, 1.0)):
    o = strip(a, b, 3, 20000)
    print(f'sB a={a} b={b} c0={b/a:.6f} c1={(b+1)/(a+1):.6f}:', ' '.join(f'T{m}={v:.6f}' for m, v in o.items()))

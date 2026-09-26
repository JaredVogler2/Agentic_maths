#!/usr/bin/env python3
"""Probe: do level generating functions D_k(x) = sum_{lambda in O_{P^k}} x^{level(lambda)} satisfy
D_k = p(x) D_{k-1} + q(x) with fixed polynomials p, q?  Equivalent: E_k = D_k - D_{k-1} satisfies E_{k+1} = p E_k.
We compute p_k = E_{k+1} / E_k as an exact power series (after removing powers of x) and test whether it is a
polynomial independent of k."""
import subprocess, re, sys
from fractions import Fraction
def levels(word):
    out = subprocess.run(['./bsorb', 'neck', word, '18446744073709551615', '3000'], capture_output=True, text=True, timeout=120).stdout
    L = [int(x) for x in out.split('levels:')[1].split()]
    while L and L[-1] == 0: L.pop()
    return L
def sub(a, b):
    n = max(len(a), len(b)); a = a + [0]*(n-len(a)); b = b + [0]*(n-len(b)); r = [x-y for x, y in zip(a, b)]
    while r and r[-1] == 0: r.pop()
    return r
def sdiv(num, den, terms):
    # exact power-series quotient num/den after stripping common x-powers; returns (shift, coeffs, exact_poly?)
    vn = next(i for i, x in enumerate(num) if x); vd = next(i for i, x in enumerate(den) if x)
    num = num[vn:]; den = den[vd:]
    q = []; rem = [Fraction(x) for x in num] + [Fraction(0)]*terms
    for i in range(terms):
        c = rem[i] / den[0]; q.append(c)
        for j, d in enumerate(den):
            if i+j < len(rem): rem[i+j] -= c*d
    exact = all(x == 0 for x in rem)
    while q and q[-1] == 0: q.pop()
    return vn - vd, q, exact
for P, K in [('BWW', 8), ('BBW', 8), ('BWWW', 5), ('BBWW', 6), ('BBBW', 5), ('BWBWW', 4), ('BBWWW', 4), ('BBWBWW', 4), ('BBWWBW', 4)]:
    D = [None] + [levels(P*k) for k in range(1, K+1)]
    E = [None, None] + [sub(D[k], D[k-1]) for k in range(2, K+1)]
    res = []
    for k in range(2, K):
        sh, q, ex = sdiv(E[k+1], E[k], len(E[k+1]) + 5)
        res.append((k, sh, [str(x) for x in q] if len(q) <= 12 else f'{len(q)} terms', ex))
    print(P, 'sizes', [sum(d) for d in D[1:]])
    for r in res: print('   k=%d: E_{k+1}/E_k = x^%d * %s  exact-division=%s' % r)

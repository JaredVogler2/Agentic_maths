#!/usr/bin/env python3
"""Assemble the Friedland-Peled 2005 Theorem 6.6 bounds on the cubic dimer constant (per-site normalisation) from
certified Perron-root intervals produced by torus_rho (runs/t_a_b.out), in arb ball arithmetic (python-flint).

  upper:  h3 <= log beta~(2r,2t) / (4rt)
  lower:  h3 >= [log beta~(p+2q, u+2s) - log beta~(p+2q, 2s)] / (u p) - log beta~(2q, 2v) / (2 v p)
          p,u,v >= 1, q,s >= 0, beta~(n,0) = beta~(0,n) = 2^n.
The '+' term uses the certified LOWER end of beta~, the '-' terms the certified UPPER end (and the upper bound uses
the upper end), so every printed number is a rigorous bound given the intervals.
"""
import glob
import os
import re
import sys

from flint import arb, ctx

ctx.prec = 200
HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    beta = {}
    for f in glob.glob(os.path.join(HERE, 'runs', 't_*_*.out')):
        for line in open(f):
            m = re.match(r'RESULT a=(\d+) b=(\d+) iters=\d+ checked_states=(\d+) rho_lower (\S+) rho_upper (\S+)', line)
            if m:
                a, b = int(m[1]), int(m[2])
                lo, hi = float.fromhex(m[4]), float.fromhex(m[5])
                assert 0 < lo <= hi
                beta[(a, b)] = beta[(b, a)] = (arb(lo), arb(hi))   # exact dyadic doubles
    return beta


def logb(beta, a, b, end):
    if a == 0 or b == 0:
        return arb(a + b) * arb(2).log()
    lo, hi = beta[(a, b)]
    return (lo if end == 'lo' else hi).log()


def main():
    beta = load()
    print(f'loaded {len({tuple(sorted(k)) for k in beta})} certified torus intervals (unordered sizes a<=b)')
    sizes = sorted({tuple(sorted(k)) for k in beta})
    # upper bounds
    ups = []
    for (a, b) in sizes:
        if a % 2 == 0 and b % 2 == 0:
            ub = logb(beta, a, b, 'hi') / (a * b)
            ups.append((ub.upper(), a, b))
    ups.sort()
    for u, a, b in ups[:5]:
        print(f'UPPER  h3 <= log beta~({a},{b})/{a*b} = {float(u):.10f}')
    # lower bounds: enumerate all admissible parameter sets with available data
    res = []
    have = lambda a, b: a == 0 or b == 0 or (a, b) in beta
    for p in range(1, 20):
        for q in range(0, 10):
            A = p + 2 * q
            for u in range(1, 20):
                for s in range(0, 10):
                    if not (have(A, u + 2 * s) and have(A, 2 * s)):
                        continue
                    for v in range(1, 10):
                        if not have(2 * q, 2 * v):
                            continue
                        val = (logb(beta, A, u + 2 * s, 'lo') - logb(beta, A, 2 * s, 'hi')) / (u * p) \
                            - logb(beta, 2 * q, 2 * v, 'hi') / (2 * v * p)
                        res.append((float(val.lower()), val, p, q, u, s, v))
    res.sort(reverse=True)
    print(f'evaluated {len(res)} admissible (p,q,u,s,v) parameter sets')
    assert res
    for x, val, p, q, u, s, v in res[:12]:
        A = p + 2 * q
        print(f'LOWER  p={p} q={q} u={u} s={s} v={v}: [log b({A},{u+2*s}) - log b({A},{2*s})]/{u*p} '
              f'- log b({2*q},{2*v})/{2*v*p} >= {x:.10f}')
    # FP 2005 published instance: p=2,q=1,u=2,s=2,v=3 -> 0.3794013885
    fp = [r for r in res if r[2:] == (2, 1, 2, 2, 3)]
    if fp:
        print(f'FP2005 instance (p,q,u,s,v)=(2,1,2,2,3): ball {fp[0][1].str(12)} (published 0.3794013885)')
    return 0


if __name__ == '__main__':
    sys.exit(main())

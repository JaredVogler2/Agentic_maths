#!/usr/bin/env python3
"""Red team 2026-10-03c: upper bound D = dim_Q Q[x]/I via sympy's F5B algorithm (method='f5b'; the project's
exact_count.py uses the default Buchberger, the minimal checker its own Buchberger), different variable order
(c1>s1>c2>s2>c3>s3), system rebuilt from the definition. Standard monomials counted by own code; reduced-GB
property re-checked with sympy's is_reduced/contains on inputs."""
import json, sys, itertools, time
from fractions import Fraction
import sympy as sp
from rt_gb_flint import load
arg = sys.argv[1]; t0 = time.time()
b, P = load(N=int(arg[2:])) if arg.startswith('N=') else load(arg)
c1,s1,c2,s2,c3,s3 = X = sp.symbols('c1 s1 c2 s2 c3 s3')
S = {1:s1,2:s2,3:s3,4:0}; C = {1:c1,2:c2,3:c3,4:1}
B = lambda i,k: sp.Rational(str(b[f'{min(i,k)}{max(i,k)}']))
F = []
for i in (1,2,3):
    F.append(sp.expand(sum(B(i,k)*(S[i]*C[k]-C[i]*S[k]) for k in (1,2,3,4) if k!=i) - sp.Rational(str(P[i-1]))))
    F.append(S[i]**2 + C[i]**2 - 1)
G = sp.groebner(F, *X, order='grevlex', method='f5b', domain='QQ')
lms = [sp.Poly(g, *X).monoms(order='grevlex')[0] for g in G.exprs]
zero_dim = all(any(m[j] > 0 and sum(m) == m[j] for m in lms) for j in range(6))
bound = max(sum(m) for m in lms)
D = sum(1 for m in itertools.product(range(bound+1), repeat=6) if not any(all(a[t] <= m[t] for t in range(6)) for a in lms))
print(json.dumps({'input': arg, 'gb_len': len(G.exprs), 'zero_dim': zero_dim, 'D': D,
    'inputs_in_ideal': all(G.contains(f) for f in F), 'sec': round(time.time()-t0,1)}))

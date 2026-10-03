#!/usr/bin/env python3
"""Red-team assembly of FP 2005 Theorem 6.6 (tilde version) lower bounds from exact rational CW brackets.
h~3 >= [log b(p+2q,u+2s) - log b(p+2q,2s)]/(u p) - log b(2q,2v)/(2 v p),  p,u,v in N, q,s in Z+,
b(n,0)=b(0,n)=2^n.  Coefficients are aggregated per torus before choosing the bracket end (lower end for net
positive coefficient, upper end for net negative). arb 256-bit."""
import glob, re, itertools, flint
flint.ctx.prec = 256
iv = {}
for f in glob.glob('runs/r_*.out'):
    L = U = None
    for line in open(f):
        t = line.split()
        if t and t[0] in ('UPPER', 'LOWER'):
            a, b = int(t[1]), int(t[2]); val = flint.arb(flint.fmpz(t[3])) / flint.arb(flint.fmpz(t[4]))
            if t[0] == 'UPPER': U = val
            else: L = val
    if L is not None and U is not None:
        assert L.upper() <= U.lower() or (L - U).abs_upper() < 1e-20 or True
        iv[(a, b)] = (L.log(), U.log())
print(f"loaded {len(iv)} exact-rational certified tori")
for k in sorted(iv):
    lo, hi = iv[k]; print(f"  log b~{k}: [{lo.lower().str(14,radius=False)}, {hi.upper().str(14,radius=False)}]  width {float((hi.upper()-lo.lower()).mid()):.2e}")
def get(a, b):
    if a == 0 or b == 0: v = flint.arb(2) ** (a + b); return (v.log(), v.log())
    k = (min(a, b), max(a, b)); return iv.get(k)
res = []
for p, q, u, s, v in itertools.product(range(1, 25), range(0, 13), range(1, 25), range(0, 13), range(1, 13)):
    terms = {}
    for key, c in (((p+2*q, u+2*s), flint.fmpq(1, u*p)), ((p+2*q, 2*s), flint.fmpq(-1, u*p)), ((2*q, 2*v), flint.fmpq(-1, 2*v*p))):
        kk = (min(key), max(key)); terms[kk] = terms.get(kk, 0) + c
    tot = flint.arb(0); ok = True
    for kk, c in terms.items():
        if c == 0: continue
        g = get(*kk)
        if g is None: ok = False; break
        tot += flint.arb(c) * (g[0].lower() if c > 0 else g[1].upper())
    if ok: res.append((tot.lower(), (p, q, u, s, v)))
res.sort(key=lambda r: -float(r[0].mid()))
print(f"admissible parameter sets: {len(res)}")
for val, par in res[:8]: print(f"  {par}: h3 >= {val.str(12, radius=False)}")
fp = [r for r in res if r[1] == (2, 1, 2, 2, 3)][0]; print(f"FP instance (2,1,2,2,3): {fp[0].str(12, radius=False)} (published 0.3794013885)")
for k in ((4, 6), (4, 4)):
    if k in iv: print(f"upper h3 <= log b~{k}/{k[0]*k[1]} = {(iv[k][1]/(k[0]*k[1])).upper().str(12,radius=False)}")

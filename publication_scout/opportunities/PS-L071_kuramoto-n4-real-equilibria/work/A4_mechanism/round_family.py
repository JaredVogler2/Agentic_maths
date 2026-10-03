"""Small-integer (beta, pi) from the certified point via the homogeneity (beta,pi)->(k^2 beta, k^3 pi)."""
import json, sympy as sp
from search_local import counts, pairs
d = json.load(open('../A3_discriminant_search/certificate_params.json'))
b = {(int(k[0]), int(k[1])): sp.Rational(v) for k, v in d['b'].items()}
m = sum(b.values())/6
beta0 = {p: b[p]/m - 1 for p in pairs}; pi0 = [sp.Rational(p)/m for p in d['P']]
for k in range(4, 61):
    beta = {p: sp.Integer(round(beta0[p]*k**2)) for p in pairs}
    piv = [sp.Integer(round(v*k**3)) for v in pi0]
    c = counts(beta, piv)
    if c == [5, 5, 5]:
        print(k, {f'{p[0]}{p[1]}': int(beta[p]) for p in pairs}, [int(v) for v in piv], c)

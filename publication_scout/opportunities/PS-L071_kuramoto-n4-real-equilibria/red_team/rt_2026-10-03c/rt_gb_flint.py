#!/usr/bin/env python3
"""Red team 2026-10-03c: upper bound via FLINT's C Buchberger (fmpz_mpoly_vec.buchberger_naive), independent of
project code. Builds the system from the definition, different variable order (c3>s3>c2>s2>c1>s1? -> we use
c1,s1,c2,s2,c3,s3 deglex/degrevlex), counts standard monomials."""
import json, sys, itertools, time
from fractions import Fraction
from math import lcm
import flint

def load(path=None, N=None):
    if N is not None:
        beta = dict(zip(['12','13','14','23','24','34'], [-7,7,-8,7,-7,8]))
        return {k: Fraction(N**3 + N*v) for k, v in beta.items()}, [Fraction(6), Fraction(9), Fraction(-27)]
    d = json.load(open(path))
    return {k: Fraction(v) for k, v in d['b'].items()}, [Fraction(x) for x in d['P']]

def system(b, P, order='degrevlex'):
    ctx = flint.fmpz_mpoly_ctx.get(('c1','s1','c2','s2','c3','s3'), order)  # different var order from project
    c1,s1,c2,s2,c3,s3 = ctx.gens()
    S = {1:s1, 2:s2, 3:s3, 4:ctx.from_dict({}) * 0}
    C = {1:c1, 2:c2, 3:c3, 4:ctx.from_dict({(0,)*6: 1})}
    def B(i,k): return b[f'{min(i,k)}{max(i,k)}']
    F = []
    for i in (1,2,3):
        terms = [(B(i,k), k) for k in (1,2,3,4) if k != i]
        den = lcm(*[x.denominator for x,_ in terms], P[i-1].denominator)
        e = ctx.from_dict({(0,)*6: int(-P[i-1]*den)})
        for x,k in terms:
            e += int(x*den) * (S[i]*C[k] - C[i]*S[k])
        F.append(e)
        F.append(S[i]**2 + C[i]**2 - 1)
    return ctx, F

def std_monomials(G, nv=6):
    lms = [g.monoms()[0] for g in G]  # leading monomial first in flint term order
    for j in range(nv):
        if not any(all(m[t]==0 for t in range(nv) if t!=j) and m[j]>0 for m in lms):
            return None
    bound = max(sum(m) for m in lms)
    cnt = 0
    def divides(a, m): return all(a[t] <= m[t] for t in range(nv))
    for m in itertools.product(range(bound+1), repeat=nv):
        if not any(divides(a, m) for a in lms):
            cnt += 1
    return cnt

if __name__ == '__main__':
    arg = sys.argv[1]
    t = time.time()
    b, P = load(N=int(arg[2:])) if arg.startswith('N=') else load(arg)
    ctx, F = system(b, P)
    G = flint.fmpz_mpoly_vec(F, ctx).buchberger_naive()
    G = list(G)
    print(json.dumps({'input': arg, 'gb_len': len(G), 'is_groebner': flint.fmpz_mpoly_vec(G, ctx).is_groebner(),
                      'D': std_monomials(G), 'b_all_pos': all(x > 0 for x in b.values()), 'sec': round(time.time()-t,1)}))

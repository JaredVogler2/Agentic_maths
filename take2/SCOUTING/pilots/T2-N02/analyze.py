#!/usr/bin/env python3
"""Analyse data/orbit_sizes.csv: exact geometric-growth test and symmetry tests (colour swap, reversal, dual P*).
Words are canonicalised as the least rotation under Python string order (B < W). Writes data/orbit_table.md."""
import csv, os
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'data', 'orbit_sizes.csv'))) if r['status'] == 'OK']
S = {}
N = {}
for r in rows:
    S.setdefault(r['P'], {})[int(r['k'])] = int(r['size'])
    N.setdefault(r['P'], {})[int(r['k'])] = int(r['n'])
canon = lambda w: min(w[i:] + w[:i] for i in range(len(w)))
swap = lambda w: canon(w.translate(str.maketrans('BW', 'WB')))
rev = lambda w: canon(w[::-1])
dual = lambda w: canon(w[::-1].translate(str.maketrans('BW', 'WB')))
def cval(P):
    s = S[P]
    if 2 not in s: return None
    return Fraction(s[2], s[1])
out = []; viol_geo = []; viol_int = []; viol_swap = []; viol_dual = []; viol_rev = []; ngeo_tested = 0
out.append('| P | p | b | n (k=1) | |O_{P^k}| for k = 1,2,... | c = |O_{P^2}|/|O_P| | exact geometric through k = | swap(P) : c | P* = rev(swap P) : c | rev(P) : c |')
out.append('|---|---|---|---|---|---|---|---|---|---|')
for P in sorted(S, key=lambda w: (len(w), w.count('B'), w)):
    s = S[P]; ks = sorted(s); c = cval(P)
    geo = None
    if c is not None:
        if c.denominator != 1: viol_int.append(P)
        ok = all(Fraction(s[k], s[1]) == c ** (k - 1) for k in ks)
        geo = max(ks) if ok else 'FAILS'
        if not ok: viol_geo.append(P)
        if max(ks) >= 3: ngeo_tested += 1
    def partner(Q):
        cq = cval(Q) if Q in S else None
        return f'{Q} : {cq}' if cq is not None else f'{Q} : n/a'
    sw, du, rv = swap(P), dual(P), rev(P)
    for Q, lst in ((sw, viol_swap), (du, viol_dual), (rv, viol_rev)):
        if c is not None and Q in S and cval(Q) is not None and cval(Q) != c and (Q, P) not in lst:
            lst.append((P, Q))
    out.append(f"| {P} | {len(P)} | {P.count('B')} | {N[P][1]} | {', '.join(str(s[k]) for k in ks)} | {c} | {geo} | "
               f"{partner(sw)} | {partner(du)} | {partner(rv)} |")
summ = []
summ.append(f'primitive necklaces with data: {len(S)}; with k>=2: {sum(1 for P in S if 2 in S[P])}; with k>=3 (a real geometric test): {ngeo_tested}')
summ.append(f'non-integer c = |O_P2|/|O_P|: {viol_int}')
summ.append(f'exact geometric growth violated: {viol_geo}')
summ.append(f'colour-swap violations (P, swap P): {viol_swap}')
summ.append(f'reversal violations (P, rev P): {viol_rev}')
summ.append(f'dual P* violations (P, P*): {viol_dual}')
chiral = [P for P in S if rev(P) != P]
summ.append(f'chiral primitive necklaces with data: {len(chiral)}')
open(os.path.join(HERE, 'data', 'orbit_table.md'), 'w').write('\n'.join(out) + '\n\n' + '\n'.join(summ) + '\n')
print('\n'.join(summ))

#!/usr/bin/env python3
"""Red team: recompute the ternary triangulated density of all 164 cases from the triangle counts and
the csv decimal radii refined to roots of the csv minimal polynomials (numpy roots + mpmath polish),
using covered-area via vertex angles and Heron area of the triangle of centres. Compare with the
csv '3 discs density' column (6 decimals). Also checks each csv corona closes (angle sum = 2 pi)."""
import csv, sys, itertools
import mpmath as mp
mp.mp.dps = 40
rows = list(csv.DictReader(open(sys.argv[1])))
assert rows, 'empty csv'
def root(poly, approx, var):
    f = lambda x: mp.mpf(eval(poly.replace('^', '**'), {var: x}))
    return mp.findroot(f, mp.mpf(approx))
def ang(a, b, c):  # angle at vertex of radius a, neighbours b, c
    A, B, C = a+b, a+c, b+c
    return mp.acos((A*A + B*B - C*C) / (2*A*B))
worst = 0; bad = []; badcor = []
for row in rows:
    r = root(row['minpoly r'], row['r'], 'r'); s = root(row['minpoly s'], row['s'], 's')
    if abs(r - mp.mpf(row['r'])) > 1e-5 or abs(s - mp.mpf(row['s'])) > 1e-5:
        bad.append((row['case'], 'root mismatch'))
    R = {'1': mp.mpf(1), 'r': r, 's': s}
    num = den = 0
    for t in ['111','11r','11s','1rr','1rs','1ss','rrr','rrs','rss','sss']:
        n = int(row[t])
        if not n: continue
        a, b, c = (R[q] for q in t)
        num += n * (a*a*ang(a,b,c) + b*b*ang(b,a,c) + c*c*ang(c,a,b)) / 2
        den += n * mp.sqrt(a*b*c*(a+b+c))
    d = num / den
    err = abs(d - mp.mpf(row['3 discs density']))
    worst = max(worst, err)
    if err > 1e-6: bad.append((row['case'], float(d), row['3 discs density']))
    for x, col in (('s', 's-corona'), ('r', 'r-corona')):
        w = row[col]
        tot = sum(ang(R[x], R[w[i]], R[w[(i+1) % len(w)]]) for i in range(len(w)))
        if abs(tot - 2*mp.pi) > 1e-25: badcor.append((row['case'], x, w, float(tot - 2*mp.pi)))
print('cases checked:', len(rows), ' max |delta_T - csv| = %.2e' % worst, ' mismatches > 1e-6:', bad)
print('csv coronas not closing (|sum-2pi|>1e-25):', len(badcor), badcor[:10])

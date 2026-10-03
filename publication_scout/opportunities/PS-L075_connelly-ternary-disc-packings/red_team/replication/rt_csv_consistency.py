#!/usr/bin/env python3
"""Red team: incidence consistency of cases.csv rows. For x in {r,s} with a single listed corona w_x,
sum_t k_x(t) n_t must equal N_x * len(w_x) (each x-disc lies in len(w_x) triangles); for the unit disc,
Euler: #triangles = 2 * #discs for a periodic triangulation of the torus."""
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1]))); assert rows
T = ['111','11r','11s','1rr','1rs','1ss','rrr','rrs','rss','sss']
bad = []
for row in rows:
    n = {t: int(row[t]) for t in T}
    N = {'1': int(row['1-discs']), 'r': int(row['r-discs']), 's': int(row['s-discs'])}
    msg = []
    if sum(n.values()) != 2 * sum(N.values()): msg.append('euler: tri=%d discs=%d' % (sum(n.values()), sum(N.values())))
    for x, col in (('r', 'r-corona'), ('s', 's-corona')):
        inc = sum(t.count(x) * n[t] for t in T)
        if inc != N[x] * len(row[col]): msg.append('%s: incidences %d vs %d*%d' % (x, inc, N[x], len(row[col])))
    if msg: bad.append((row['case'], msg))
print('rows checked:', len(rows), ' inconsistent rows:', len(bad))
for b in bad: print('  ', b)

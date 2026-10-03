#!/usr/bin/env python3
"""Second, independent implementation (mpmath interval arithmetic, brute-force translate box |k|,|l| <= 8,
Heron-form triangle areas, ternary radii from mpmath polyroots then widened to a 1e-40 interval and
checked by a sign change).  Same certificate format as verify_packing.py; no shared code."""
import sys, json, csv
from mpmath import iv, mp, mpf, polyroots, im, re
import sympy as sp
iv.dps = 60; mp.dps = 60
CSV = '/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'

def frac_iv(s):
    p, q = (s.split('/') + ['1'])[:2]
    return iv.mpf(int(p)) / iv.mpf(int(q))

def root_iv(poly, var, approx):
    P = sp.Poly(sp.sympify(poly.replace('^', '**')), sp.Symbol(var)); co = [int(c) for c in P.all_coeffs()]
    z = min([re(t) for t in polyroots(co, maxsteps=800, extraprec=800) if abs(im(t)) < mpf(10)**-40], key=lambda t: abs(t - mpf(approx)))
    lo, hi = z - mpf(10)**-40, z + mpf(10)**-40
    ev = lambda t: sum(iv.mpf(c) * iv.mpf(t)**(len(co)-1-i) for i, c in enumerate(co))
    a, b = ev(lo), ev(hi)
    assert (a.b < 0 and b.a > 0) or (a.a > 0 and b.b < 0), "no certified sign change"
    return iv.mpf([lo, hi])

def main(path):
    c = json.load(open(path)); row = {int(r['case']): r for r in csv.DictReader(open(CSV))}[c['case']]
    s = root_iv(row['minpoly s'], 's', row['s']); r = root_iv(row['minpoly r'], 'r', row['r'])
    assert s.b <= frac_iv(c['s_upper']).a, "s_upper is not above s"
    u = [frac_iv(t) for t in c['u']]; v = [frac_iv(t) for t in c['v']]
    D = [(frac_iv(d['x']), frac_iv(d['y']), iv.mpf(1) if d['radius'] == '1' else s) for d in c['discs']]
    assert D
    n = 0
    for i, a in enumerate(D):
        for j, b in enumerate(D):
            for k in range(-8, 9):
                for l in range(-8, 9):
                    if i == j and k == 0 and l == 0: continue
                    dx = b[0] + k*u[0] + l*v[0] - a[0]; dy = b[1] + k*u[1] + l*v[1] - a[1]
                    g = dx*dx + dy*dy - (a[2] + b[2])**2
                    n += 1
                    if not g.a > 0:
                        print(f"{path}: NOT certified at pair {i},{j},({k},{l}) gap {g}"); return False
    det = abs(u[0]*v[1] - u[1]*v[0])
    dc = iv.pi * sum(d[2]**2 for d in D) / det
    R = {'1': iv.mpf(1), 'r': r, 's': s}
    heron = lambda A, B, C: iv.sqrt((A+B+C)*(A+B-C)*(A-B+C)*(B+C-A)) / 4
    area = sum(int(row[t]) * heron(R[t[0]]+R[t[1]], R[t[1]]+R[t[2]], R[t[0]]+R[t[2]]) for t in
               ['111','11r','11s','1rr','1rs','1ss','rrr','rrs','rss','sss'] if int(row[t]))
    dT = iv.pi * (int(row['1-discs']) + int(row['r-discs'])*r**2 + int(row['s-discs'])*s**2) / area
    ok = dc.a > dT.b
    print(f"{path}: case {c['case']}: {n} pair checks, all gaps > 0; delta_comp in [{float(dc.a.a)}, {float(dc.b.b)}], "
          f"delta_T in [{float(dT.a.a)}, {float(dT.b.b)}] -> {'STRICTLY_DENSER' if ok else 'NOT_DENSER'}")
    return ok

if __name__ == '__main__':
    assert len(sys.argv) > 1
    res = [main(p) for p in sys.argv[1:]]
    print(f"checked {len(res)} certificate(s); strictly denser: {sum(res)}")
    sys.exit(0 if all(res) else 1)

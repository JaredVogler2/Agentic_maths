"""For each of the 164 triangulated ternary cases (Fernique-Hashemi-Sizova), compute
 - the ternary triangulated density delta_T from the triangle counts in cases.csv (mpmath, 60 digits),
 - the best binary flow lower bound (Fernique 2022 flows, binflows.py) at the three ratios r, s, s/r,
 - the hexagonal density,
and report the margin  best_competitor - delta_T.  Floating point: search only.
Classification of cases: Pchelina thesis 2023, Thm 3.1/3.2 and Sec. 5.1 (lists copied below).
"""
import csv, json, sys, os
import mpmath as mp
sys.path.insert(0, os.path.dirname(__file__))
from binflows import best_binary_lower
mp.mp.dps = 60

CSV = '/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'
PROVEN_TER = [53,54,55,56,66,76,77,79,93,108,115,116,118,129,131,146]
PROVEN_BIN = list(range(1,16))+[19]
COUNTER = [20,25,47,51,60,63,64,70,73,80,81,84,92,95,96,97,98,99,100,104,106,110,111,117,119,126,132,133,135,
           136,137,138,139,141,142,151,152,153,154,159,160,161,162,163,164]
NOT_SAT = [24,28,29,30,31,32,33,37,38,39,40,41,42,43,44]
TWO_CORONAS = [16,17,18,36,49,52,57,58,65,78,90,114,120,148,155,156,157,158]
EMPTY_POLY = [21,22,23,26,27,34,35,46,48,50,59,61,67,68,69,71,72,74,82,83,85,86,87,88,89,91,94,101,102,103,105,
              107,109,112,113,121,122,123,124,125,127,128,130,134,140,143,145,147,149,150]
MYSTERIOUS = [45,62,75,144]

def status(c):
    for name, L in [('proven_ternary',PROVEN_TER),('proven_binary',PROVEN_BIN),('counterexample',COUNTER),
                    ('not_saturated',NOT_SAT),('open_two_coronas',TWO_CORONAS),('open_empty_polytope',EMPTY_POLY),
                    ('open_mysterious',MYSTERIOUS)]:
        if c in L: return name
    return 'UNCLASSIFIED'

def realroot_near(poly_str, var, approx):
    import sympy as sp
    x = sp.Symbol(var)
    P = sp.Poly(sp.sympify(poly_str.replace('^','**')), x)
    coeffs = [int(c) for c in P.all_coeffs()]
    rts = [mp.re(z) for z in mp.polyroots(coeffs, maxsteps=500, extraprec=500) if abs(mp.im(z)) < mp.mpf(10)**-30]
    rt = min(rts, key=lambda z: abs(z-approx))
    assert abs(rt-approx) < 1e-5, (poly_str, approx, rt)
    return rt

def tri_area(a,b,c):
    A,Bb,C = a+b, b+c, a+c
    return mp.sqrt((A+Bb+C)*(A+Bb-C)*(A-Bb+C)*(Bb+C-A))/4

def ternary_density(row, r, s):
    R = {'1':mp.mpf(1),'r':r,'s':s}
    cov = mp.pi*(int(row['1-discs']) + int(row['r-discs'])*r**2 + int(row['s-discs'])*s**2)
    area = 0
    for t in ['111','11r','11s','1rr','1rs','1ss','rrr','rrs','rss','sss']:
        n = int(row[t])
        if n: area += n*tri_area(R[t[0]],R[t[1]],R[t[2]])
    return cov/area

def main():
    rows = list(csv.DictReader(open(CSV)))
    assert len(rows) == 164
    out = []
    for row in rows:
        c = int(row['case'])
        r = realroot_near(row['minpoly r'],'r',mp.mpf(row['r']))
        s = realroot_near(row['minpoly s'],'s',mp.mpf(row['s']))
        dT = ternary_density(row, r, s)
        assert abs(dT - mp.mpf(row['3 discs density'])) < 2e-6, (c, dT, row['3 discs density'])
        comps = {'hex': (mp.pi/mp.sqrt(12), 'hex')}
        for lab, x in [('1:r', r), ('1:s', s), ('r:s', s/r)]:
            comps[lab] = best_binary_lower(x)
        best_lab = max(comps, key=lambda k: comps[k][0])
        best = comps[best_lab]
        out.append(dict(case=c, status=status(c), r=float(r), s=float(s), delta_T=mp.nstr(dT,15),
                        best_comp=mp.nstr(best[0],15), best_comp_ratio=best_lab, best_comp_flow=best[1],
                        margin=float(best[0]-dT), csv_density=row['density']))
    json.dump(out, open(os.path.join(os.path.dirname(__file__),'compare_out.json'),'w'), indent=1)
    from collections import Counter
    print(Counter(o['status'] for o in out))
    for st in ['proven_ternary','proven_binary','counterexample','open_two_coronas','open_empty_polytope','open_mysterious','not_saturated']:
        L = [o for o in out if o['status']==st]
        beat = [o['case'] for o in L if o['margin'] > 0]
        print(f"{st:22s} n={len(L):3d}  binary-flow lower bound > delta_T in {len(beat)}: {beat}")
    print("\nOpen cases sorted by margin (best competitor - delta_T):")
    for o in sorted([o for o in out if o['status'].startswith('open')], key=lambda o: -o['margin']):
        print(f"{o['case']:4d} {o['status']:20s} r={o['r']:.6f} s={o['s']:.6f} dT={o['delta_T'][:10]} comp={o['best_comp'][:10]} ({o['best_comp_ratio']}, {o['best_comp_flow']}) margin={o['margin']:+.2e}")

if __name__ == '__main__':
    main()

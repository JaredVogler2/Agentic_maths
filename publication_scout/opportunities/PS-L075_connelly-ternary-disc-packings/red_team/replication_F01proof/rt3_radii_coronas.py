"""Red team of manuscript/F01_proof.md, items (1) radii identification and (2) Lemma 4 corona enumeration.

(a) Re-derive (r,s) of cases 78 and 123 from the FHS21 corona codes (typed from arXiv:1808.10677v2, Annexe A:
    '78  11rsr / 1rr1ss', '123  1rrrr / 11rsrs'; s-corona / r-corona), by solving the two closure equations
    numerically from a grid of starting points, then match against the real roots of the csv minimal polynomials.
(b) Exhaustive, UNPRUNED enumeration of all count vectors m in N^6 with |m| <= K for each centre, angle sums in
    arb (400 bits) with the asin formula; a vector survives iff its ball contains 2*pi.
Output: rt3_radii_coronas_output.txt (via run script) and rt3_radii.json.
"""
import itertools, json, sys
from fractions import Fraction
import mpmath as mp
import sympy as sp
from flint import arb
from rt3_common import *

mp.mp.dps = 60
FHS = {'78': ('11rsr', '1rr1ss'), '123': ('1rrrr', '11rsrs')}


def word_pairs(word):
    k = len(word)
    m = {p: 0 for p in PAIRS}
    for i in range(k):
        a, b = word[i], word[(i + 1) % k]
        m[tsort(a + b)] += 1
    return m


def fth(a, b, c):
    return 2 * mp.asin(mp.sqrt(b * c / ((a + b) * (a + c))))


def closure_eqs(wordS, wordR):
    def F(r, s):
        val = {'1': mp.mpf(1), 'r': r, 's': s}
        out = []
        for centre, w in (('s', wordS), ('r', wordR)):
            x = val[centre]
            tot = 0
            for i in range(len(w)):
                tot += fth(x, val[w[i]], val[w[(i + 1) % len(w)]])
            out.append(tot - 2 * mp.pi)
        return out
    return F


def solve_radii(case):
    F = closure_eqs(*FHS[case])
    sols = []
    grid = [mp.mpf(i) / 20 for i in range(1, 20)]
    for r0 in grid:
        for s0 in grid:
            if s0 >= r0:
                continue
            try:
                r, s = mp.findroot(lambda r, s: F(r, s), (r0, s0), tol=mp.mpf(10) ** -50, maxsteps=200)
            except Exception:
                continue
            if not (0 < s < r < 1):
                continue
            if max(abs(v) for v in F(r, s)) > mp.mpf(10) ** -40:
                continue
            if all(abs(r - a) + abs(s - b) > mp.mpf(10) ** -30 for a, b in sols):
                sols.append((r, s))
    return sols


def main():
    rows = csv_rows()
    out = {}
    nchecked = 0
    for case in ('78', '123'):
        row = rows[case]
        print("=" * 80)
        print(f"case {case}: csv s-corona={row['s-corona']} r-corona={row['r-corona']}; FHS21 Annexe A: {FHS[case]}")
        assert (row['s-corona'], row['r-corona']) == FHS[case]
        sols = solve_radii(case)
        print(f"  corona-closure solutions with 0<s<r<1 from a 19x19 start grid: {len(sols)}")
        for r, s in sols:
            print(f"    r = {mp.nstr(r, 30)}   s = {mp.nstr(s, 30)}")
        assert len(sols) == 1, "radii not uniquely determined by the coronas"
        rnum, snum = sols[0]
        pr = poly_from_csv(row['minpoly r'], 'r')
        ps = poly_from_csv(row['minpoly s'], 's')
        print(f"  csv minpoly r irreducible: {sp.factor_list(pr.as_expr())[1].__len__()==1 and sp.factor_list(pr.as_expr())[1][0][1]==1}")
        print(f"  csv minpoly s irreducible: {len(sp.factor_list(ps.as_expr())[1])==1 and sp.factor_list(ps.as_expr())[1][0][1]==1}")
        Ir = [iv for iv in real_roots_in(pr, Fraction(0), Fraction(1)) if abs(float(iv[0]) - float(rnum)) < 1e-12]
        Is = [iv for iv in real_roots_in(ps, Fraction(0), Fraction(1)) if abs(float(iv[0]) - float(snum)) < 1e-12]
        nr = len(real_roots_in(pr, Fraction(0), Fraction(1)))
        ns = len(real_roots_in(ps, Fraction(0), Fraction(1)))
        print(f"  csv minpoly r has {nr} real roots in (0,1); matching the closure solution: {len(Ir)}")
        print(f"  csv minpoly s has {ns} real roots in (0,1); matching the closure solution: {len(Is)}")
        assert len(Ir) == 1 and len(Is) == 1
        R, S = ball(*Ir[0]), ball(*Is[0])
        # closure of the FHS coronas at the exact (ball) radii
        val = {'1': arb(1), 'r': R, 's': S}
        for centre, w in (('s', FHS[case][0]), ('r', FHS[case][1])):
            tot = sum((theta(val[centre], val[w[i]], val[w[(i + 1) % len(w)]]) for i in range(len(w))), arb(0))
            d = tot - 2 * arb.pi()
            print(f"  closure of {centre}-corona {w} at csv radii: angle sum - 2pi = {d.mid().str(5)} +/- {d.rad().str(3)}; contains 0: {not (d > 0 or d < 0)}")
        print(f"  r = {R.str(35)}\n  s = {S.str(35)}")
        # r in Q(s) for case 78 (claimed in the proof)
        if case == '78':
            Pexpr = (9 * X**3 - 93 * X**2 + 235 * X - 99) / 4
            rem = sp.rem(sp.Poly(sp.expand(pr.as_expr().subs(X, Pexpr) * 4**4), X), ps)
            Pv = (9 * S**3 - 93 * S**2 + 235 * S - 99) / 4
            print(f"  claim r=(9s^3-93s^2+235s-99)/4: m_r(P(s)) mod m_s == 0: {rem.is_zero}; |P(s)-r| ball = {abs(Pv - R).str(3)}")
        # (b) corona enumeration
        thmin = None
        for x in (arb(1), R, S):
            for p in PAIRS:
                t = theta(x, val[p[0]], val[p[1]])
                thmin = t if thmin is None or (t < thmin) else thmin
        K = int((2 * arb.pi() / thmin).floor().unique_fmpz()) if hasattr((2 * arb.pi() / thmin).floor(), 'unique_fmpz') else int(float((2 * arb.pi() / thmin).mid()))
        print(f"  min tangent angle over all centres/pairs = {thmin.str(8)}  -> any closing vector has |m| <= {K}; enumerating |m| <= {K + 2}")
        out[case] = {'r_interval': [str(Ir[0][0]), str(Ir[0][1])], 's_interval': [str(Is[0][0]), str(Is[0][1])], 'coronas': {}}
        for cname, x in (('1', arb(1)), ('r', R), ('s', S)):
            th = [theta(x, val[p[0]], val[p[1]]) for p in PAIRS]
            surv = []
            tested = 0
            closest = None
            for tot in range(1, K + 3):
                for comp in itertools.combinations_with_replacement(range(6), tot):
                    m = [comp.count(i) for i in range(6)]
                    tested += 1
                    ssum = sum((m[i] * th[i] for i in range(6)), arb(0))
                    d = ssum - 2 * arb.pi()
                    if d > 0 or d < 0:
                        dv = abs(float(d.mid()))
                        if closest is None or dv < closest[0]:
                            closest = (dv, m)
                        continue
                    assert tot <= K
                    surv.append(m)
            nchecked += tested
            print(f"  centre {cname}: tested {tested} count vectors (all |m|<= {K+2}); survivors {len(surv)}:")
            for m in surv:
                print("     ", {PAIRS[i]: m[i] for i in range(6) if m[i]})
            print(f"     closest excluded vector: |angle sum - 2pi| = {closest[0]:.3e} at {{{', '.join(PAIRS[i]+':'+str(closest[1][i]) for i in range(6) if closest[1][i])}}}")
            out[case]['coronas'][cname] = surv
        # check the FHS coronas are among the survivors
        for centre, w in (('s', FHS[case][0]), ('r', FHS[case][1])):
            m = word_pairs(w)
            v = [m[p] for p in PAIRS]
            print(f"  FHS {centre}-corona {w} -> {dict((k, c) for k, c in m.items() if c)} among survivors: {v in out[case]['coronas'][centre]}")
    json.dump(out, open('rt3_radii.json', 'w'), indent=1)
    print(f"checked {nchecked} count vectors in total (cases 78, 123; three centres each)")


if __name__ == '__main__':
    main()

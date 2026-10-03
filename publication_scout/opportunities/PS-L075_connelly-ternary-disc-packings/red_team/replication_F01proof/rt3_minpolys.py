"""Red team item (3): the alpha minimal-polynomial claims of F01_proof.md Theorem A, tested against MY arb values of
alpha = density/pi (rt3_competitor.py, built from the written description). The degree-16 polynomial is typed from
the manuscript; the degree-88 one is read as DATA from verification/exact_algebraic/results_A.json (no code imported).
Checks: irreducible over Z (flint), value at my alpha ball contains 0, my ball lies in the manuscript's isolating
interval, and the polynomial has exactly one real root in that interval (sympy exact root counting).
Negative controls: each polynomial with its constant term changed by +1 must NOT vanish at alpha.
This is a consistency test, not an independent exact derivation of the minimal polynomials (see report).
"""
import json
from fractions import Fraction
import sympy as sp
from flint import arb, fmpz_poly, fmpq, ctx
ctx.prec = 400

comp = json.load(open('rt3_competitor.json'))
P78 = [1364224, 1206724608, -8273249594592, 513595574949312, 74703951934714305, 1400239635491437848,
       -8378780894914720626, 2619579451015585368, 15911248129844255055, 11328606980013276432, 2904994383634835460,
       -4491756433515763440, 5091620263008163551, 1244763483520466520, -539945968512582450, -812644183445913000,
       219497895461300625]  # X^16 ... X^0
x = sp.Symbol('X')
ra = json.load(open('../../verification/exact_algebraic/results_A.json'))
p123 = sp.Poly(sp.sympify(ra['123']['alpha']['minpoly'].replace('^', '**')).subs({s: x for s in sp.sympify(ra['123']['alpha']['minpoly'].replace('^', '**')).free_symbols}), x)
P123 = [int(c) for c in p123.all_coeffs()]
p78s = sp.Poly(sum(c * x**(16 - i) for i, c in enumerate(P78)), x)
p78json = sp.Poly(sp.sympify(ra['78']['alpha']['minpoly'].replace('^', '**')).subs({s: x for s in sp.sympify(ra['78']['alpha']['minpoly'].replace('^', '**')).free_symbols}), x)
print("manuscript degree-16 polynomial == results_A.json['78'] polynomial:", p78s == p78json or p78s == -p78json)
INTV = {'78': (Fraction(147110377463746682, 506984478035574629), Fraction(108376876236203821, 373497743510843744)),
        '123': (Fraction(95452317707123882, 329039028626753513), Fraction(175963973113258773, 606575263726358614))}
ncheck = 0; ctrl = 0
for case, coeffs in (('78', P78), ('123', P123)):
    alpha = arb(comp[case]['density']) / arb.pi()
    fp = fmpz_poly(list(reversed(coeffs)))
    fac = fp.factor()
    v = sum((arb(int(fp[i])) * alpha**i for i in range(fp.degree() + 1)), arb(0))
    lo, hi = INTV[case]
    inside = alpha > arb(fmpq(lo.numerator, lo.denominator)) and alpha < arb(fmpq(hi.numerator, hi.denominator))
    sp_poly = sp.Poly(list(coeffs), x)
    nroots = sp_poly.count_roots(sp.Rational(lo.numerator, lo.denominator), sp.Rational(hi.numerator, hi.denominator))
    nreal = sp_poly.count_roots()
    print(f"case {case}: alpha = {alpha.str(25)}; poly degree {fp.degree()}, irreducible: {len(fac[1]) == 1 and fac[1][0][1] == 1}; "
          f"real roots {nreal}; value at my alpha {v.str(3)} contains 0: {not (v > 0 or v < 0)}; my alpha in manuscript interval: {inside}; roots in interval: {nroots}")
    ncheck += 1
    fp2 = fmpz_poly(list(reversed(coeffs[:-1] + [coeffs[-1] + 1])))
    v2 = sum((arb(int(fp2[i])) * alpha**i for i in range(fp2.degree() + 1)), arb(0))
    rej = (v2 > 0 or v2 < 0)
    ctrl += rej
    print(f"   control: constant term +1 -> value {v2.str(3)}: {'REJECTED (good)' if rej else 'ACCEPTED (BAD)'}")
print(f"checked {ncheck} alpha minimal-polynomial claims; controls rejected {ctrl}/2")

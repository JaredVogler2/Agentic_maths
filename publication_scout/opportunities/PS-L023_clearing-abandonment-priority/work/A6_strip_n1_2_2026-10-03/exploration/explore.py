import sys, random
sys.path.insert(0, '../A5_interior_2026-10-03')
import sympy as sp
from gmpy2 import mpq
from sp1_coeffs import coeffs
from derive import B_affine, Lseq, a, b, n, X
random.seed(1)
forms = {k: B_affine(k) for k in (1, 2, 3)}
bad = 0; cnt = 0
for t in range(6):
    av = sp.Rational(random.randint(1, 40), random.randint(1, 12)); bv = sp.Rational(random.randint(1, 40), random.randint(1, 12))
    if av - bv in (1, 2, 3): continue
    C = coeffs(mpq(av.p, av.q), mpq(bv.p, bv.q), 3, 25)
    lam = [sp.Integer(0)]
    for m in range(1, 26):
        lam.append(sp.Rational(m) / (m + av) * (lam[-1] + bv / (bv + m - 1)))
    for n1 in (1, 2, 3):
        R, S, _, _ = forms[n1]
        Lv = Lseq(n1).subs({a: av, b: bv})
        for nn in range(1, 26):
            Bv = (R + S * X).subs({a: av, b: bv, n: nn, X: lam[nn - 1]})
            Av, Bd = C[(n1, nn)]
            cnt += 1
            if sp.Rational(int(Bd.numerator), int(Bd.denominator)) != Bv or sp.Rational(int(Av.numerator), int(Av.denominator)) != Lv:
                bad += 1
print('checked', cnt, 'bad', bad)

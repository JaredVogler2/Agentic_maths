# General n1: (i) exact agreement of B(n1,n) = R + S Lam_a(n-1) with SP1 policy evaluation (F10 code);
# (ii) sign of H0@D* numerator for a<b (b = a+t, n = k+2) -- the a<b affine-route certificate.
import sys, os, pickle, random
import sympy as sp
from exact_eval import exact_fn
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'A5_interior_2026-10-03'))
from sp1_coeffs import coeffs
from gmpy2 import mpq
from derive import a, b, n
t, k = sp.symbols('t k', positive=True)
rng = random.Random(4)
for n1 in (1, 2, 3, 4):
    o = pickle.load(open('sym_n1_%d.pkl' % n1, 'rb'))
    fR = exact_fn((a, b, n), o['R']); fS = exact_fn((a, b, n), o['S']); fL = exact_fn((a, b), o['L'])
    cnt = bad = 0
    for _ in range(8):
        av, bv = Fr(rng.randint(1, 60), rng.randint(1, 9)), Fr(rng.randint(1, 60), rng.randint(1, 9))
        if av == bv or ((av - bv).denominator == 1 and 0 < av - bv <= n1): continue
        C = coeffs(mpq(av.numerator, av.denominator), mpq(bv.numerator, bv.denominator), n1, 30)
        lam = [Fr(0)]
        for kk in range(1, 31): lam.append(Fr(kk) / (kk + av) * (lam[-1] + bv / (bv + kk - 1)))
        for nn in range(1, 31):
            A_, B_ = C[(n1, nn)]
            cnt += 1
            if Fr(int(B_.numerator), int(B_.denominator)) != fR(av, bv, nn) + fS(av, bv, nn) * lam[nn - 1] or Fr(int(A_.numerator), int(A_.denominator)) != fL(av, bv):
                bad += 1
    num = sp.numer(o['Hs0']); den = sp.denom(o['Hs0'])
    p = sp.Poly(sp.expand(num.subs({b: a + t, n: k + 2})), a, t, k)
    signs = set(1 if cf > 0 else -1 for _, cf in p.terms())
    print('n1=%d: B = R + S*Lam_a(n-1) and A = L(n1): %d states, %d mismatches; H0@D* numerator at b=a+t,n=k+2: %d terms, coefficient signs %s; denominator = %s'
          % (n1, cnt, bad, len(p.terms()), signs, sp.factor(den)))

#!/usr/bin/env python3
"""Exact P = 0 reduction for the K4 Kuramoto / lossless 4-bus system (A2).

Non-trivial equilibria (mod global rotation, paired by theta -> -theta) <-> points p in the Pluecker plane:
  (L) f_ik := b_ik p_ik is a circulation on K4 : f = (alpha,beta,gamma) via
      f12=alpha, f13=beta, f23=gamma, f14=-(alpha+beta), f24=alpha-gamma, f34=beta+gamma
  (G) Klein quadric  p12 p34 - p13 p24 + p14 p23 = 0          (conic in the (alpha:beta:gamma) plane)
  (U) unit cubic     p12 p13 p23 - p12 p14 p24 + p13 p14 p34 - p23 p24 p34 = 0
Real pair of real equilibria <-> real point with H(p12,p13,p23) > 0 (Heron form, = 4 p12^2 p13^2 p23^2 det S);
real point with H < 0 <-> 'hyperbolic' (non-real) pair.
The conic is parametrised from the face point (1:0:0):
  alpha = -m(Bm-Cm), beta = m(m(Am-Bm)+(Am-Cm)), gamma = m(Am-Bm)+(Am-Cm),
  Am=1/(b12 b34), Bm=1/(b13 b24), Cm=1/(b14 b23).
R6(m) := U(p(m)) (degree <= 6). Count = 8 + 2 * #{real roots of R6 with H > 0}.
"""
import sys, json
import sympy as sp
import flint

m = sp.symbols('m')

def heron(a, b, c):
    return 2*a*a*b*b + 2*a*a*c*c + 2*b*b*c*c - a**4 - b**4 - c**4

def plucker(b, m=m):
    Am = 1/(b[12]*b[34]); Bm = 1/(b[13]*b[24]); Cm = 1/(b[14]*b[23])
    al = -m*(Bm-Cm); be = m*(m*(Am-Bm)+(Am-Cm)); ga = m*(Am-Bm)+(Am-Cm)
    f = {12: al, 13: be, 23: ga, 14: -(al+be), 24: al-ga, 34: be+ga}
    return {e: f[e]/b[e] for e in f}

def sextic(b):
    p = plucker(b)
    U = p[12]*p[13]*p[23] - p[12]*p[14]*p[24] + p[13]*p[14]*p[34] - p[23]*p[24]*p[34]
    G = p[12]*p[34] - p[13]*p[24] + p[14]*p[23]
    assert sp.expand(G) == 0
    R = sp.Poly(sp.expand(U), m)
    H = sp.Poly(sp.expand(heron(p[12], p[13], p[23])), m)
    return R, H, p

def count(b, verbose=False):
    R, H, p = sextic(b)
    den = sp.ilcm(*[sp.fraction(c)[1] for c in R.all_coeffs()])
    Rz = flint.fmpz_poly([int(c*den) for c in reversed(R.all_coeffs())])
    deg = Rz.degree()
    sqf = Rz.gcd(Rz.derivative()).degree() == 0
    Hden = sp.ilcm(*[sp.fraction(c)[1] for c in H.all_coeffs()])
    Hq = flint.fmpz_poly([int(c*Hden) for c in reversed(H.all_coeffs())])
    roots = Rz.complex_roots()  # arb balls, certified isolation (squarefree)
    nreal = 0; adm = 0; hyp = 0; hv = []
    for r, mult in roots:
        if r.imag == 0:
            nreal += 1
            x = r.real
            v = Hq(flint.arb(x))
            # refine if necessary
            prec_ok = (v > 0) or (v < 0)
            assert prec_ok, "H sign not certified"
            hv.append(float(v.mid()))
            if v > 0: adm += 1
            else: hyp += 1
    # independent exact Sturm count of the real roots (sympy) must agree with the arb isolation
    assert sp.Poly(R.as_expr()*den, m).count_roots() == nreal, 'Sturm/arb mismatch'
    # m = infinity is a point of the conic too: it is a root 'at infinity' iff deg R < 6
    out = dict(deg=deg, squarefree=bool(sqf), real_roots=nreal, admissible=adm, hyperbolic=hyp,
               nonreal_pairs=(deg-nreal)//2, total_real_equilibria=8+2*adm)
    if verbose: print(json.dumps(out))
    return out

def load(path):
    d = json.load(open(path))
    return {int(k): sp.Rational(v) for k, v in d['b'].items()}

def mnmh():
    q = sp.Rational
    b0 = {(1,2): q('1.612'), (1,3): q('-4.649'), (1,4): q('-5.472'), (2,3): q('-7.504'), (2,4): q('10.05'), (3,4): q('-13.571')}
    mp = {1: 4, 2: 1, 3: 2, 4: 3}; b = {}
    for (i, k), v in b0.items():
        a, c = sorted((mp[i], mp[k])); b[10*a+c] = v
    return b

if __name__ == '__main__':
    if len(sys.argv) > 1:
        b = load(sys.argv[1])
    else:
        b = mnmh()
    count(b, verbose=True)

"""Method A (exact): competitor packings of cases 78 and 123 in an explicit tower of quadratic extensions
K_0 = Q(s) = Q[s]/(m_s),  K_i = K_{i-1}(q_i),  q_i = +sqrt(e_i) > 0,  arithmetic via python-flint fmpq_poly.

Every element is a polynomial expression in s and the q_i; all identities used are identities of REAL numbers
under the embedding s -> s0 (the case's radius, isolated below), q_i -> +sqrt(e_i(s0)).
 * zero test  : a normal form equal to 0 proves the real number is 0 (sound; we never use "nonzero normal form").
 * sign test  : arb ball evaluation (python-flint, 400 bits) whose ball excludes 0.
 * inverses   : (a + b q)^-1 = (a - b q)/(a^2 - b^2 e), valid because a^2 - b^2 e is checked nonzero in arb.
 * alpha = (3 + 3 s^2)/|det(u,v)| (density / pi): characteristic polynomial by successive norms
   (X - z)(X - zbar) down the tower, then Res_s(m_s(s), G(s,X)) (flint fmpz_mpoly), factorisation (flint),
   and the unique irreducible factor that vanishes at alpha is identified by excluding all others with arb.
Run:  python3 tower_exact.py   (writes tower_exact_output.txt-style lines to stdout and results_A.json)
Needs: python-flint >= 0.6, sympy.  CSV from /tmp/l075 (fetch_data.sh).
"""
import json, sys, os, csv, time
from fractions import Fraction
import flint
from flint import fmpq_poly, fmpz_poly, fmpq, arb, ctx, fmpz_mpoly_ctx

ctx.prec = 3000
CSV = '/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv'

# ---------------------------------------------------------------- tower arithmetic
class Tower:
    def __init__(self, m, s_ball):
        self.m = m                    # fmpq_poly, minimal polynomial of s
        self.s = s_ball               # arb enclosure of s0
        self.e = [None]               # e[i] = element of level i-1 whose sqrt is q_i
        self.qball = [None]
        self.cache = {}
    # elements: (level, value); level 0 value = fmpq_poly reduced mod m; level i value = (a, b) level i-1 elements
    def c0(self, p):
        return (0, fmpq_poly(p) % self.m)
    def const(self, q):
        return (0, fmpq_poly([fmpq(q.numerator, q.denominator) if isinstance(q, Fraction) else q]) % self.m)
    def lift(self, x, L):
        while x[0] < L:
            x = (x[0] + 1, (x, (x[0], self.zero_v(x[0]))))
        return x
    def zero_v(self, L):
        if L == 0: return fmpq_poly([])
        return ((L - 1, self.zero_v(L - 1)), (L - 1, self.zero_v(L - 1)))
    def _bin(self, x, y):
        L = max(x[0], y[0]); return self.lift(x, L), self.lift(y, L), L
    def add(self, x, y):
        x, y, L = self._bin(x, y)
        if L == 0: return (0, x[1] + y[1])
        return (L, (self.add(x[1][0], y[1][0]), self.add(x[1][1], y[1][1])))
    def neg(self, x):
        if x[0] == 0: return (0, -x[1])
        return (x[0], (self.neg(x[1][0]), self.neg(x[1][1])))
    def sub(self, x, y): return self.add(x, self.neg(y))
    def mul(self, x, y):
        x, y, L = self._bin(x, y)
        if L == 0: return (0, (x[1] * y[1]) % self.m)
        a, b = x[1]; c, d = y[1]
        e = self.e[L]
        ac = self.mul(a, c); bd = self.mul(b, d)
        ad = self.mul(a, d); bc = self.mul(b, c)
        return (L, (self.add(ac, self.mul(bd, e)), self.add(ad, bc)))
    def conj(self, x):             # q_L -> -q_L at the top level of x
        if x[0] == 0: return x
        return (x[0], (x[1][0], self.neg(x[1][1])))
    def inv(self, x):
        assert not self.contains_zero(x), "inverse of an element whose ball contains 0"
        if x[0] == 0:
            g, a, b = x[1].xgcd(self.m)   # a*x + b*m = g (constant)
            assert g.degree() == 0
            return (0, (a / g[0]) % self.m)
        a, b = x[1]
        den = self.sub(self.mul(a, a), self.mul(self.mul(b, b), self.e[x[0]]))
        di = self.inv(den)
        return (x[0], (self.mul(a, di), self.neg(self.mul(b, di))))
    def is_zero(self, x):
        if x[0] == 0: return x[1].is_zero()
        return self.is_zero(x[1][0]) and self.is_zero(x[1][1])
    def ev(self, x):
        if x[0] == 0:
            p = x[1]; acc = arb(0)
            for c in reversed(p.coeffs()):
                acc = acc * self.s + arb(c)
            return acc
        a, b = x[1]
        return self.ev(a) + self.ev(b) * self.qball[x[0]]
    def contains_zero(self, x):
        v = self.ev(x); return v.contains(0)
    def lower(self, x):
        while x[0] > 0 and self.is_zero(x[1][1]):
            x = x[1][0]
        if x[0] > 0:
            return (x[0], (self.lower_full(x[1][0], x[0] - 1), self.lower_full(x[1][1], x[0] - 1)))
        return x
    def lower_full(self, x, L):
        return self.lift(self.lower(x), L)
    def key(self, x):
        return repr(self.lower(x))
    def sqrt(self, x):
        k = self.key(x)
        if k in self.cache: return self.cache[k]
        v = self.ev(x)
        assert v > 0, "sqrt of an element not certified positive"
        L = len(self.e)
        self.e.append(self.lift(x, L - 1))
        self.qball.append(v.sqrt())
        q = (L, (self.lift(self.c0([]), L - 1), self.lift(self.c0([1]), L - 1)))
        self.cache[k] = q
        return q
    def level(self): return len(self.e) - 1

# ---------------------------------------------------------------- geometry
def stick(T, d1, d2, r3, tangent=True):
    """centre of the disc of radius r3 tangent to d1 and d2, to the left of d1->d2 (as in Fernique's lower_bound.sage).
    d = (x, y, rho) with tower elements.  Uses d3 = d1 + (N*D - W*J D)/(2 l^2),
    N = (r1+r3)^2 + l^2 - (r2+r3)^2, W = sqrt(4 (r1+r3)^2 l^2 - N^2)."""
    x1, y1, r1 = d1; x2, y2, r2 = d2
    Dx = T.sub(x2, x1); Dy = T.sub(y2, y1)
    l2 = T.add(T.mul(Dx, Dx), T.mul(Dy, Dy))
    a = T.add(r1, r3); b = T.add(r2, r3)
    N = T.sub(T.add(T.mul(a, a), l2), T.mul(b, b))
    W2 = T.sub(T.mul(T.mul(T.const(4), T.mul(a, a)), l2), T.mul(N, N))
    if tangent:
        # d1, d2 tangent: l = r1 + r2 exactly, and W = 4 sqrt(r1 r2 r3 (r1+r2+r3)) (Heron) with a CANONICAL square root
        assert T.is_zero(T.sub(l2, T.mul(T.add(r1, r2), T.add(r1, r2)))), "claimed tangency not exact"
        one = T.const(1); sv = T.c0([0, 1])
        typ = tuple(sorted('1' if T.is_zero(T.sub(r, one)) else 's' for r in (r1, r2, r3)))
        if typ == ('1', '1', '1'): root = T.sqrt(T.const(3))
        elif typ == ('1', '1', 's'): root = T.sqrt(T.c0([0, 2, 1]))                 # sqrt(s(2+s))
        elif typ == ('1', 's', 's'): root = T.mul(sv, T.sqrt(T.c0([1, 2])))        # s sqrt(1+2s)
        else: root = T.mul(T.mul(sv, sv), T.sqrt(T.const(3)))                      # s^2 sqrt(3)
        W = T.mul(T.const(4), root)
        assert T.is_zero(T.sub(T.mul(W, W), W2)), "Heron identity failed"
    else:
        W = T.sqrt(W2)
    inv2l2 = T.inv(T.mul(T.const(2), l2))
    # orientation as in sina>0 of lower_bound.sage: x3 = x1 + (cos*Dx - sin*Dy)*.., y3 = y1 + (sin*Dx + cos*Dy)*..
    x3 = T.add(x1, T.mul(T.sub(T.mul(N, Dx), T.mul(W, Dy)), inv2l2))
    y3 = T.add(y1, T.mul(T.add(T.mul(N, Dy), T.mul(W, Dx)), inv2l2))
    return (x3, y3, r3)

def flow_r9_r2(T):     # case 78 (ratio s < r2), as in work/A2_b2_flow_certificates/construct.py
    one = T.const(1); z = T.const(0); x = T.c0([0, 1])
    d0 = (z, z, one); d1 = (T.add(one, x), z, x)
    d2 = stick(T, d0, d1, x); d3 = stick(T, d2, d1, x); d4 = stick(T, d2, d3, one); d5 = stick(T, d3, d1, one)
    d6 = stick(T, d4, d5, one, False); d7 = stick(T, d0, d4, one, False)
    u = (T.sub(d6[0], d0[0]), T.sub(d6[1], d0[1])); v = (T.sub(d7[0], d5[0]), T.sub(d7[1], d5[1]))
    return [d0, d1, d2, d3, d4, d5], u, v, {'stick_pairs': 'd2:(d0,d1) d3:(d2,d1) d4:(d2,d3) d5:(d3,d1) d6=d0+u:(d4,d5) d7=d5+v:(d0,d4)'}

def flow_r2_1(T):      # case 123 (ratio s > r2)
    one = T.const(1); z = T.const(0); x = T.c0([0, 1]); two = T.const(2)
    d0 = (z, z, one); d1 = (two, z, one)
    d2 = stick(T, d0, d1, one); d3 = stick(T, d2, d1, x); d4 = stick(T, d3, d1, x); d5 = stick(T, d3, d4, x)
    d6 = stick(T, d5, d4, one, False); d7 = stick(T, d3, d5, one, False)
    u = (T.sub(d6[0], d2[0]), T.sub(d6[1], d2[1])); v = (T.sub(d7[0], d0[0]), T.sub(d7[1], d0[1]))
    return [d0, d1, d2, d3, d4, d5], u, v, {'stick_pairs': 'd2:(d0,d1) d3:(d2,d1) d4:(d3,d1) d5:(d3,d4) d6=d2+u:(d5,d4) d7=d0+v:(d3,d5)'}

# ---------------------------------------------------------------- polynomial norms
def poly_mul(T, P, Q):
    R = [T.const(0)] * (len(P) + len(Q) - 1)
    for i, a in enumerate(P):
        for j, b in enumerate(Q):
            R[i + j] = T.add(R[i + j], T.mul(a, b))
    return R

def charpoly_over_Q(T, z, m):
    """polynomial in Q[X] vanishing at z (product of conjugates down the tower, then resultant with m)."""
    L = T.level()
    P = [T.neg(T.lift(z, L)), T.lift(T.const(1), L)]           # X - z
    for lev in range(L, 0, -1):
        P = [T.lift(c, lev) for c in P]
        Pc = [T.conj(c) for c in P]
        P = poly_mul(T, P, Pc)
        # coefficients now have zero q_lev part: drop to level lev-1
        newP = []
        for c in P:
            assert T.is_zero(c[1][1]), "norm coefficient not in lower field"
            newP.append(c[1][0])
        P = newP
    # P: list of level-0 elements (fmpq_poly in s) -> bivariate resultant with m(s)
    C = fmpz_mpoly_ctx.get(('s', 'X'), 'lex')
    den = 1
    for c in P:
        den = den * c[1].denom() // flint.fmpz.gcd(den, c[1].denom()) if hasattr(flint.fmpz, 'gcd') else den
    import math
    den = 1
    for c in P:
        den = math.lcm(den, int(c[1].denom()))
    terms = {}
    for j, c in enumerate(P):
        cc = c[1] * den
        for i, a in enumerate(cc.coeffs()):
            if a != 0:
                terms[(i, j)] = int(a)
    G = C.from_dict(terms)
    md = int(m.denom()); mm = m * md
    M = C.from_dict({(i, 0): int(a) for i, a in enumerate(mm.coeffs()) if a != 0})
    R = M.resultant(G, 's')
    d = R.to_dict()
    coeffs = [0] * (max(k[1] for k in d) + 1)
    for k, v in d.items():
        coeffs[k[1]] = int(v)
    return fmpz_poly(coeffs)

def certify_factor(F, zball):
    """F in Z[X] with F(z)=0.  Factor; prove all factors but one are nonzero at z (arb); return that factor."""
    c, facs = F.factor()
    cand = []
    for f, e in facs:
        val = arb(0)
        for a in reversed(f.coeffs()):
            val = val * zball + arb(a)
        if val.contains(0):
            cand.append(f)
    assert len(cand) == 1, f"{len(cand)} candidate factors"
    return cand[0], [f.degree() for f, e in facs]

def root_isolation(f, approx):
    """exact rational isolating interval of the real root of f near approx (sympy, exact), plus root count."""
    import sympy as sp
    X = sp.Symbol('X')
    P = sp.Poly([int(a) for a in reversed(f.coeffs())], X)
    ivs = P.intervals(eps=sp.Rational(1, 10**30))
    hit = [(a, b) for (a, b), mult in ivs if a <= sp.Rational(approx) + sp.Rational(1, 10**20) and b >= sp.Rational(approx) - sp.Rational(1, 10**20)]
    return len(ivs), hit

# ---------------------------------------------------------------- main
def run(case, flowname):
    rows = {int(r['case']): r for r in csv.DictReader(open(CSV))}
    row = rows[case]
    import sympy as sp
    S = sp.Symbol('s')
    ms = sp.Poly(sp.sympify(row['minpoly s'].replace('^', '**')), S)
    mr = sp.Poly(sp.sympify(row['minpoly r'].replace('^', '**').replace('r', 's')), S)
    out = {'case': case, 'flow': flowname}
    for name, P, approx in (('s', ms, row['s']), ('r', mr, row['r'])):
        fz = fmpz_poly([int(a) for a in reversed(P.all_coeffs())])
        c, fac = fz.factor()
        irreducible = (len(fac) == 1 and fac[0][1] == 1)
        sp_irred = len(sp.factor_list(P.as_expr())[1]) == 1 and sp.factor_list(P.as_expr())[1][0][1] == 1
        nroots, hit = root_isolation(fz, sp.Rational(approx))
        # pick the isolating interval containing the csv value to 6 digits
        ivs = sp.Poly(P.as_expr(), S).intervals(eps=sp.Rational(1, 10**40))
        sel = [(a, b) for (a, b), mlt in ivs if abs(float((a + b) / 2) - float(approx)) < 5e-6]
        assert len(sel) == 1
        a, b = sel[0]
        out[name] = {'minpoly': str(P.as_expr()).replace('s', name), 'irreducible_flint': irreducible, 'irreducible_sympy': sp_irred,
                     'real_roots': len(ivs), 'isolating_interval': [str(a), str(b)], 'approx': sp.N((a + b) / 2, 35).__str__()}
        print(f"case {case}: {name} minpoly {out[name]['minpoly']}  irreducible(flint,sympy)=({irreducible},{sp_irred})  "
              f"{len(ivs)} real roots; isolating interval width {float(b - a):.1e}, {name} ~ {out[name]['approx']}")
    a, b = out['s']['isolating_interval']
    a = sp.Rational(a); b = sp.Rational(b)
    s_ball = (arb(fmpq(int(a.p), int(a.q))) + arb(fmpq(int(b.p), int(b.q)))) / 2
    s_ball = arb(s_ball.mid(), float((b - a) / 2) * 1.0000001 + 1e-60)
    s_ball = arb.union(arb(fmpq(int(a.p), int(a.q))), arb(fmpq(int(b.p), int(b.q))))
    # refine: the flint root enclosure (3000 bits) that lies inside the exact sympy isolating interval
    fz = fmpz_poly([int(c) for c in reversed(ms.all_coeffs())])
    cands = [z.real for z, mlt in fz.complex_roots() if z.imag.contains(0) and arb.union(z.real, z.real).overlaps(s_ball)]
    assert len(cands) == 1 and s_ball.contains(cands[0])
    s_ball = cands[0]
    print(f"  s enclosure radius < 1e-{int(-float(s_ball.rad().log())/2.3026) if s_ball.rad()>0 else 999} (flint, inside the sympy isolating interval)")
    m = fmpq_poly([fmpq(int(c)) for c in reversed(ms.all_coeffs())])
    T = Tower(m, s_ball)
    discs, u, v, meta = (flow_r9_r2 if flowname == 'r9-r2' else flow_r2_1)(T)
    out['tower_levels'] = T.level()
    out['tower_e'] = [None] + [str(T.ev(e)) for e in T.e[1:]]
    print(f"  tower: {T.level()} quadratic extensions over Q(s); sticks: {meta['stick_pairs']}")
    # ---------- lattice and translate range
    det = T.sub(T.mul(u[0], v[1]), T.mul(u[1], v[0]))
    detb = T.ev(det)
    sgn = 1 if detb > 0 else -1
    assert detb > 0 or detb < 0
    absdet = det if sgn > 0 else T.neg(det)
    g11 = T.ev(T.add(T.mul(u[0], u[0]), T.mul(u[1], u[1]))); g22 = T.ev(T.add(T.mul(v[0], v[0]), T.mul(v[1], v[1])))
    g12 = T.ev(T.add(T.mul(u[0], v[0]), T.mul(u[1], v[1])))
    lam_min = arb(min(g11.lower(), g22.lower())) - abs(g12).upper()     # Gershgorin: |k u + l v|^2 >= lam_min (k^2 + l^2)
    assert lam_min > 0
    pts = [(T.ev(d[0]), T.ev(d[1])) for d in discs]
    Dmax = max(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2).sqrt().upper() for p in pts for q in pts)
    reach = arb(Dmax) + 2                       # |w| > reach  =>  |p_j + w - p_i| > 2 >= rho_i + rho_j
    K = int(float((reach ** 2 / lam_min).sqrt().upper())) + 1
    print(f"  lattice: lambda_min(Gram) >= {float(lam_min.lower()):.4f}, max|p_i-p_j| <= {float(Dmax):.4f} -> translates |k|,|l| <= {K}")
    contacts = []; positive = 0; checked = 0; min_pos = None; zero_by_charpoly = []
    for i, di in enumerate(discs):
        for j, dj in enumerate(discs):
            for k in range(-K, K + 1):
                for l in range(-K, K + 1):
                    if i == j and k == 0 and l == 0: continue
                    if (k * k + l * l) * lam_min > reach ** 2 and not ((k * k + l * l) * lam_min).contains(reach ** 2):
                        continue
                    wx = T.add(T.mul(T.const(k), u[0]), T.mul(T.const(l), v[0]))
                    wy = T.add(T.mul(T.const(k), u[1]), T.mul(T.const(l), v[1]))
                    dx = T.sub(T.add(dj[0], wx), di[0]); dy = T.sub(T.add(dj[1], wy), di[1])
                    rr = T.add(di[2], dj[2])
                    g = T.sub(T.add(T.mul(dx, dx), T.mul(dy, dy)), T.mul(rr, rr))
                    checked += 1
                    if T.is_zero(g):
                        contacts.append((i, j, k, l))
                    elif T.ev(g).contains(0):
                        # exact zero certificate: g is a root of its char poly F; every irreducible factor of F
                        # other than X is proved nonzero at the arb ball of g, hence g = 0.
                        F = charpoly_over_Q(T, g, m)
                        f, degs = certify_factor(F, T.ev(g))
                        assert f.degree() == 1 and f.coeffs()[0] == 0, "zero certificate failed"
                        contacts.append((i, j, k, l)); zero_by_charpoly.append((i, j, k, l, F.degree()))
                    else:
                        gb = T.ev(g)
                        assert gb > 0, f"pair {(i, j, k, l)} not certified: {gb}"
                        positive += 1
                        if min_pos is None or gb.lower() < min_pos: min_pos = gb.lower()
    ncont = len(contacts) // 2
    print(f"  packing check: {checked} ordered (i,j,w) pairs in range; exact contacts (normal form 0): {len(contacts)} ordered = {ncont} per cell; "
          f"{positive} certified positive (arb), min squared gap > {float(min_pos):.3e}; overlaps: 0")
    print(f"  contacts whose normal form was not 0 and were proved = 0 by the charpoly/factor certificate: {len(zero_by_charpoly)} ordered {zero_by_charpoly}")
    out['packing'] = {'checked_ordered_pairs': checked, 'exact_contacts_ordered': len(contacts), 'contacts_per_cell': ncont, 'zero_by_charpoly': zero_by_charpoly,
                      'certified_positive': positive, 'min_sq_gap_lower': str(min_pos), 'translate_range_K': K,
                      'contacts': [c for c in contacts if (c[0] < c[1]) or (c[0] == c[1] and (c[2], c[3]) > (0, 0))]}
    # ---------- density
    num = T.add(T.const(3), T.mul(T.const(3), T.mul(T.c0([0, 1]), T.c0([0, 1]))))
    alpha = T.mul(num, T.inv(absdet))
    ab = T.ev(alpha)
    pi = arb.pi()
    dens = ab * pi
    print(f"  density/pi alpha in {ab.str(30)};  density in {dens.str(25)}")
    t0 = time.time()
    F = charpoly_over_Q(T, alpha, m)
    print(f"  char poly of alpha over Q: degree {F.degree()} ({time.time() - t0:.1f}s)")
    f, degs = certify_factor(F, ab)
    if f.coeffs()[-1] < 0: f = -f
    print(f"  factor degrees {degs}; minimal polynomial of alpha has degree {f.degree()}")
    # rigorous: the arb enclosure of alpha lies in a sympy isolating interval of f's real roots
    import sympy as sp
    X = sp.Symbol('X')
    P = sp.Poly([int(a) for a in reversed(f.coeffs())], X)
    ivs = P.intervals(eps=sp.Rational(1, 10**35))
    lo = sp.Rational(str(ab.lower().str(60, radius=False))) if False else None
    sel = []
    for (a1, b1), mult in ivs:
        A = arb.union(arb(fmpq(int(a1.p), int(a1.q))), arb(fmpq(int(b1.p), int(b1.q))))
        if A.overlaps(ab): sel.append((a1, b1))
    assert len(sel) == 1
    a1, b1 = sel[0]
    print(f"  alpha isolated: sympy interval [{sp.N(a1, 36)}, {sp.N(b1, 36)}] (width {float(b1 - a1):.1e}), unique real root of the minpoly overlapping the arb ball; f has {len(ivs)} real roots")
    out['alpha'] = {'minpoly': str(P.as_expr()), 'degree': f.degree(), 'charpoly_degree': F.degree(), 'factor_degrees': degs,
                    'isolating_interval': [str(a1), str(b1)], 'arb': ab.str(40), 'real_roots_of_minpoly': len(ivs)}
    out['density_arb'] = dens.str(30)
    out['density_lower_rational_from_interval'] = None
    # rational lower bound of density: pi_lower * a1  (a1 = left end of isolating interval, alpha >= a1)
    pi_low = Fraction(314159265358979323846264338327950288419716939937510, 10**50)
    out['density_lower_rational'] = str(pi_low * Fraction(int(a1.p), int(a1.q)))
    out['density_lower_float'] = float(pi_low * Fraction(int(a1.p), int(a1.q)))
    detF = charpoly_over_Q(T, absdet, m)
    fdet, ddeg = certify_factor(detF, T.ev(absdet))
    out['abs_det'] = {'minpoly': str(sp.Poly([int(a) for a in reversed(fdet.coeffs())], X).as_expr()), 'degree': fdet.degree(), 'arb': T.ev(absdet).str(40)}
    print(f"  |det(u,v)| = cell area: minimal polynomial degree {fdet.degree()}, value {T.ev(absdet).str(30)}")
    # coordinates numerically (for the written proof)
    out['centres_numeric'] = [[T.ev(d[0]).str(30, radius=False), T.ev(d[1]).str(30, radius=False), ('1' if T.is_zero(T.sub(d[2], T.const(1))) else 's')] for d in discs]
    out['u_numeric'] = [T.ev(u[0]).str(30, radius=False), T.ev(u[1]).str(30, radius=False)]
    out['v_numeric'] = [T.ev(v[0]).str(30, radius=False), T.ev(v[1]).str(30, radius=False)]
    return out

if __name__ == '__main__':
    res = {}
    for case, flow in ((78, 'r9-r2'), (123, 'r2-1')):
        t0 = time.time()
        res[case] = run(case, flow)
        print(f"  [case {case} done in {time.time() - t0:.1f}s]")
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results_A.json'), 'w'), indent=1)
    print("checked 2 competitor packings (cases 78, 123)")

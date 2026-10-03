#!/usr/bin/env python3
"""Red-team independent rigorous steady-state check (2026-10-02) for PS-L021 F02 (S1, S2, S3).

Method (Wiener-Hopf / spectral factorisation on the lattice; different from the discovery agent's truncated
monotone Lindley iteration with a Kingman tail bound):

Let X = V - U take values in (1/L)Z with gcd of the integer support equal to 1, Y = L X with
P(Y = j) = p_j, j in {-a,...,b}, E[Y] < 0.  With W_0 = 0, W_n =_d max_{0<=k<=n} S_k increases to
W =_d M = sup_k S_k.  Wiener-Hopf: z^a (1 - P(z)) = (1 - H_+(z)) * z^a (1 - H_-(z)), with H_+ the
(defective) strict ascending ladder-height gf (a polynomial of degree b, H_+(0) = 0) and H_- the proper weak
descending ladder-height gf (support {-a..0}).  1 - H_+ has no zeros in |z| <= 1; z^a(1 - H_-) has no zeros in
|z| > 1.  Hence the b zeros zeta_1..zeta_b of D(z) = z^a(1 - P(z)) in |z| > 1 are the zeros of 1 - H_+ and

    E[z^{L W}] = (1 - H_+(1)) / (1 - H_+(z)) = prod_i (zeta_i - 1) / (zeta_i - z).

With beta_i = 1/(zeta_i - 1):  log E[(1+w)^{LW}] = sum_m (P_m / m) w^m, P_m = sum_i beta_i^m, which gives
the factorial moments, then raw moments via Stirling numbers of the 2nd kind, then E[W^k] = E[(LW)^k] / L^k.

Rigour: (i) all roots of R(z) = D(z)/(z-1) (integer coefficients) are isolated by Arb
(flint.fmpz_poly.complex_roots, certified isolating balls); (ii) INDEPENDENTLY, the same root approximations
are certified by an exact-integer Gerschgorin test on the Smith companion matrix diag(z_i) - W 1^T (whose
characteristic polynomial is R/lc): disks |z - z_i| <= N |W_i|, W_i = R(z_i)/(lc prod_{j!=i}(z_i - z_j)),
pairwise disjoint => exactly one root in each; each disk is classified as inside/outside the unit circle
exactly; (iii) moments are evaluated in Arb ball arithmetic from BOTH sets of enclosures; (iv) the number of
roots outside the unit circle must equal b (Rouche count) - checked.
"""
import json
import sys
import time
from fractions import Fraction as Fr
from math import gcd, comb

import flint
from flint import fmpz_poly, acb, arb, fmpq, ctx

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rt_transient_spitzer import pmf, F0, Fu, increment_law  # noqa: E402

HERE = __file__.rsplit('/', 1)[0]
KMAX = 4


def lcm(a, b):
    return a // gcd(a, b) * b


def lattice_walk(F, G):
    X = increment_law(F, G)
    L0 = 1
    for x in X:
        L0 = lcm(L0, x.denominator)
    Y = {int(x * L0): p for x, p in X.items()}
    d = 0
    for j in Y:
        d = gcd(d, abs(j))
    Y = {j // d: p for j, p in Y.items()}
    L = Fr(L0, d)
    assert sum(Y.values()) == 1
    return Y, L


def wh_polynomial(Y):
    a = -min(Y)
    b = max(Y)
    assert a >= 1 and b >= 1
    den = 1
    for p in Y.values():
        den = lcm(den, p.denominator)
    # D(z) = z^a - sum_j p_j z^{j+a}, scaled by den -> integer coefficients
    c = [Fr(0)] * (a + b + 1)
    c[a] += 1
    for j, p in Y.items():
        c[j + a] -= p
    ci = [int(x * den) for x in c]
    assert all(Fr(v) == x * den for v, x in zip(ci, c))
    D = fmpz_poly(ci)
    q, r = divmod(D, fmpz_poly([-1, 1]))
    assert r == 0, 'z=1 must be a root of D'
    drift = sum(j * p for j, p in Y.items())
    assert drift < 0
    return D, q, a, b


def to_fr(x):
    """exact Fraction of an exact (dyadic) arb midpoint"""
    m, e = x.mid().man_exp()
    m, e = int(m), int(e)
    return Fr(m) * (Fr(2) ** e)


def isqrt_up(fr):
    """rational upper bound for sqrt(fr), fr >= 0 Fraction"""
    from math import isqrt
    n, d = fr.numerator, fr.denominator
    # sqrt(n/d) = sqrt(n*d)/d <= (isqrt(n*d)+1)/d
    s = isqrt(n * d)
    if s * s == n * d:
        return Fr(s, d)
    return Fr(s + 1, d)


def gerschgorin_certify(R, mids, sbits=220):
    """Exact-integer Gerschgorin (Smith) certification of approximate roots `mids` (list of acb) of the integer
    polynomial R.  Returns (ok, list of (z_i as Fraction pair, r_i upper bound Fraction))."""
    coeffs = [int(c) for c in R.coeffs()]
    N = len(coeffs) - 1
    assert len(mids) == N
    Dsc = 1 << sbits
    Z = []
    for z in mids:
        xr = round(to_fr(z.real) * Dsc)
        xi = round(to_fr(z.imag) * Dsc)
        Z.append((int(xr), int(xi)))
    assert len(set(Z)) == N, 'approximations must be distinct'
    lc = coeffs[N]
    radii = []
    for i, (X, Yi) in enumerate(Z):
        # homogenised Horner: H = sum_t c_t Z^t D^{N-t}
        hr, hi = coeffs[N], 0
        Dp = 1
        for t in range(N - 1, -1, -1):
            Dp *= Dsc
            hr, hi = hr * X - hi * Yi + coeffs[t] * Dp, hr * Yi + hi * X
        pr, pi = 1, 0
        for j, (Xj, Yj) in enumerate(Z):
            if j == i:
                continue
            ar, ai = X - Xj, Yi - Yj
            pr, pi = pr * ar - pi * ai, pr * ai + pi * ar
        # W_i = H / (Dsc * lc * P_i);  |W_i|^2 = |H|^2 / (Dsc^2 lc^2 |P|^2)
        W2 = Fr(hr * hr + hi * hi, (Dsc * Dsc) * (lc * lc) * (pr * pr + pi * pi))
        radii.append(N * isqrt_up(W2))
    zf = [(Fr(X, Dsc), Fr(Yi, Dsc)) for X, Yi in Z]
    ok = True
    for i in range(N):
        for j in range(i + 1, N):
            dx = zf[i][0] - zf[j][0]
            dy = zf[i][1] - zf[j][1]
            if dx * dx + dy * dy <= (radii[i] + radii[j]) ** 2:
                ok = False
    return ok, zf, radii


def classify_exact(zf, radii):
    """+1 outside unit circle, -1 inside, 0 undecided (disk meets the circle)"""
    out = []
    for (x, y), r in zip(zf, radii):
        m2 = x * x + y * y
        if m2 > (1 + r) ** 2:
            out.append(1)
        elif r < 1 and m2 < (1 - r) ** 2:
            out.append(-1)
        else:
            out.append(0)
    return out


def stirling2(n, k):
    S = [[0] * (n + 1) for _ in range(n + 1)]
    S[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            S[i][j] = j * S[i - 1][j] + S[i - 1][j - 1]
    return S[n][k]


def moments_from_roots(outside_balls, L, K=KMAX):
    """outside_balls: list of acb enclosing the zeros outside the unit circle (with repetition for multiplicity).
    Returns list of arb enclosures of E[W^k], k = 0..K (W in original time units)."""
    one = acb(1)
    betas = [one / (z - one) for z in outside_balls]
    P = [None] + [sum((bb ** m for bb in betas), acb(0)) for m in range(1, K + 1)]
    ell = [acb(0)] + [P[m] / m for m in range(1, K + 1)]
    g = [acb(1)] + [acb(0)] * K
    for r in range(1, K + 1):
        s = acb(0)
        for m in range(1, r + 1):
            s += m * ell[m] * g[r - m]
        g[r] = s / r
    fact = [g[r] * arb.fac_ui(r) for r in range(K + 1)]  # factorial moments E[(LW)_r]
    res = []
    for k in range(K + 1):
        raw = acb(0)
        for r in range(k + 1):
            raw += stirling2(k, r) * fact[r]
        # imaginary part must contain 0
        assert raw.imag.contains(0), ('imag part excludes 0', raw)
        res.append(raw.real / (arb(fmpq(L.numerator, L.denominator)) ** k))
    return res


def analyse(name, F, G, prec_bits=256):
    t0 = time.time()
    Y, L = lattice_walk(F, G)
    D, R, a, b = wh_polynomial(Y)
    ctx.prec = prec_bits
    roots = R.complex_roots()
    mult_total = sum(m for _, m in roots)
    assert mult_total == R.degree()
    simple = all(m == 1 for _, m in roots)
    # Arb classification
    arb_out, arb_in, arb_und = [], 0, 0
    for z, m in roots:
        if z.abs_lower() > 1:
            arb_out += [z] * m
        elif z.abs_upper() < 1:
            arb_in += m
        else:
            arb_und += m
    # independent Gerschgorin certification (exact integers)
    mids = [z.mid() for z, _ in roots]
    g_ok, zf, radii = gerschgorin_certify(R, mids) if simple else (False, None, None)
    cls = classify_exact(zf, radii) if g_ok else None
    g_out_balls = []
    if g_ok:
        for (x, y), r, c in zip(zf, radii, cls):
            if c == 1:
                rr = fmpq(r.numerator, r.denominator)
                g_out_balls.append(acb(arb(fmpq(x.numerator, x.denominator), rr),
                                       arb(fmpq(y.numerator, y.denominator), rr)))
    mom_arb = moments_from_roots(arb_out, L)
    mom_ger = moments_from_roots(g_out_balls, L) if g_ok else None
    info = {
        'name': name, 'L': str(L), 'a': a, 'b': b, 'deg_R': R.degree(), 'roots_simple': simple,
        'arb_outside': len(arb_out), 'arb_inside': arb_in, 'arb_undecided': arb_und,
        'rouche_count_ok': len(arb_out) == b and arb_in == a - 1 and arb_und == 0,
        'gerschgorin_disjoint': g_ok,
        'gerschgorin_outside': (cls.count(1) if cls else None), 'gerschgorin_inside': (cls.count(-1) if cls else None),
        'gerschgorin_undecided': (cls.count(0) if cls else None),
        'max_gerschgorin_radius': (float(max(radii)) if radii else None),
        'moments_arb': {k: [str(mom_arb[k].lower()), str(mom_arb[k].upper())] for k in range(1, KMAX + 1)},
        'moments_gerschgorin': ({k: [str(mom_ger[k].lower()), str(mom_ger[k].upper())] for k in range(1, KMAX + 1)}
                                if mom_ger else None),
        'seconds': round(time.time() - t0, 2),
    }
    return info, mom_arb, mom_ger


def main():
    certs = {c['id']: c for c in json.load(open(
        HERE + '/../findings/F01_transient-counterexamples-k2-k4/certificates.json'))['certificates']}
    c1, c3 = certs['C1'], certs['C3a']
    G12 = pmf(c1['G'])
    G3 = pmf(c3['G'])
    c2v, M12, M3 = Fr('1/10'), Fr('6/5'), Fr('7/5')
    laws = {
        'C1C2/F0': (F0(c2v), G12), 'C1C2/Fu': (Fu(c2v, M12), G12),
        'C1C2/F_A': (pmf(c1['F']), G12), 'C1C2/F_B': (pmf(certs['C2']['F']), G12),
        'C3/F0': (F0(c2v), G3), 'C3/Fu': (Fu(c2v, M3), G3), 'C3/F_C': (pmf(c3['F']), G3),
    }
    infos, enc = {}, {}
    for name, (F, G) in laws.items():
        info, ma, mg = analyse(name, F, G)
        infos[name] = info
        # combine: intersection of both rigorous enclosures (both must be valid)
        comb_enc = {}
        for k in range(1, KMAX + 1):
            lo_a, hi_a = to_fr(ma[k].lower()), to_fr(ma[k].upper())
            if mg is not None:
                lo_g, hi_g = to_fr(mg[k].lower()), to_fr(mg[k].upper())
                assert max(lo_a, lo_g) <= min(hi_a, hi_g), ('enclosures disagree', name, k)
            comb_enc[k] = (lo_a, hi_a)
        enc[name] = comb_enc
        print(f"{name}: L={info['L']} a={info['a']} b={info['b']} deg={info['deg_R']} simple={info['roots_simple']} "
              f"outside(arb)={info['arb_outside']} inside={info['arb_inside']} undecided={info['arb_undecided']} "
              f"Rouche_ok={info['rouche_count_ok']} | Gerschgorin disjoint={info['gerschgorin_disjoint']} "
              f"out/in/und={info['gerschgorin_outside']}/{info['gerschgorin_inside']}/{info['gerschgorin_undecided']} "
              f"max r={info['max_gerschgorin_radius']:.2e} ({info['seconds']} s)")
        for k in range(1, KMAX + 1):
            print(f"    E[W^{k}] in [{float(comb_enc[k][0]):.15f}, {float(comb_enc[k][1]):.15f}]  "
                  f"width {float(comb_enc[k][1] - comb_enc[k][0]):.1e}")
        sys.stdout.flush()

    # The F02 claims
    checks = []

    def gt(left, right, k, label):
        lo_left = enc[left][k][0]
        hi_right = enc[right][k][1]
        ok = lo_left > hi_right
        margin = lo_left - hi_right
        rel = margin / hi_right
        checks.append({'claim': label, 'k': k, 'left': left, 'right': right, 'ok': ok,
                       'lower_left': float(lo_left), 'upper_right': float(hi_right),
                       'margin': float(margin), 'rel_margin': float(rel)})
        print(f"{label} k={k}: lower E[W({left})^k] = {float(lo_left):.13f} > upper E[W({right})^k] = "
              f"{float(hi_right):.13f}: {ok}  (margin {float(margin):.4e}, rel {float(rel):.3%})")

    for k in (2, 3, 4):
        gt('C3/F_C', 'C3/F0', k, 'S1 upper side')
    gt('C1C2/Fu', 'C1C2/F_B', 2, 'S2 lower side')
    gt('C1C2/Fu', 'C1C2/F_A', 2, 'S3 lower side')
    # the "not violated" remarks of F02
    for k in (3, 4):
        for f in ('C1C2/F_A', 'C1C2/F_B'):
            gt(f, 'C1C2/Fu', k, 'F02 remark: lower side NOT violated')
    for k in (2, 3, 4):
        for pair in (('C1C2/F0', 'C1C2/Fu'), ('C3/F0', 'C3/Fu')):
            gt(pair[0], pair[1], k, 'F02 remark: E[W(F0)^k] > E[W(Fu)^k]')
    for f, f0 in (('C3/F_C', 'C3/F0'), ('C1C2/F_A', 'C1C2/F0')):
        gt(f, f0, 1, 'F02 remark: k=1 failure (F beats F0)')

    # compare with the discovery agent's enclosures (verify_steady_state.out), as floats
    agent = {
        'C1C2/F0': {1: (1.0699768375352745, 1.0699768375352827), 2: (3.2127247999527855, 3.2127247999538593),
                    3: (14.282233782183647, 14.282233782344303), 4: (84.34835788481631, 84.34835791056362)},
        'C1C2/Fu': {1: (1.1370888252444142, 1.13708882524442), 2: (3.1907394376839604, 3.190739437684707),
                    3: (13.285785750408355, 13.285785750518592), 4: (73.73943134760923, 73.73943136518919)},
        'C1C2/F_A': {1: (1.116759741802847, 1.116759741802848), 2: (3.1884567437566362, 3.188456743756683),
                     3: (13.463092038240417, 13.463092038242664), 4: (75.75935927944053, 75.75935927955578)},
        'C1C2/F_B': {1: (1.0592636585503516, 1.059263658550355), 2: (3.1379923842757638, 3.1379923842760835),
                     3: (13.592412166668899, 13.592412166710892), 4: (78.41926224501552, 78.41926225146939)},
        'C3/F0': {1: (0.6290586332324399, 0.6290586332324406), 2: (1.30907613621477, 1.3090761362147987),
                  3: (3.925127052275738, 3.9251270522771478), 4: (15.616971140327315, 15.616971140407045)},
        'C3/Fu': {1: (0.626829105532542, 0.6268291055325432), 2: (0.976824854152616, 0.976824854152679),
                  3: (2.2581652595145165, 2.258165259518224), 4: (6.957691268264655, 6.957691268500689)},
        'C3/F_C': {1: (0.6358454176407671, 0.635845417640768), 2: (1.3148952192935135, 1.3148952192935561),
                   3: (3.938483006079574, 3.9384830060818814), 4: (15.650014947173657, 15.650014947313068)},
    }
    agree = True
    rows = []
    for name, d in agent.items():
        for k, (lo, hi) in d.items():
            mid = (enc[name][k][0] + enc[name][k][1]) / 2
            inside = (lo - 1e-12 * abs(lo)) <= float(mid) <= (hi + 1e-12 * abs(hi))
            agree &= inside
            rows.append((name, k, float(mid), lo, hi, inside))
    print('Agent enclosures (as printed floats) contain our certified midpoints (rel. slack 1e-12):', agree)
    for r in rows:
        if not r[5]:
            print('   MISMATCH', r)
    out = {'per_law': infos,
           'enclosures': {n: {k: [str(v[0]), str(v[1])] for k, v in e.items()} for n, e in enc.items()},
           'checks': checks, 'agent_enclosures_contain_our_midpoints': agree,
           'python_flint_version': flint.__version__}
    json.dump(out, open(HERE + '/rt_steady_state_wh.json', 'w'), indent=1)
    allok = all(c['ok'] for c in checks) and all(i['rouche_count_ok'] and i['gerschgorin_disjoint'] and
                                                 i['gerschgorin_undecided'] == 0 for i in infos.values())
    print('ALL STEADY-STATE RED-TEAM CHECKS PASSED:', allok)
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())

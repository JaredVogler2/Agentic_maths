#!/usr/bin/env python3
"""PS-L023, strip n1 = 2, gamma1 = gamma2 (normalised to 1): checks for PROOF_STRIP2.md.

Usage: python3 verify_strip2.py sym            (symbolic identities + positivity certificates)
       python3 verify_strip2.py exact N SETS   (exact rational checks, n2 <= N, SETS random parameter sets per class)
       python3 verify_strip2.py dp NDP         (agreement with the red team's independent optimal DP, n2 <= NDP)
       python3 verify_strip2.py neg            (negative controls)
Every check prints how many objects it examined and the number of failures.
"""
import sys, os, random, pickle, itertools
import sympy as sp
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from derive import B_affine, Lseq, a, b, n, X, beta_ab, prod, add  # noqa: E402

c0, c1 = b / a, (b + 1) / (a + 1)
R2, S2, SDEV2, P2 = B_affine(2)
L2 = Lseq(2)
KT = sp.expand(sp.numer(sp.together(S2)))          # kappa-tilde(n), polynomial
m = n - 1
F = b * (a - b) / a
DSTAR = F / (a * (m + b - 1) + b)                   # F08's D*(n-1)
Dm, Zp, Lm2, c = sp.symbols('Dm Zp Lm2 c')
FAIL = 0


def chk(name, ok, count=1):
    global FAIL
    if not ok:
        FAIL += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if count == 1 else '  [%d objects]' % count))


def nonneg_poly(expr, subs, vars_):
    Q = sp.expand(sp.numer(sp.together(expr.subs(subs))))
    p = sp.Poly(Q, *vars_)
    terms = p.terms()
    return len(terms), sum(1 for _, cf in terms if cf < 0), p


def sym():
    t, k, u, w, s = sp.symbols('t k u w s', positive=True)
    cc, mm, Lprev = sp.symbols('cc mm Lprev', positive=True)
    # F3 (shift in c) and F4 (Lam_b closed form): induction-step identities with Lam_c(m-1) = Lprev free
    Lc_m = mm / (mm + cc) * (Lprev + b / (b + mm - 1))
    Y = lambda Lcm, M: ((cc + 1 - b) * Lcm + b * M / (cc + 1)) / (M + cc + 1)
    Yprev = Y(Lprev, mm - 1)
    chk('F3 step: Y(m) = m/(m+c+1) (Y(m-1) + b/(b+m-1))',
        sp.simplify(Y(Lc_m, mm) - mm / (mm + cc + 1) * (Yprev + b / (b + mm - 1))) == 0)
    chk('F3 base: Y(0) = 0', sp.simplify(Y(0, 0)) == 0)
    chk('F4: m/(m+b) satisfies the Lam_b recursion',
        sp.simplify(mm / (mm + b) - mm / (mm + b) * ((mm - 1) / (mm - 1 + b) + b / (b + mm - 1))) == 0)
    # F2 (product of independent beta_c, beta_d) via Mellin transforms E S^z
    z, d = sp.symbols('z d', positive=True)
    mel = lambda cc_: cc_ / (cc_ + z)
    chk('F2: Mellin of (c beta_d - d beta_c)/(c-d) = Mellin(beta_c) Mellin(beta_d)',
        sp.simplify((cc * mel(d) - d * mel(cc)) / (cc - d) - mel(cc) * mel(d)) == 0)
    # Beta(alpha,k) mixture representation, k = 1..4, via Mellin E S^z = (alpha)_z-ratio
    ok = True
    for kk in range(1, 5):
        mix = beta_ab(a, kk)
        lhs = sum(v * mel(cf) for cf, v in mix.items())
        rhs = sp.prod([(a + i) / (a + i + z) for i in range(kk)])   # E S^z for Beta(a,k) at integer-shift form
        ok &= sp.simplify(lhs - rhs) == 0
    chk('Beta(a,k) = signed mixture of beta_{a+i} (Mellin), k = 1..4', ok, 4)
    # S_dev mixture for n1 = 2: Mellin of p*P_K1 computed directly
    pz = lambda kk: sp.prod([(a + i) / (a + i + z) for i in range(kk)])
    # E[(p P_K1)^z] = sum_k binom(2,k) E[p^{k+z}(1-p)^{2-k}] E[P_k^z],  p ~ beta_b
    def Epow(kk):
        # E[p^{k+z} (1-p)^{2-k}] for p ~ Beta(b,1): b * B(b+k+z, 3-k)
        return b * sp.gamma(b + kk + z) * sp.gamma(3 - kk) / sp.gamma(b + 3 + z)
    direct = sum(sp.binomial(2, kk) * Epow(kk) * pz(kk) for kk in range(3))
    mixm = sum(v * mel(cf) for cf, v in SDEV2.items())
    chk('S_dev(n1=2) mixture: Mellin transform matches the direct law of p*P_K1',
        sp.simplify(sp.gammasimp(direct - mixm)) == 0)
    # recurrence identity for Z_c(n) = B(2,n) - c L(2), both c0 and c1 (and generic c)
    LamN1 = (n - 1) / (n - 1 + a) * (Lm2 + b / (b + n - 2))
    Zn = R2 + S2 * LamN1 - c * L2
    Zn1 = R2.subs(n, n - 1) + S2.subs(n, n - 1) * Lm2 - c * L2
    KTm = KT.subs(n, n - 1)
    lhs = (n + a + 1) * (n + b + 1) * KTm * Zn - (n - 1) * (n + b + 1) * KT * Zn1
    lhs = sp.together(lhs)
    chk('recurrence LHS is independent of Lam(n-2) (generic c)', sp.simplify(sp.diff(lhs, Lm2)) == 0)
    sig = sp.factor(sp.together(lhs.subs(Lm2, 0)))
    sig0 = sp.factor(sig.subs(c, c0))
    ell = a**2 * b + a**2 * n + a**2 - a * b**2 - a * b * n - 2 * a * b - a * n + a - 2 * b - 2 * n
    chk('sigma0(n) = 2 b (a-b) ell(n)', sp.simplify(sig0 - 2 * b * (a - b) * ell) == 0)
    sig1 = sp.factor(sig.subs(c, c1))
    pickle.dump(dict(sig1=sig1, sig0=sig0), open(os.path.join(HERE, 'sig.pkl'), 'wb'))
    negsig1 = sp.factor(-sig1 * (a + 1)**2 * (b + 1) * (b + 2) / (2 * (a - b)))
    chk('sigma1 = -2(a-b) N1(n)/((a+1)^2(b+1)(b+2)) with N1 polynomial', sp.denom(sp.together(negsig1)) == 1)
    # kappa-tilde facts
    A2, A1, A0 = [sp.expand(KT).coeff(n, i) for i in (2, 1, 0)]
    chk('kt(0) = ab(a+1)(b+1)(a-b-1)', sp.simplify(A0 - a * b * (a + 1) * (b + 1) * (a - b - 1)) == 0)
    chk('kt leading coeff = (a-1)(a(a-b-1)-2)', sp.simplify(A2 - (a - 1) * (a * (a - b - 1) - 2)) == 0)
    tot, neg, _ = nonneg_poly(-A1, {a: 1 + w, b: 1 + w + t}, (w, t))
    chk('a<b, a>=1: -A1 has nonneg coefficients (a=1+w, b=a+t)  [%d terms, %d neg]' % (tot, neg), neg == 0)
    tot, neg, _ = nonneg_poly(-ell, {b: a + t, n: k + 1}, (a, t, k))
    chk('a<b: -ell(n) >= 0 for n >= 1 (b=a+t, n=k+1)  [%d terms, %d neg]' % (tot, neg), neg == 0)
    # affine relation, beta and H0@D*
    lam = m * (Dm + c0) / (b + m)
    H0 = sp.together(c0 * L2 - R2 - S2 * lam)
    beta = sp.factor(sp.diff(H0, Dm))
    chk('beta(n) = -(n-1) kt(n) / ((a+n)(a+n+1)(b+n-1)(a-b-1)(a-b-2))',
        sp.simplify(beta + (n - 1) * KT / ((a + n) * (a + n + 1) * (b + n - 1) * (a - b - 1) * (a - b - 2))) == 0)
    H0s = sp.factor(H0.subs(Dm, DSTAR))
    P0 = sp.factor(sp.numer(H0s) / (-b * (a - b)))
    den_expected = a * (a + n) * (b + n) * (a - b - 2) * (a - b - 1) * (a + n + 1) * (b + n - 1) * (b + n + 1) * (a * b + a * n - 2 * a + b)
    chk('H0@D* = -b(a-b) P0 / den with the stated den', sp.simplify(H0s - (-b * (a - b) * P0) / den_expected) == 0)
    tot, neg, _ = nonneg_poly(P0, {b: a + t, n: k + 2}, (a, t, k))
    chk('CERT-LT: P0(a, a+t, k+2) has only nonneg coefficients  [%d terms, %d neg]' % (tot, neg), neg == 0)
    # region a >= b+2
    tot, neg, p = nonneg_poly(KT, {a: b + 2 + u, n: k}, (b, u, k))
    chk('CERT-GT1a: kt(k) at a=b+2+u nonneg coeffs  [%d terms, %d neg]' % (tot, neg), neg == 0)
    chk('CERT-GT1a strict: kt(0) at a=b+2+u is a nonzero nonneg poly', sp.expand(KT.subs({a: b + 2 + u, n: 0})) != 0)
    tot, neg, _ = nonneg_poly(negsig1, {a: b + 2 + u, n: k + 2}, (b, u, k))
    chk('CERT-GT1b: N1(k+2) at a=b+2+u nonneg coeffs (sigma1 <= 0)  [%d terms, %d neg]' % (tot, neg), neg == 0)
    # region b < a < b+1, a >= 1
    sub = {a: 1 + w, b: 1 + w - 1 / (1 + s)}
    tot, neg, _ = nonneg_poly(-KT, {**sub, n: k}, (w, s, k))
    chk('CERT-GT2a: -kt(k), a=1+w, b=a-1/(1+s) nonneg coeffs  [%d terms, %d neg]' % (tot, neg), neg == 0)
    chk('CERT-GT2a strict: -kt(0) there is nonzero', sp.simplify((-KT).subs({**sub, n: 0})) != 0)
    tot, neg, _ = nonneg_poly(-negsig1, {**sub, n: k + 2}, (w, s, k))
    chk('CERT-GT2b: -N1(k+2) there nonneg coeffs (sigma1 >= 0)  [%d terms, %d neg]' % (tot, neg), neg == 0)
    # line a = b+1
    chk('a=b+1: kt(n) = -2bn(b+n+2)', sp.simplify(KT.subs(a, b + 1) + 2 * b * n * (b + n + 2)) == 0)
    tot, neg, _ = nonneg_poly(-negsig1, {a: b + 1, n: k + 2}, (b, k))
    chk('CERT-GT3: -N1(k+2) at a=b+1 nonneg coeffs  [%d terms, %d neg]' % (tot, neg), neg == 0)
    # edge-B start values: Z0(1) < 0 for a<b and Z1(1) <= 0 for a>b, from B(2,1) = R(1)
    Z01 = sp.factor(R2.subs(n, 1) - c0 * L2)
    Z11 = sp.factor(R2.subs(n, 1) - c1 * L2)
    chk('Z0(1) = 2(a-b)(ab+2a+2)/(a(a+1)(a+2)(b+1)(b+2))  (< 0 for a<b)',
        sp.simplify(Z01 - 2 * (a - b) * (a * b + 2 * a + 2) / (a * (a + 1) * (a + 2) * (b + 1) * (b + 2))) == 0)
    chk('Z1(1) = -2(a-b)/((a+1)^2(a+2)(b+2))  (< 0 for a>b)',
        sp.simplify(Z11 + 2 * (a - b) / ((a + 1)**2 * (a + 2) * (b + 2))) == 0)
    print('symbolic failures:', FAIL)


def lam_seq(av, bv, N):
    L = [Fr(0)]
    for k in range(1, N + 1):
        L.append(Fr(k) / (k + av) * (L[-1] + bv / (bv + k - 1)))
    return L


def to_fr(x):
    x = sp.Rational(x)
    return Fr(int(x.p), int(x.q))


from exact_eval import exact_fn


def lamb(e):
    return exact_fn((a, b, n), e)


def param_classes(rng, SETS):
    cls = {}
    rnd = lambda: Fr(rng.randint(1, 400), rng.randint(1, 80))
    lt, gt_big, gt_small, open_A, open_B = [], [], [], [], []
    while len(lt) < SETS:
        x, y = rnd(), rnd()
        if x < y: lt.append((x, y))
    while len(gt_big) < SETS:
        bv = rnd(); gt_big.append((bv + 2 + Fr(rng.randint(0, 400), rng.randint(1, 80)), bv))
    while len(gt_small) < SETS:
        av = 1 + Fr(rng.randint(0, 400), rng.randint(1, 80)); tt = Fr(rng.randint(1, 1000), 1000)
        gt_small.append((av, av - tt))
    while len(open_A) < SETS:
        av = Fr(rng.randint(1, 999), 1000); bv = av * Fr(rng.randint(1, 999), 1000); open_A.append((av, bv))
    while len(open_B) < SETS:
        bv = rnd(); open_B.append((bv + 1 + Fr(rng.randint(1, 999), 1000), bv))
    struct_lt = [(Fr(1, 50), Fr(5)), (Fr(1, 50), Fr(1, 49)), (Fr(1), Fr(1001, 1000)), (Fr(999, 1000), Fr(1)), (Fr(1, 10), Fr(100)), (Fr(3), Fr(4)), (Fr(1, 2), Fr(3, 2))]
    struct_gt = [(Fr(2), Fr(1, 1000)), (Fr(100), Fr(1, 10)), (Fr(3), Fr(1)), (Fr(5, 2), Fr(1, 2)), (Fr(1), Fr(999, 1000)), (Fr(1001, 1000), Fr(1, 1000)), (Fr(2), Fr(1)), (Fr(11, 10), Fr(1, 10))]
    cls['lt (a<b)'] = struct_lt + lt
    cls['gt proven: a>=b+2'] = [p for p in struct_gt if p[0] - p[1] >= 2] + gt_big
    cls['gt proven: b<a<=b+1, a>=1'] = [p for p in struct_gt if 0 < p[0] - p[1] <= 1 and p[0] >= 1] + gt_small
    cls['gt open A: b<a<1'] = open_A
    cls['gt open B: b+1<a<b+2'] = open_B
    return cls


def exact(N, SETS):
    sys.path.insert(0, os.path.join(HERE, '..', 'A5_interior_2026-10-03'))
    from sp1_coeffs import coeffs
    from gmpy2 import mpq
    rng = random.Random(20261003)
    sig = pickle.load(open(os.path.join(HERE, 'sig.pkl'), 'rb'))
    fR, fS, fKT = lamb(R2), lamb(S2), lamb(KT)
    lam = m * (Dm + c0) / (b + m)
    H = {'0': sp.together(c0 * L2 - R2 - S2 * lam), '1': sp.together(c1 * L2 - R2 - S2 * lam)}
    fHs = {kk: lamb(v.subs(Dm, DSTAR)) for kk, v in H.items()}
    fbeta = lamb(sp.diff(H['0'], Dm))
    fsig = {'0': lamb(sig['sig0']), '1': lamb(sig['sig1'])}
    fL2 = exact_fn((a, b), L2)
    for cname, pairs in param_classes(rng, SETS).items():
        st = dict(affine_mismatch=0, states=0, viol=0, betw=0, rec=0, route_fail=0, windows=0, affine_used=0, step_used=0)
        win_examples = []
        for av, bv in pairs:
            Lam = lam_seq(av, bv, N)
            Lv = fL2(av, bv); cmax = max(bv / av, (bv + 1) / (av + 1)); cmin = min(bv / av, (bv + 1) / (av + 1))
            side = '0' if av < bv else '1'
            cc_ = bv / av if side == '0' else (bv + 1) / (av + 1)
            Zprev = None
            Csp1 = coeffs(mpq(av.numerator, av.denominator), mpq(bv.numerator, bv.denominator), 2, N)
            pole = (av - bv) in (1, 2)
            for nn in range(1, N + 1):
                Bd = Csp1[(2, nn)][1]
                Bv = Fr(int(Bd.numerator), int(Bd.denominator))          # SP1 policy evaluation (F10 code)
                if not pole and Bv != fR(av, bv, nn) + fS(av, bv, nn) * Lam[nn - 1]:
                    st['affine_mismatch'] += 1
                T = Bv / Lv
                st['states'] += 1
                if T > cmax: st['viol'] += 1
                if nn >= 2 and not (cmin < T < cmax): st['betw'] += 1
                Z = Bv - cc_ * Lv
                if nn >= 2:
                    k0, k1 = fKT(av, bv, nn - 1), fKT(av, bv, nn)
                    if (nn + av + 1) * (nn + bv + 1) * k0 * Z - (nn - 1) * (nn + bv + 1) * k1 * Zprev - fsig[side](av, bv, nn) != 0:
                        st['rec'] += 1
                    be = fbeta(av, bv, nn) if not pole else None
                    aff = (not pole) and (be * (av - bv) >= 0 or nn == 2) and fHs[side](av, bv, nn) >= 0
                    step = k0 != 0 and k0 * k1 >= 0 and fsig[side](av, bv, nn) * k0 <= 0
                    if aff: st['affine_used'] += 1
                    if step: st['step_used'] += 1
                    if not (aff or step):
                        if cname.startswith('gt open'):
                            st['windows'] += 1
                            if len(win_examples) < 3: win_examples.append((str(av), str(bv), nn))
                        else:
                            st['route_fail'] += 1
                Zprev = Z
        print('%-28s affine-form mismatches vs SP1 evaluation: %d' % (cname, st['affine_mismatch']))
        print('%-28s sets=%d states=%d  T>max(c0,c1): %d  strict-betweenness failures: %d  recurrence failures: %d  '
              'route failures (must be 0 in proven classes): %d  windows: %d  [affine ok %d, step ok %d] %s'
              % (cname, len(pairs), st['states'], st['viol'], st['betw'], st['rec'], st['route_fail'], st['windows'],
                 st['affine_used'], st['step_used'], win_examples))


def dp(NDP):
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'red_team', 'redteam_F10_2026-10-03'))
    from rt10_dp import solve, gain_table
    from gmpy2 import mpq
    rng = random.Random(7)
    fR, fS = lamb(R2), lamb(S2)
    fL2 = exact_fn((a, b), L2)
    cnt = bad = negs = 0
    sets = []
    for i in range(24):
        g = Fr(rng.randint(1, 9), rng.randint(1, 5))
        mu1, mu2 = Fr(rng.randint(1, 60), rng.randint(1, 12)), Fr(rng.randint(1, 60), rng.randint(1, 12))
        if mu1 == mu2 or (mu1 - mu2) / g in (1, 2): continue
        av, bv = mu1 / g, mu2 / g
        rmin = max(bv / av, (bv + 1) / (av + 1))
        r = rmin if i % 3 == 0 else rmin * Fr(rng.randint(100, 130), 100)
        sets.append((mu1, mu2, g, r))
    for mu1, mu2, g, r in sets:
        q = lambda x: mpq(x.numerator, x.denominator)
        V, C1, C2 = solve(q(mu1), q(mu2), q(g), q(g), q(r), mpq(1), 2, NDP, policy='opt')
        G = gain_table(V, C1, C2, q(r), mpq(1), 2, NDP)
        av, bv = mu1 / g, mu2 / g
        Lam = lam_seq(av, bv, NDP)
        Lv = fL2(av, bv)
        for nn in range(1, NDP + 1):
            Bv = fR(av, bv, nn) + fS(av, bv, nn) * Lam[nn - 1]
            pred = (r * Lv - Bv)          # w2 = 1
            d = G[(2, nn)]
            cnt += 1
            if Fr(int(d.numerator), int(d.denominator)) != pred: bad += 1
            if d < 0: negs += 1
    print('DP check (red-team optimal DP, gamma = g != 1 rescaled, (C) true, 1/3 of sets on the boundary): '
          '%d states (2,n), n <= %d, %d sets; mismatches %d; Delta_opt < 0: %d' % (cnt, NDP, len(sets), bad, negs))


def neg():
    rng = random.Random(99)
    sys.path.insert(0, os.path.join(HERE, '..', 'A5_interior_2026-10-03'))
    from sp1_coeffs import coeffs
    from gmpy2 import mpq
    fR, fS = lamb(R2), lamb(S2)
    # NC1: mutated Lam forcing breaks agreement with SP1 evaluation
    hit = tot = 0
    for _ in range(20):
        av, bv = Fr(rng.randint(1, 50), rng.randint(1, 9)), Fr(rng.randint(1, 50), rng.randint(1, 9))
        if av == bv or av - bv in (1, 2): continue
        C = coeffs(mpq(av.numerator, av.denominator), mpq(bv.numerator, bv.denominator), 2, 15)
        L = [Fr(0)]
        for k in range(1, 16): L.append(Fr(k) / (k + av) * (L[-1] + bv / (bv + k)))   # mutated: b/(b+k)
        tot += 1
        hit += any(fR(av, bv, nn) + fS(av, bv, nn) * L[nn - 1] != Fr(int(C[(2, nn)][1].numerator), int(C[(2, nn)][1].denominator)) for nn in range(2, 16))
    print('NC1 mutated Lam recursion breaks B(2,n) agreement with SP1 evaluation: %d/%d sets' % (hit, tot))
    # NC2: r slightly below c0 (a<b, a>=1) -> some G(2,n) < 0 within n <= 400
    fL2 = exact_fn((a, b), L2)
    hit = tot = 0
    for _ in range(12):
        av = 1 + Fr(rng.randint(0, 30), rng.randint(1, 9)); bv = av + Fr(rng.randint(1, 30), rng.randint(1, 9))
        r = bv / av * Fr(999, 1000)
        Lam = lam_seq(av, bv, 400); Lv = fL2(av, bv)
        tot += 1
        hit += any(r * Lv - (fR(av, bv, nn) + fS(av, bv, nn) * Lam[nn - 1]) < 0 for nn in range(1, 401))
    print('NC2 r = 0.999 c0 (a<b, a>=1): some G(2,n) < 0 for n <= 400 in %d/%d sets' % (hit, tot))
    # NC3: certificate is not vacuous: P0 with b = a - t (wrong side) has negative coefficients
    t, k = sp.symbols('t k', positive=True)
    lam = m * (Dm + c0) / (b + m)
    H0s = sp.factor(sp.together(c0 * L2 - R2 - S2 * lam).subs(Dm, DSTAR))
    P0 = sp.factor(sp.numer(H0s) / (-b * (a - b)))
    tot_, neg_, _ = nonneg_poly(P0, {b: a / (1 + t), n: k + 2}, (a, t, k))
    print('NC3 P0 on the wrong side (b = a/(1+t) < a): %d of %d coefficients negative (certificate is side-specific)' % (neg_, tot_))
    # NC4: flipping the forcing sign breaks the recurrence at n = 2
    sig = pickle.load(open(os.path.join(HERE, 'sig.pkl'), 'rb'))
    fsig0 = lamb(sig['sig0']); fKT = lamb(KT)
    hit = tot = 0
    for _ in range(20):
        av, bv = Fr(rng.randint(1, 50), rng.randint(1, 9)), Fr(rng.randint(1, 50), rng.randint(1, 9))
        if av == bv or av - bv in (1, 2): continue
        Lam = lam_seq(av, bv, 3); Lv = fL2(av, bv)
        Z = lambda nn: fR(av, bv, nn) + fS(av, bv, nn) * Lam[nn - 1] - bv / av * Lv
        tot += 1
        hit += (2 + av + 1) * (2 + bv + 1) * fKT(av, bv, 1) * Z(2) - 1 * (2 + bv + 1) * fKT(av, bv, 2) * Z(1) + fsig0(av, bv, 2) != 0
    print('NC4 recurrence with forcing sign flipped fails at n = 2: %d/%d sets' % (hit, tot))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sym': sym()
    elif mode == 'exact': exact(int(sys.argv[2]), int(sys.argv[3]))
    elif mode == 'dp': dp(int(sys.argv[2]))
    elif mode == 'neg': neg()

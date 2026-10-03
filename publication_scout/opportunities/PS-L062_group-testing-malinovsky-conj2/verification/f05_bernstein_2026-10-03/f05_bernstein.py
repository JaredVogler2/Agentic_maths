"""F05 second certificate: Bernstein-basis positivity proof (PS-L062, 2026-10-03).

Pure Python standard library, exact rationals (fractions.Fraction) throughout. Shares no code with
red_team/redteam_minN_2026-10-03/ (interval subdivision) or verification/f05_sympy_2026-10-03/.

Steps
 0. Rational outer box: LO <= 1-1/sqrt2 and HI >= (3-sqrt5)/2, proved by exact squaring.
 1. E[GPTA,o](a,b) for all 35 value-orders of {a^4,b^3}, from Malinovsky 2020 Def. 1 (pair test; on a positive pair
    test the unit with the smaller defect probability; if it is defective the partner returns to the FRONT of the
    remaining order with its prior probability (Sobel-Groll Result 1); if it is good the partner is defective by
    deduction; a single remaining unit is tested alone).
    Also brute force over all 7! = 5040 unit orders at (3/10,3/8) to confirm GPTA* = 33135893/5120000 and that
    the cost depends only on the value-order.
 2. E_tree(a,b) for verification/cert_N7_A.json evaluated from the tree definition: enumerate all 2^7 defect
    patterns, follow the tree, count tests, weight by prod p_i^x (1-p_i)^(1-x) as a polynomial in (a,b).
    The same walk checks (i) Sobel-Groll nested legality of every test along every path and (ii) that every leaf
    classifies all 7 units correctly. Compared with the F05 stated polynomial and the F01 value.
 3. Q_o = (E_o - E_tree)/(b-a) - a^2 b (1-a): exact division by (b-a) (remainder must be identically 0).
 4. Bernstein certificate: on each sub-box, map to [0,1]^2, compute the tensor Bernstein coefficients exactly;
    all > 0 => Q_o > 0 on that box. Bisect (longer side) when some coefficient is <= 0. Domain certified: the whole
    rational box [LO,HI]^2 (which contains the closed triangle 1-1/sqrt2 <= a <= b <= (3-sqrt5)/2).
 5. Negative controls.
"""
from fractions import Fraction as F
from itertools import permutations, combinations
from math import comb
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', 'cert_N7_A.json')

# ---------------------------------------------------------------- bivariate polynomials: dict {(i,j): Fraction}
def padd(*ps):
    r = {}
    for p in ps:
        for k, v in p.items():
            r[k] = r.get(k, 0) + v
    return {k: v for k, v in r.items() if v != 0}

def pscale(p, c):
    return {k: v * c for k, v in p.items() if v * c != 0}

def pmul(p, q):
    r = {}
    for (i, j), v in p.items():
        for (k, l), w in q.items():
            r[(i + k, j + l)] = r.get((i + k, j + l), 0) + v * w
    return {k: v for k, v in r.items() if v != 0}

def pneg(p): return pscale(p, F(-1))
def psub(p, q): return padd(p, pneg(q))
def peval(p, x, y): return sum(v * x ** i * y ** j for (i, j), v in p.items())

ONE = {(0, 0): F(1)}
A = {(1, 0): F(1)}
B = {(0, 1): F(1)}
QA = psub(ONE, A)
QB = psub(ONE, B)
PROB = {'L': A, 'H': B}
QPROB = {'L': QA, 'H': QB}

def pstr(p):
    out = []
    for (i, j) in sorted(p, key=lambda k: (-(k[0] + k[1]), -k[0])):
        out.append(f"{p[(i, j)]}*a^{i}*b^{j}")
    return ' + '.join(out) if out else '0'

def div_by_b_minus_a(p):
    """Return (quotient, remainder) of p by (b - a) as polynomials in b over Q[a]. remainder is a poly in a."""
    degb = max((j for (_, j) in p), default=0)
    d = [{} for _ in range(degb + 1)]  # d[j] = coefficient of b^j, a polynomial in a (dict i->Fraction)
    for (i, j), v in p.items():
        d[j][i] = d[j].get(i, 0) + v
    # synthetic division by (b - a): c_{m-1} = d_m, c_{j-1} = d_j + a*c_j, remainder = d_0 + a*c_0
    def shift(poly_a):  # multiply by a
        return {i + 1: v for i, v in poly_a.items()}
    def add(x, y):
        r = dict(x)
        for k, v in y.items():
            r[k] = r.get(k, 0) + v
        return {k: v for k, v in r.items() if v != 0}
    c = [None] * degb
    cur = {}
    for j in range(degb, 0, -1):
        cur = add(d[j], shift(cur)) if j < degb else dict(d[j])
        c[j - 1] = cur
    rem = add(d[0], shift(cur)) if degb > 0 else d[0]
    quo = {}
    for j in range(degb):
        for i, v in c[j].items():
            if v != 0:
                quo[(i, j)] = v
    return quo, rem

# ---------------------------------------------------------------- step 0: rational box
LO, HI = F(29289, 100000), F(38197, 100000)
# LO <= 1 - 1/sqrt2  <=>  1/sqrt2 <= 1 - LO  <=>  1/2 <= (1-LO)^2   (1-LO > 0)
assert (1 - LO) > 0 and F(1, 2) <= (1 - LO) ** 2
# HI >= (3 - sqrt5)/2  <=>  sqrt5 >= 3 - 2HI  <=>  5 >= (3-2HI)^2   (3-2HI > 0)
assert (3 - 2 * HI) > 0 and 5 >= (3 - 2 * HI) ** 2
assert LO < HI

# ---------------------------------------------------------------- step 1: GPTA from Def. 1
def gpta_poly(order, memo):
    """order: string over {L,H}; expected tests as polynomial in (a,b)."""
    if order in memo:
        return memo[order]
    if len(order) == 0:
        r = {}
    elif len(order) == 1:
        r = dict(ONE)
    else:
        u1, u2, rest = order[0], order[1], order[2:]
        # unit tested second: greater probability of being good = smaller p.  a < b on the domain, so L before H;
        # on ties both units have the same p and the choice is immaterial.
        if u1 == 'H' and u2 == 'L':
            j1, j2 = u2, u1
        else:
            j1, j2 = u1, u2
        q1q2 = pmul(QPROB[u1], QPROB[u2])
        # 1 pair test; with prob 1-q1q2 one more test. Then: both good (q1q2) or j1 good & j2 bad (q_j1 p_j2)
        # -> continue with rest; j1 bad (p_j1) -> j2 returns to the front.
        cont_rest = padd(q1q2, pmul(QPROB[j1], PROB[j2]))
        r = padd(ONE, psub(ONE, q1q2), pmul(cont_rest, gpta_poly(rest, memo)),
                 pmul(PROB[j1], gpta_poly(j2 + rest, memo)))
    memo[order] = r
    return r

def gpta_value(ps):
    """numeric GPTA cost for a list of rational p's in the given order (general, for the brute-force check)."""
    if len(ps) == 0:
        return F(0)
    if len(ps) == 1:
        return F(1)
    p1, p2, rest = ps[0], ps[1], ps[2:]
    if p2 < p1:
        j1, j2 = p2, p1
    else:
        j1, j2 = p1, p2
    q1q2 = (1 - p1) * (1 - p2)
    return 1 + (1 - q1q2) + (q1q2 + (1 - j1) * j2) * gpta_value(rest) + j1 * gpta_value([j2] + rest)

# ---------------------------------------------------------------- step 2: tree evaluation from its definition
def walk_tree(tree, pattern, N=7):
    """Follow the tree for a defect pattern (tuple of 0/1). Returns (#tests, ok_legal, ok_classified, msg)."""
    ALL = frozenset(range(N))
    Bset, Dset, Cset = set(ALL), set(), set()
    label = {}
    node, ntests = tree, 0
    while node is not None:
        T = set(node['test'])
        if not T:
            return ntests, False, False, 'empty test'
        if len(Dset) >= 2:
            if not (T < Dset):
                return ntests, False, False, f'test {sorted(T)} not a proper subset of D={sorted(Dset)}'
            from_D = True
        elif len(Dset) == 0:
            if not (T <= Bset) or not Bset:
                return ntests, False, False, f'test {sorted(T)} not a subset of B={sorted(Bset)}'
            from_D = False
        else:
            return ntests, False, False, 'D has size 1 (should have been classified)'
        ntests += 1
        pos = any(pattern[i] for i in T)
        if pos:
            if from_D:
                Dset = set(T)
                Bset = set(ALL) - Cset - Dset
            else:
                Dset = set(T)
                Bset = Bset - T
            node = node['pos']
        else:
            for i in T:
                label[i] = 0
            Cset |= T
            if from_D:
                Dset = Dset - T
            else:
                Bset = Bset - T
            node = node['neg']
        if len(Dset) == 1:
            (i,) = tuple(Dset)
            label[i] = 1
            Cset |= Dset
            Dset = set()
    if Bset or Dset:
        return ntests, False, False, f'leaf reached with B={sorted(Bset)} D={sorted(Dset)}'
    ok_cls = all(label.get(i) == pattern[i] for i in range(N))
    return ntests, True, ok_cls, '' if ok_cls else f'misclassified {pattern} -> {label}'

def tree_poly(tree, ptype):
    """ptype: list of 'L'/'H' per unit index. returns (poly, n_patterns, n_legal, n_classified, first_error)"""
    N = len(ptype)
    E = {}
    nleg = ncls = 0
    err = None
    for mask in range(2 ** N):
        pat = tuple((mask >> i) & 1 for i in range(N))
        nt, leg, cls, msg = walk_tree(tree, pat, N)
        nleg += leg
        ncls += cls
        if msg and err is None:
            err = msg
        w = dict(ONE)
        for i in range(N):
            w = pmul(w, PROB[ptype[i]] if pat[i] else QPROB[ptype[i]])
        E = padd(E, pscale(w, F(nt)))
    return E, 2 ** N, nleg, ncls, err

# ---------------------------------------------------------------- step 4: Bernstein certificate
def to_unit_box(p, a0, a1, b0, b1):
    """power coefficients of p(a0+(a1-a0)s, b0+(b1-b0)t) as 2D list c[i][j] (s^i t^j)."""
    n = max((i for (i, _) in p), default=0)
    m = max((j for (_, j) in p), default=0)
    da, db = a1 - a0, b1 - b0
    # precompute (a0 + da s)^i expansions
    def powexp(x0, dx, k):
        return [F(comb(k, r)) * x0 ** (k - r) * dx ** r for r in range(k + 1)]
    pa = [powexp(a0, da, i) for i in range(n + 1)]
    pb = [powexp(b0, db, j) for j in range(m + 1)]
    c = [[F(0)] * (m + 1) for _ in range(n + 1)]
    for (i, j), v in p.items():
        for r, x in enumerate(pa[i]):
            if x == 0:
                continue
            for s_, y in enumerate(pb[j]):
                c[r][s_] += v * x * y
    return c, n, m

def bernstein_coeffs(c, n, m):
    """tensor Bernstein coefficients of degree (n,m) on [0,1]^2 from power coefficients c."""
    # first in s: b_{k,j} = sum_{i<=k} C(k,i)/C(n,i) c_{i,j}
    t1 = [[sum(F(comb(k, i), comb(n, i)) * c[i][j] for i in range(k + 1)) for j in range(m + 1)]
          for k in range(n + 1)]
    return [[sum(F(comb(l, j), comb(m, j)) * t1[k][j] for j in range(l + 1)) for l in range(m + 1)]
            for k in range(n + 1)]

def certify(p, a0, a1, b0, b1, max_boxes=20000, max_depth=30):
    """Return dict(ok, boxes, leaves, min_coeff_leaf, worst) ; ok iff all leaf boxes have all coefficients > 0."""
    stack = [(a0, a1, b0, b1, 0)]
    boxes = leaves = 0
    minc = None
    while stack:
        x0, x1, y0, y1, d = stack.pop()
        boxes += 1
        c, n, m = to_unit_box(p, x0, x1, y0, y1)
        bc = bernstein_coeffs(c, n, m)
        mn = min(min(row) for row in bc)
        if mn > 0:
            leaves += 1
            minc = mn if minc is None or mn < minc else minc
            continue
        # corner values are Bernstein coefficients themselves: a nonpositive corner is a proof of failure
        corners = [bc[0][0], bc[0][m], bc[n][0], bc[n][m]]
        if min(corners) <= 0:
            return dict(ok=False, boxes=boxes, leaves=leaves, minc=minc,
                        witness=('corner value <= 0', (x0, x1, y0, y1), min(corners)))
        if d >= max_depth or boxes >= max_boxes:
            return dict(ok=False, boxes=boxes, leaves=leaves, minc=minc,
                        witness=('limit reached', (x0, x1, y0, y1), mn))
        if (x1 - x0) >= (y1 - y0):
            xm = (x0 + x1) / 2
            stack += [(x0, xm, y0, y1, d + 1), (xm, x1, y0, y1, d + 1)]
        else:
            ym = (y0 + y1) / 2
            stack += [(x0, x1, y0, ym, d + 1), (x0, x1, ym, y1, d + 1)]
    return dict(ok=True, boxes=boxes, leaves=leaves, minc=minc, witness=None)

def grid_min(p, k=40):
    best = None
    for i in range(k + 1):
        x = LO + (HI - LO) * F(i, k)
        for j in range(k + 1):
            y = LO + (HI - LO) * F(j, k)
            v = peval(p, x, y)
            if best is None or v < best[0]:
                best = (v, x, y)
    return best

# ---------------------------------------------------------------- main
def main():
    t0 = time.time()
    log = []
    def say(s=''):
        print(s)
        log.append(s)
    say('F05 Bernstein certificate (second independent method), 2026-10-03')
    say(f'Box: [LO,HI]^2 with LO = {LO} <= 1-1/sqrt2, HI = {HI} >= (3-sqrt5)/2 (exact squaring checks passed)')

    # step 1
    orders = sorted({''.join('H' if i in s else 'L' for i in range(7)) for s in combinations(range(7), 3)})
    assert len(orders) == 35
    memo = {}
    E = {o: gpta_poly(o, memo) for o in orders}
    say(f'GPTA value-orders derived: {len(E)}')
    a_, b_ = F(3, 10), F(3, 8)
    vals = {o: peval(E[o], a_, b_) for o in orders}
    gstar = min(vals.values())
    say(f'GPTA*(3/10,3/8) over 35 value-orders = {gstar}')
    assert gstar == F(33135893, 5120000)
    # brute force over all 5040 unit orders with the numeric (general-p) recursion
    pv = [a_] * 4 + [b_] * 3
    nperm = 0
    bf = None
    for perm in permutations(range(7)):
        nperm += 1
        v = gpta_value([pv[i] for i in perm])
        o = ''.join('L' if i < 4 else 'H' for i in perm)
        assert v == vals[o], (perm, v, vals[o])
        bf = v if bf is None or v < bf else bf
    assert nperm == 5040 and bf == gstar
    say(f'brute force over {nperm} unit orders at (3/10,3/8): each equals its value-order polynomial; min = {bf}')

    # step 2
    cert = json.load(open(CERT))
    ptype = ['L' if F(x) == a_ else 'H' for x in cert['p']]
    assert ptype == list('LLLLHHH')
    Et, npat, nleg, ncls, err = tree_poly(cert['tree'], ptype)
    say(f'tree: {npat} defect patterns walked; legal nested paths {nleg}/{npat}; correctly classified {ncls}/{npat}')
    assert npat == 128 and nleg == 128 and ncls == 128 and err is None
    say(f'E_tree(a,b) = {pstr(Et)}')
    stated = {(4, 3): -1, (4, 2): 6, (4, 1): -11, (4, 0): 4, (3, 2): -4, (3, 1): 17, (3, 0): -8, (2, 1): -9,
              (2, 0): 6, (1, 1): 3, (1, 0): 4, (0, 1): 2, (0, 0): 4}
    stated = {(i, j): F(v) for (i, j), v in stated.items()}
    # stated polynomial is written in (a,b) with a^i b^j keyed as (i,j)
    assert Et == stated, 'E_tree differs from F05 statement'
    say('E_tree equals the polynomial stated in F05 FINDING.md: True')
    ev = peval(Et, a_, b_)
    assert ev == F(cert['claimed_value']) == F(33126821, 5120000)
    say(f'E_tree(3/10,3/8) = {ev} = F01 claimed OPT value: True')

    # step 3 and 4
    Rstar = pmul(pmul(pmul(A, A), B), QA)
    Q = {}
    zero_orders, cert_ok, cert_fail = [], [], []
    nboxes_total = 0
    say('')
    say('order    | divisible | Q_o identically 0 | Bernstein: certified, boxes, leaf boxes, min leaf coeff | grid40 min Q_o')
    for o in orders:
        quo, rem = div_by_b_minus_a(psub(E[o], Et))
        assert not rem, f'{o}: not divisible by (b-a)'
        q = psub(quo, Rstar)
        Q[o] = q
        if not q:
            zero_orders.append(o)
            say(f'{o}  | yes       | YES               | (identity, nothing to certify)')
            continue
        r = certify(q, LO, HI, LO, HI)
        nboxes_total += r['boxes']
        gm = grid_min(q)
        if r['ok']:
            cert_ok.append(o)
        else:
            cert_fail.append((o, r['witness']))
        say(f"{o}  | yes       | no                | {r['ok']}, {r['boxes']}, {r['leaves']}, "
            f"{float(r['minc']) if r['minc'] is not None else None:.4e} | {float(gm[0]):.4f} at ({float(gm[1]):.5f},{float(gm[2]):.5f})")
    say('')
    say(f'orders checked: {len(orders)}; divisible by (b-a): {len(orders)}; identically zero Q_o: {zero_orders}')
    say(f'Bernstein-certified Q_o > 0 on the whole box [LO,HI]^2: {len(cert_ok)}/{len(orders) - len(zero_orders)}; '
        f'failures: {cert_fail}; total boxes examined: {nboxes_total}')
    assert sorted(zero_orders) == ['HLLHLLH', 'LHLHLLH']
    assert len(cert_ok) == 33 and not cert_fail

    # step 5: negative controls
    say('')
    say('NEGATIVE CONTROLS (each must be REJECTED)')
    nc_total = nc_rej = 0
    def nc(name, rejected):
        nonlocal nc_total, nc_rej
        nc_total += 1
        nc_rej += bool(rejected)
        say(f'  [{"rejected" if rejected else "ACCEPTED (BAD)"}] {name}')
    # (a) Q_o - 0.3 for LLHLLHH (grid min ~0.2858)
    o = 'LLHLLHH'
    qq = padd(Q[o], {(0, 0): F(-3, 10)})
    r = certify(qq, LO, HI, LO, HI)
    gm = grid_min(qq)
    nc(f'{o}: Q_o - 3/10 (exact value at grid point ({gm[1]},{gm[2]}) = {float(gm[0]):.5f}); certifier: {r["witness"][0]}',
       (not r['ok']) and gm[0] < 0)
    # (b) every certified order: Q_o - (its grid min + 1/100) must be rejected
    cnt = 0
    for o in cert_ok:
        gm = grid_min(Q[o])
        qq = padd(Q[o], {(0, 0): -(gm[0] + F(1, 100))})
        r = certify(qq, LO, HI, LO, HI)
        cnt += (not r['ok'])
    nc(f'Q_o - (grid min + 1/100) rejected for {cnt}/{len(cert_ok)} certified orders', cnt == len(cert_ok))
    # (c) the zero orders shifted down by 1/10^6
    for o in zero_orders:
        r = certify({(0, 0): F(-1, 10 ** 6)}, LO, HI, LO, HI)
        nc(f'{o}: Q_o - 1e-6 (Q_o = 0)', not r['ok'])
    # (d) wrong E_tree #1: coefficient 3ab -> 4ab  => divisibility by (b-a) must fail for all 35 orders
    Ew = padd(Et, {(1, 1): F(1)})
    nd = sum(1 for o in orders if div_by_b_minus_a(psub(E[o], Ew))[1])
    nc(f'wrong E_tree (3ab -> 4ab): not divisible by (b-a) for {nd}/35 orders', nd == 35)
    # (e) wrong E_tree #2: E_tree + (b-a)  (divisible, but Q_o drops by 1)
    Ew = padd(Et, psub(B, A))
    failed = []
    for o in orders:
        quo, rem = div_by_b_minus_a(psub(E[o], Ew))
        assert not rem
        q = psub(quo, Rstar)
        r = certify(q, LO, HI, LO, HI) if q else dict(ok=True)
        if not r['ok']:
            failed.append(o)
    nc(f'wrong E_tree (E_tree + (b-a)): certification fails for {len(failed)}/35 orders (needs >= 1)', len(failed) >= 1)
    # (f) wrong E_tree #3: tree evaluated with a and b swapped (H units get p=a)
    #     (still divisible by (b-a), since everything agrees at a=b; the positivity step must reject it)
    Ew, *_ = tree_poly(cert['tree'], list('HHHHLLL'))
    failed = []
    for o in orders:
        quo, rem = div_by_b_minus_a(psub(E[o], Ew))
        assert not rem
        q = psub(quo, Rstar)
        r = certify(q, LO, HI, LO, HI) if q else dict(ok=True)
        if not r['ok']:
            failed.append(o)
    nc(f'wrong E_tree (a,b swapped in tree evaluation): certification fails for {len(failed)}/35 orders', len(failed) >= 1)
    # (g) mutated tree: drop the second test on the first positive branch -> legality/classification must fail
    bad = json.loads(json.dumps(cert['tree']))
    bad['pos'] = bad['pos']['pos']
    _, npat, nleg, ncls, err = tree_poly(bad, ptype)
    nc(f'mutated tree (skip a test): legal {nleg}/128, classified {ncls}/128; first error: {err}', ncls < 128 or nleg < 128)
    # (h) mutated tree: replace a pair test by an illegal test (B-test while D nonempty)
    bad = json.loads(json.dumps(cert['tree']))
    bad['pos']['test'] = [0, 4]
    _, npat, nleg, ncls, err = tree_poly(bad, ptype)
    nc(f'mutated tree (test outside D): legal {nleg}/128; first error: {err}', nleg < 128)
    # (i) wrong GPTA rule (test the unit with the LARGER p first): the identity for LHLHLLH must break
    def gpta_wrong(order, memo):
        if order in memo: return memo[order]
        if len(order) == 0: r = {}
        elif len(order) == 1: r = dict(ONE)
        else:
            u1, u2, rest = order[0], order[1], order[2:]
            j1, j2 = (u2, u1) if (u1 == 'L' and u2 == 'H') else (u1, u2)
            q1q2 = pmul(QPROB[u1], QPROB[u2])
            r = padd(ONE, psub(ONE, q1q2), pmul(padd(q1q2, pmul(QPROB[j1], PROB[j2])), gpta_wrong(rest, memo)),
                     pmul(PROB[j1], gpta_wrong(j2 + rest, memo)))
        memo[order] = r
        return r
    mw = {}
    quo, rem = div_by_b_minus_a(psub(gpta_wrong('LHLHLLH', mw), Et))
    nc('wrong GPTA rule (test larger-p unit): LHLHLLH identity Q_o = 0 no longer holds',
       bool(rem) or bool(psub(quo, Rstar)))
    say(f'negative controls: {nc_rej}/{nc_total} rejected')
    assert nc_rej == nc_total

    say('')
    say(f'OBJECTS CHECKED: value-orders 35 (polynomials), unit orders 5040 (brute force), tree patterns 128, '
        f'Bernstein-certified orders 33 (+2 identities), Bernstein boxes {nboxes_total}, negative controls {nc_total}')
    say(f'runtime {time.time() - t0:.1f} s')
    say('ALL CHECKS PASSED')

if __name__ == '__main__':
    main()

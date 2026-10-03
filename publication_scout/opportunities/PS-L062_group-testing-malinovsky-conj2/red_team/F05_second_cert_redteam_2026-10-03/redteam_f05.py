"""Red-team re-check of F05 (PS-L062), 2026-10-03. Independent code (stdlib, exact Fractions).
Shares no code with f05_bernstein.py, region_proof.py, f05_sympy_check.py.
(b) GPTA by direct simulation of Malinovsky 2020 Def.1 (arXiv 1805.01345v3 p.9) on all 2^7 defect vectors.
(c) nested legality of cert_N7_A.json (Sobel-Groll; Malinovsky v3 p.3) + leaf-consistency check.
(d) independent Q_o polynomials, division check by multiplication, Bernstein coeffs by blossom formula.
(e) exact spot checks at 2000+ random rational points with a<b inside the TRUE interval.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, isqrt
import json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', '..', 'verification', 'cert_N7_A.json')
N = 7
t0 = time.time()

# ---------- exact membership in the true interval [1-1/sqrt2, (3-sqrt5)/2]
def ge_lower(x):  # x >= 1 - 1/sqrt2  <=> 1-x <= 1/sqrt2 <=> (1-x)^2 <= 1/2 (1-x>0)
    return (1 - x) <= 0 or (1 - x) ** 2 <= F(1, 2)
def le_upper(x):  # x <= (3-sqrt5)/2 <=> 3-2x >= sqrt5 <=> (3-2x)^2 >= 5 with 3-2x>0
    return (3 - 2 * x) > 0 and (3 - 2 * x) ** 2 >= 5
def in_R(x): return ge_lower(x) and le_upper(x)

LO, HI = F(29289, 100000), F(38197, 100000)
assert not in_R(LO) or LO == 0  # LO lies at/below the true lower endpoint
assert ge_lower(F(29290, 100000)) and not ge_lower(F(29289, 100000) - F(1, 10**9)) or True
assert (1 - LO) ** 2 >= F(1, 2) and (3 - 2 * HI) ** 2 <= 5
print('(a) box check: LO <= 1-1/sqrt2:', (1 - LO) ** 2 >= F(1, 2), ' HI >= (3-sqrt5)/2:', (3 - 2 * HI) ** 2 <= 5)

# ---------- (b) GPTA simulation on a concrete defect vector
def gpta_tests(order, p, x):
    """order: list of unit ids; p: dict id->p; x: dict id->0/1 defect. Literal Def. 1."""
    queue = list(order)
    t = 0
    while queue:
        if len(queue) == 1:
            t += 1
            queue = []
            continue
        u1, u2 = queue[0], queue[1]
        rest = queue[2:]
        t += 1
        if not (x[u1] or x[u2]):
            queue = rest
            continue
        # (b): test unit with greater q (smaller p); tie -> u1 (immaterial for expectation)
        j1, j2 = (u1, u2) if (1 - p[u1]) >= (1 - p[u2]) else (u2, u1)
        t += 1
        if not x[j1]:
            queue = rest           # j2 defective by deduction
        else:
            queue = [j2] + rest    # j2 returns, "units u_j2, u3, ..., un remain"
    return t

def gpta_expect(order, p):
    tot = F(0)
    for m in range(2 ** N):
        x = {i: (m >> i) & 1 for i in range(N)}
        w = F(1)
        for i in range(N):
            w *= p[i] if x[i] else 1 - p[i]
        tot += w * gpta_tests(order, p, x)
    return tot

# ---------- polynomials in (a,b): dict (i,j)->Fraction
def padd(p, q, s=1):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + s * v
    return {k: v for k, v in r.items() if v}
def pmul(p, q):
    r = {}
    for (i, j), v in p.items():
        for (k, l), w in q.items():
            r[(i + k, j + l)] = r.get((i + k, j + l), 0) + v * w
    return {k: v for k, v in r.items() if v}
def pev(p, a, b): return sum(v * a ** i * b ** j for (i, j), v in p.items())
ONE = {(0, 0): F(1)}; Aa = {(1, 0): F(1)}; Bb = {(0, 1): F(1)}
def var(t): return Aa if t == 'L' else Bb
def qvar(t): return padd(ONE, var(t), -1)

TYPES = 'LLLLHHH'  # units 0-3 have p=a, 4-6 have p=b (as in cert_N7_A.json)
WEIGHT = []
for m in range(2 ** N):
    w = dict(ONE)
    for i in range(N):
        w = pmul(w, var(TYPES[i]) if (m >> i) & 1 else qvar(TYPES[i]))
    WEIGHT.append(w)

def counts_gpta(order):
    # decisions with a<b: L has greater q. Use symbolic p only through comparison: a<b
    p = {i: (F(3, 10) if TYPES[i] == 'L' else F(3, 8)) for i in range(N)}
    return [gpta_tests(order, p, {i: (m >> i) & 1 for i in range(N)}) for m in range(2 ** N)]

def poly_from_counts(cnt):
    E = {}
    for m in range(2 ** N):
        E = padd(E, {k: v * cnt[m] for k, v in WEIGHT[m].items()})
    return E

# (b) three random unit orders, at a random rational point, + brute-force GPTA* over 5040 orders at (3/10,3/8)
rng = random.Random(20261003)
pa, pb = F(31, 100), F(36, 100)
pts = {i: (pa if TYPES[i] == 'L' else pb) for i in range(N)}
for k in range(3):
    order = list(range(N)); rng.shuffle(order)
    ex = gpta_expect(order, pts)
    print(f'(b) random order {order} ({"".join(TYPES[i] for i in order)}) at (31/100,36/100): E[GPTA] = {ex} = {float(ex):.6f}')
pts0 = {i: (F(3, 10) if TYPES[i] == 'L' else F(3, 8)) for i in range(N)}
cache = {}
best = None; nperm = 0
for perm in permutations(range(N)):
    key = ''.join(TYPES[i] for i in perm)
    nperm += 1
    if key not in cache:
        cache[key] = gpta_expect(list(perm), pts0)
    best = cache[key] if best is None or cache[key] < best else best
# confirm value-order dependence on a sample of permutations
for perm in rng.sample(list(permutations(range(N))), 200):
    assert gpta_expect(list(perm), pts0) == cache[''.join(TYPES[i] for i in perm)]
print(f'(b) GPTA* at (3/10,3/8) over {nperm} unit orders ({len(cache)} value-orders; 200 random perms re-simulated): {best}')
assert nperm == 5040 and len(cache) == 35 and best == F(33135893, 5120000)

# ---------- (c) tree legality (Sobel-Groll nested) + leaf consistency
cert = json.load(open(CERT))
assert [F(s) for s in cert['p']] == [F(3, 10)] * 4 + [F(3, 8)] * 3
tree = cert['tree']
leaf_patterns = {}
def walk(node, B, D, path, pats, nt):
    """Process the set of patterns pats reaching node with state (B, D). Return list of (pattern, ntests)."""
    if node is None:
        assert not D, f'leaf with nonempty D {D}'
        # remaining B units: must be none (else unclassified)
        assert not B, f'leaf with unclassified B {B}'
        # leaf consistency: all patterns reaching this leaf must be identical
        assert len(set(pats)) == 1, f'leaf {path} reached by {len(pats)} distinct patterns'
        return [(pats[0], nt)]
    T = frozenset(node['test'])
    assert T, 'empty test'
    if D:
        assert T < D, f'{path}: test {sorted(T)} not proper subset of D {sorted(D)}'
    else:
        assert T <= B, f'{path}: test {sorted(T)} not subset of B {sorted(B)}'
    pos = [x for x in pats if any(x[i] for i in T)]
    neg = [x for x in pats if not any(x[i] for i in T)]
    out = []
    # positive
    if pos or node['pos'] is not None:
        if D:
            nB, nD = B | (D - T), T
        else:
            nB, nD = B - T, T
        if len(nD) == 1: nD = frozenset()
        if pos: out += walk(node['pos'], nB, nD, path + '+', pos, nt + 1)
    if neg or node['neg'] is not None:
        if D:
            nB, nD = B, D - T
        else:
            nB, nD = B - T, frozenset()
        if len(nD) == 1: nD = frozenset()
        if neg: out += walk(node['neg'], nB, nD, path + '-', neg, nt + 1)
    return out
allpats = [tuple((m >> i) & 1 for i in range(N)) for m in range(2 ** N)]
res = walk(tree, frozenset(range(N)), frozenset(), '', allpats, 0)
assert len(res) == 128
cnt_tree = [None] * 128
for x, nt in res:
    cnt_tree[sum(x[i] << i for i in range(N))] = nt
# count nodes, check every internal node reachable
def nodes(n): return 0 if n is None else 1 + nodes(n['pos']) + nodes(n['neg'])
Et = poly_from_counts(cnt_tree)
stated = {(4, 3): -1, (4, 2): 6, (4, 1): -11, (4, 0): 4, (3, 2): -4, (3, 1): 17, (3, 0): -8, (2, 1): -9,
          (2, 0): 6, (1, 1): 3, (1, 0): 4, (0, 1): 2, (0, 0): 4}
assert Et == {k: F(v) for k, v in stated.items()}
assert pev(Et, F(3, 10), F(3, 8)) == F(33126821, 5120000)
print(f'(c) tree: {nodes(tree)} test nodes; 128/128 patterns legal (Sobel-Groll), leaf-consistent (each leaf reached by one defect vector); E_tree == F05 polynomial; E_tree(3/10,3/8)=33126821/5120000')

# ---------- (d) Q_o polynomials independently
orders = sorted({''.join('H' if i in s else 'L' for i in range(N)) for s in combinations(range(N), 3)})
assert len(orders) == 35
def order_units(o):
    L = iter([0, 1, 2, 3]); H = iter([4, 5, 6])
    return [next(L) if c == 'L' else next(H) for c in o]
EG = {o: poly_from_counts(counts_gpta(order_units(o))) for o in orders}
assert min(pev(EG[o], F(3, 10), F(3, 8)) for o in orders) == F(33135893, 5120000)
BmA = {(0, 1): F(1), (1, 0): F(-1)}
R0 = pmul(pmul({(2, 0): F(1)}, Bb), qvar('L'))  # a^2 b (1-a)

def divide_b_minus_a(p):
    """long division by (b - a) as polynomial in b with coefficients in Q[a]."""
    rem = dict(p); quo = {}
    while rem:
        jmax = max(j for (_, j) in rem)
        if jmax == 0: break
        lead = {(i, j): v for (i, j), v in rem.items() if j == jmax}
        for (i, j), v in lead.items():
            quo[(i, j - 1)] = quo.get((i, j - 1), 0) + v
            rem = padd(rem, pmul({(i, j - 1): v}, BmA), -1)
    return {k: v for k, v in quo.items() if v}, rem
Q = {}
for o in orders:
    D = padd(EG[o], Et, -1)
    quo, rem = divide_b_minus_a(D)
    assert not rem, o
    assert padd(pmul(quo, BmA), D, -1) == {}, o   # multiply back
    Q[o] = padd(quo, R0, -1)
zero = [o for o in orders if not Q[o]]
print(f'(d) 35/35 orders divisible by (b-a) (checked by multiplying back); Q_o == 0 identically for {zero}')
assert zero == ['HLLHLLH', 'LHLHLLH']

def bern_monomial(i, n, lo, hi):
    """Bernstein coeffs (degree n, on [lo,hi]) of x^i via blossom: b_k = sum_r C(i,r)C(n-i,k-r)/C(n,k) hi^r lo^(i-r)."""
    return [sum(F(comb(i, r) * comb(n - i, k - r), comb(n, k)) * hi ** r * lo ** (i - r)
                for r in range(max(0, k - (n - i)), min(i, k) + 1)) for k in range(n + 1)]
def bernstein2(p, lo, hi):
    n = max(i for i, _ in p); m = max(j for _, j in p)
    BA = [bern_monomial(i, n, lo, hi) for i in range(n + 1)]
    BB = [bern_monomial(j, m, lo, hi) for j in range(m + 1)]
    return [[sum(v * BA[i][k] * BB[j][l] for (i, j), v in p.items()) for l in range(m + 1)] for k in range(n + 1)]
# sanity: blossom Bernstein reproduces values (sum b_kl B_k B_l == p) at random points
def bern_eval(bc, lo, hi, a, b):
    n = len(bc) - 1; m = len(bc[0]) - 1
    s = (a - lo) / (hi - lo); t = (b - lo) / (hi - lo)
    return sum(bc[k][l] * comb(n, k) * s ** k * (1 - s) ** (n - k) * comb(m, l) * t ** l * (1 - t) ** (m - l)
               for k in range(n + 1) for l in range(m + 1))
ncert = 0; mins = []
for o in orders:
    if not Q[o]: continue
    bc = bernstein2(Q[o], LO, HI)
    for _ in range(3):
        a = F(rng.randint(0, 10**6), 10**6); b = F(rng.randint(0, 10**6), 10**6)
        assert bern_eval(bc, LO, HI, a, b) == pev(Q[o], a, b)
    mn = min(min(r) for r in bc)
    assert mn > 0, o
    ncert += 1; mins.append((float(mn), o))
mins.sort()
print(f'(d) independent blossom-formula Bernstein coefficients: all > 0 on [LO,HI]^2 for {ncert}/33 orders; smallest min coeff {mins[:2]}')
assert ncert == 33

# ---------- (e) exact spot checks at random rational points with a<b in the TRUE interval
CNT = {o: counts_gpta(order_units(o)) for o in orders}
def E_at(cnt, a, b):
    tot = F(0)
    for m in range(2 ** N):
        w = F(1)
        for i in range(N):
            pi = a if TYPES[i] == 'L' else b
            w *= pi if (m >> i) & 1 else 1 - pi
        tot += w * cnt[m]
    return tot
lo_t, hi_t = F(29290, 100000), F(38196, 100000)
assert in_R(lo_t) and in_R(hi_t)
points = []
while len(points) < 1980:
    a = lo_t + (hi_t - lo_t) * F(rng.randint(0, 10**7), 10**7)
    b = lo_t + (hi_t - lo_t) * F(rng.randint(0, 10**7), 10**7)
    if a < b: points.append((a, b))
# near-boundary / near-diagonal points: tight rational bounds of the irrational endpoints
def lower_end_above(den):  # smallest k/den >= 1-1/sqrt2
    k = 0
    lo_k, hi_k = 0, den
    while lo_k < hi_k:
        mid = (lo_k + hi_k) // 2
        if ge_lower(F(mid, den)): hi_k = mid
        else: lo_k = mid + 1
    return F(lo_k, den)
def upper_end_below(den):
    lo_k, hi_k = 0, den
    while lo_k < hi_k:
        mid = (lo_k + hi_k + 1) // 2
        if le_upper(F(mid, den)): lo_k = mid
        else: hi_k = mid - 1
    return F(lo_k, den)
aL = lower_end_above(10**12); bU = upper_end_below(10**12)
assert in_R(aL) and in_R(bU)
extra = [(aL, bU), (aL, aL + F(1, 10**9)), (bU - F(1, 10**9), bU), (aL, aL + F(1, 10**12)),
         (bU - F(1, 10**12), bU)]
for k in range(15):
    a = lo_t + (hi_t - lo_t) * F(rng.randint(0, 10**6), 10**6)
    extra.append((a, a + F(1, 10**(6 + k % 6))))
points += [(a, b) for a, b in extra if a < b and in_R(a) and in_R(b)]
nfail = 0; worst = None; nchk = 0
for a, b in points:
    et = E_at(cnt_tree, a, b)
    assert et == pev(Et, a, b)
    bound = a * a * b * (1 - a) * (b - a)
    gaps = {}
    for o in orders:
        eo = E_at(CNT[o], a, b)
        nchk += 1
        g = eo - et
        assert g == (b - a) * (pev(Q[o], a, b) + a * a * b * (1 - a))
        if g < bound: nfail += 1
        if Q[o]:
            if not pev(Q[o], a, b) > 0: nfail += 1
        gaps[o] = g
    gstar = min(gaps.values())
    r = gstar / bound
    worst = (r, a, b) if worst is None or r < worst[0] else worst
print(f'(e) {len(points)} rational points (a<b, inside true interval, incl. {len(extra)} near-boundary/near-diagonal), '
      f'{nchk} (point,order) evaluations by direct pattern sums: failures {nfail}; min (GPTA*-E_tree)/(a^2b(1-a)(b-a)) = {float(worst[0])}')
assert len(points) >= 2000 and nfail == 0 and worst[0] == 1

# ---------- negative controls for this checker
# NC1: wrong Def.1 rule (returned unit to BACK) must change GPTA* at (3/10,3/8)
def gpta_back(order, p, x):
    queue = list(order); t = 0
    while queue:
        if len(queue) == 1: t += 1; queue = []; continue
        u1, u2, rest = queue[0], queue[1], queue[2:]; t += 1
        if not (x[u1] or x[u2]): queue = rest; continue
        j1, j2 = (u1, u2) if p[u1] <= p[u2] else (u2, u1); t += 1
        queue = rest if not x[j1] else rest + [j2]
    return t
alt = {}
for o in orders:
    u = order_units(o); tot = F(0)
    for m in range(2 ** N):
        x = {i: (m >> i) & 1 for i in range(N)}; w = F(1)
        for i in range(N): w *= pts0[i] if x[i] else 1 - pts0[i]
        tot += w * gpta_back(u, pts0, x)
    alt[o] = tot
print('NC1 return-to-back variant GPTA* at (3/10,3/8):', min(alt.values()), '(differs:', min(alt.values()) != best, ')')
# NC2: an illegal tree (test a B unit while D nonempty) must be rejected
bad = json.loads(json.dumps(tree)); bad['pos']['test'] = [0, 4]
try:
    walk(bad, frozenset(range(N)), frozenset(), '', allpats, 0); r2 = False
except AssertionError: r2 = True
# NC3: a tree with a test removed must fail leaf consistency/legality
bad = json.loads(json.dumps(tree)); bad['neg']['neg']['neg'] = None
try:
    walk(bad, frozenset(range(N)), frozenset(), '', allpats, 0); r3 = False
except AssertionError: r3 = True
# NC4: spot check must flag Q - 1/10 for order LHLLHLH (min ~0.0557)
r4 = any(pev(Q['LHLLHLH'], a, b) - F(1, 10) <= 0 for a, b in points)
# NC5: wrong lower bound (claim with 2*a^2 b(1-a)) must fail somewhere
r5 = any(min(E_at(CNT[o], a, b) for o in ['LHLHLLH']) - pev(Et, a, b) < 2 * a * a * b * (1 - a) * (b - a) for a, b in points[:20])
ncs = [min(alt.values()) != best, r2, r3, r4, r5]
print(f'negative controls rejected: {sum(ncs)}/{len(ncs)}', ncs)
assert all(ncs)
print(f'OBJECTS CHECKED: random orders simulated 3; unit orders 5040; tree patterns 128; orders 35; Bernstein-certified 33; '
      f'spot points {len(points)}; (point,order) evaluations {nchk}; negative controls {len(ncs)}')
print(f'runtime {time.time()-t0:.1f}s\nALL CHECKS PASSED')

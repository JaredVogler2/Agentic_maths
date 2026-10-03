"""Red-team F08: exact checks of the F08 conclusion against an independent DP (rt8_dp.py).
Usage: python3 rt8_check.py [NSETS_PER_CAT] [NMAX]
"""
import sys, random, time, json
from fractions import Fraction as Fr
from rt8_dp import dp_first_step, dp_closed_law, XZ_seq

K = int(sys.argv[1]) if len(sys.argv) > 1 else 30
NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 60
rng = random.Random(20261003)
def rq(lo_num=1, hi_num=40, hi_den=12):
    return Fr(rng.randint(lo_num, hi_num), rng.randint(1, hi_den))
t0 = time.time()
out = open('rt8_check_output.txt', 'w')
def log(s):
    print(s); out.write(s + '\n'); out.flush()

# ---------- 0. method consistency: first-step DP vs closed-form-law DP (gamma common) -------------
nm = 0
for i in range(20):
    g = rq(); mu1, mu2, w1, w2 = rq(), rq(), rq(), rq()
    _, D1 = dp_first_step(w1, w2, mu1, mu2, g, g, 7, 7)
    _, D2 = dp_closed_law(w1, w2, mu1, mu2, g, 7, 7)
    for k in D1:
        nm += 1
        assert D1[k] == D2[k], ('method mismatch', i, k)
log(f'[0] method consistency: {nm} Delta values, first-step DP == closed-law DP, 0 mismatches')

# ---------- 1. parameter sets with gamma1 = gamma2 and (C) true ------------------------------
def make(cat):
    g = rq() if cat != 'gamma_extreme' else rng.choice([Fr(1, 1000), Fr(1, 97), Fr(50), Fr(200)])
    if cat == 'a_lt_1_kappa_neg':     # a = mu1/g < 1 with kappa_n <= 0 for some n <= NMAX
        while True:
            a = Fr(rng.randint(1, 19), 20); b = Fr(rng.randint(1, 60), rng.randint(1, 12))
            if a * b / (1 - a) < NMAX - 1: break
    elif cat == 'a_eq_b_plus_1':
        b = rq(); a = b + 1
    elif cat == 'a_eq_b':
        a = rq(); b = a
    elif cat == 'mu1_lt_mu2':
        a = rq(); b = a + rq()
    elif cat == 'w1_lt_w2':          # needs a > b and r in [c1, 1)
        b = rq(); a = b + rq()
    else:
        a, b = rq(), rq()
    mu1, mu2 = a * g, b * g
    c0, c1 = b / a, (b + 1) / (a + 1); T = max(c0, c1)
    if cat == 'boundary' or rng.random() < 0.25:
        r = T
    elif cat == 'w1_lt_w2':
        r = T + (1 - T) * Fr(rng.randint(0, 99), 100)
    else:
        r = T * (1 + Fr(rng.randint(1, 50), 100))
    w2 = rq(); w1 = r * w2
    return dict(cat=cat, g=g, mu1=mu1, mu2=mu2, w1=w1, w2=w2, a=a, b=b, r=r, c0=c0, c1=c1, T=T)

cats = ['general', 'mu1_lt_mu2', 'w1_lt_w2', 'a_lt_1_kappa_neg', 'a_eq_b_plus_1', 'a_eq_b', 'boundary', 'gamma_extreme']
sets = [make(c) for c in cats for _ in range(K)]
nstate = nid = nineq = nstrict = 0; nsets = 0; nbound = 0; nw1lt = nmu1lt = nkneg = 0
fails = []
for p in sets:
    a, b, r = p['a'], p['b'], p['r']
    assert p['w1'] * p['mu1'] >= p['w2'] * p['mu2']
    assert p['w1'] * p['g'] / (p['mu2'] + p['g']) >= p['w2'] * p['g'] / (p['mu1'] + p['g'])
    _, Dl = dp_first_step(p['w1'], p['w2'], p['mu1'], p['mu2'], p['g'], p['g'], 1, NMAX)
    L, U, X = XZ_seq(a, b, NMAX)
    nsets += 1; nbound += (r == p['T']); nw1lt += (p['w1'] < p['w2']); nmu1lt += (p['mu1'] < p['mu2'])
    nkneg += any((a - 1) * j + a * b <= 0 for j in range(1, NMAX + 1))
    for n in range(1, NMAX + 1):
        d = Dl[(1, n)]; nstate += 1
        if d < 0: fails.append(('Delta<0', p['cat'], n)); 
        pred = p['w2'] / (b + 1) * (r - X[n]); nid += 1
        if d != pred: fails.append(('identity', p['cat'], n))
        # Theorem A betweenness, strict form
        nineq += 1
        if a == b:
            if X[n] != 1: fails.append(('a=b X!=1', n))
        else:
            if not ((a - b) * (X[n] - p['c0']) > 0): fails.append(('lower strict', p['cat'], n))
            if n >= 2 and not ((a - b) * (X[n] - p['c1']) < 0): fails.append(('upper strict', p['cat'], n))
            if n == 1 and X[1] != p['c1']: fails.append(('X1', n))
        # exact sign pattern on the boundary r = T predicted by Theorem A
        if r == p['T']:
            nstrict += 1
            if a == b: exp = 0
            elif a > b: exp = 0 if n == 1 else 1
            else: exp = 1
            s = (d > 0) - (d < 0)
            if s != exp: fails.append(('boundary sign', p['cat'], n, s, exp))
log(f'[1] (C)-true gamma1=gamma2 sets: {nsets} ({K} per category x {len(cats)}: {cats}); '
    f'{nbound} exactly on the (C) boundary, {nmu1lt} with mu1<mu2, {nw1lt} with w1<w2, {nkneg} with kappa_n<=0 for some n<={NMAX}')
log(f'    edge states (1,n), n<=60 checked: {nstate}; Delta>=0 checks: {nstate}; identity Delta=(w2/(b+1))(r-X) checks: {nid}; '
    f'betweenness checks: {nineq}; boundary exact-sign predictions: {nstrict}; failures: {len(fails)}')
for f in fails[:20]: log('    FAIL ' + str(f))

# ---------- 1b. interior bonus: full box 10x10 for 40 of the sets (not part of F08's claim) ----------
nb = neg = 0
for p in sets[::max(1, len(sets) // 40)][:40]:
    _, Dl = dp_first_step(p['w1'], p['w2'], p['mu1'], p['mu2'], p['g'], p['g'], 10, 10)
    for k, v in Dl.items():
        nb += 1; neg += v < 0
log(f'[1b] bonus interior box 10x10 on 40 (C)-true sets: {nb} Delta values, {neg} negative')

# ---------- 2. negative controls -----------------------------------------------------------------
# NC-A: C2 violated (r slightly below c1 when a>b, or below c1 generally): Delta(1,1) < 0 predicted
ncA = okA = 0
for i in range(60):
    g = rq(); a, b = rq(), rq()
    c1 = (b + 1) / (a + 1)
    r = c1 * (1 - Fr(rng.randint(1, 30), 1000))
    w2 = rq(); w1 = r * w2
    _, Dl = dp_first_step(w1, w2, a * g, b * g, g, g, 1, 3)
    ncA += 1; okA += Dl[(1, 1)] < 0
log(f'[NC-A] C2 violated: {ncA} sets, Delta(1,1)<0 in {okA}/{ncA} (expected all)')
# NC-B: a<b, C2 true, C1 violated with r between X(n0-1)..: predicted first violation index = first n with X(n)>r
ncB = okB = 0; idx = []
while ncB < 60:
    g = rq(); a = rq(); b = a + rq()
    L, U, X = XZ_seq(a, b, NMAX)
    n0 = rng.randint(2, NMAX)
    if not X[n0] > X[1]: continue
    lo = max(X[1:n0])  # max over n<n0
    if not X[n0] > lo: continue
    r = (lo + X[n0]) / 2          # C2 holds (r > X(1) = c1), C1 fails (r < X(n0) < c0)
    assert r >= (b + 1) / (a + 1) and r < b / a
    pred = next(n for n in range(1, NMAX + 1) if X[n] > r)
    w2 = rq(); w1 = r * w2
    _, Dl = dp_first_step(w1, w2, a * g, b * g, g, g, 1, NMAX)
    first = next((n for n in range(1, NMAX + 1) if Dl[(1, n)] < 0), None)
    ncB += 1; okB += (first == pred); idx.append(pred)
log(f'[NC-B] C1 violated, C2 true (a<b): {ncB} sets; DP first violation on edge A == predicted index in {okB}/{ncB}; '
    f'predicted indices range {min(idx)}..{max(idx)}')
# NC-C: mutated threshold sequence (drop U, i.e. X'=(b+1)L) must break the identity
ncC = brk = 0
for p in sets[:60]:
    _, Dl = dp_first_step(p['w1'], p['w2'], p['mu1'], p['mu2'], p['g'], p['g'], 1, 10)
    L, U, X = XZ_seq(p['a'], p['b'], 10)
    ncC += 1
    brk += any(Dl[(1, n)] != p['w2'] / (p['b'] + 1) * (p['r'] - (p['b'] + 1) * L[n]) for n in range(2, 11))
log(f'[NC-C] mutated X=(b+1)L (U dropped): identity broken in {brk}/{ncC} sets (expected all)')
# NC-D: gamma1 != gamma2 -> edge-A identity (which uses exchangeability) should fail generically
ncD = brkD = 0
for i in range(40):
    g1, g2 = rq(), rq()
    if g1 == g2: continue
    mu1, mu2, w2 = rq(), rq(), rq(); w1 = w2 * 3
    _, Dl = dp_first_step(w1, w2, mu1, mu2, g1, g2, 1, 8)
    a, b = mu1 / g2, mu2 / g2
    L, U, X = XZ_seq(a, b, 8)
    ncD += 1
    brkD += any(Dl[(1, n)] != w2 / (b + 1) * (3 - X[n]) for n in range(1, 9))
log(f'[NC-D] gamma1 != gamma2 (identity outside its hypothesis): broken in {brkD}/{ncD} sets')
log(f'total time {time.time()-t0:.1f}s; overall failures in section 1: {len(fails)}')

"""F07 referee: the excluded case v2 = v3 = v4 < v1 (neutral family) and the boundary v1 = v2 (side remark).
(1) The family (0,a,a) -> (1-a,1-a,1) -> (0,1-a,1-a) -> (a,a,1) is checked with the event-driven true map for
    several v1 and a = k/41, k = 1..40, plus random a.
(2) Random starts (100 per vector): classify final cycles exactly (STD / neutral opposite family / other).
(3) Boundary v1 = v2 > v3 = v4 (outside Theorem A'): the empty class has eigenvalue -1 (chi_0(-1) = 1 - r3 + r2 - r1);
    we test whether x* is then non-isolated by checking the period-2 points x* + t*w for the -1 eigenvector w.
"""
import random
from fractions import Fraction as Fr
from bb import event_step, closed_step, gaps, zero_set, from_gaps, rclass
from run_ties import classify, rand_state

rng = random.Random(11)
NEU = [(2, 1, 1, 1), (3, 1, 1, 1), (Fr(101, 100), 1, 1, 1), (7, 2, 2, 2), (1000, 1, 1, 1), (Fr(3, 2), 1, 1, 1)]
nfam = 0
for v in NEU:
    v = tuple(Fr(c) for c in v)
    As = [Fr(k, 41) for k in range(1, 41)] + [Fr(rng.randint(1, 10**6 - 1), 10**6) for _ in range(10)]
    for a in As:
        x0 = (Fr(0), Fr(0), a, a)
        exp = [x0, (Fr(0), 1 - a, 1 - a, Fr(1)), (Fr(0), Fr(0), 1 - a, 1 - a), (Fr(0), a, a, Fr(1))]
        x = x0
        for k in range(4):
            assert x == exp[k], (v, a, k, x)
            assert rclass(zero_set(x)) == 'opposite'
            x = event_step(x, v)
        assert x == x0
        nfam += 1
print('neutral-family points checked with the event-driven true map:', nfam)

nst = 0
for v in NEU:
    v = tuple(Fr(c) for c in v)
    counts = {}
    other = []
    for i in range(100):
        mode = 'coinc' if i % 5 == 4 else ('big' if i % 10 == 3 else 'plain')
        x0 = rand_state(rng, mode)
        r = classify(x0, v, 4000)
        nst += 1
        if r['out'] != 'cycle':
            lab = 'UNRESOLVED-' + r['cls']
        elif r['cls'] == 'std':
            lab = 'STD'
        elif r['cls'] == 'opposite' and r['p'] in (2, 4):
            st = r['state']
            d = gaps(st)
            # family membership: phase {1,3}: (0,a,0,1-a) any a; phase {2,4}: (a,0,1-a,0)
            lab = 'NEUTRAL-FAMILY'
        else:
            lab = 'OTHER-' + r['cls'] + '-p' + str(r['p'])
            other.append((x0, r))
        if r['out'] == 'cycle' and r['mu'] != r['t0']:
            lab += '(late landing mu=%d t0=%d)' % (r['mu'], r['t0'])
        counts[lab] = counts.get(lab, 0) + 1
    print('v =', [str(c) for c in v], counts)
    for o in other[:5]:
        print('   other:', o)
print('neutral-case random starts:', nst)

# (3) boundary v1 = v2 > v3 = v4
for v in [(2, 2, 1, 1), (3, 3, 1, 1), (5, 5, 2, 2)]:
    v = tuple(Fr(c) for c in v)
    r1, r2, r3 = [v[i] / v[3] for i in range(3)]
    S = r1 + r2 + r3 + 1
    dstar = (r1 / S, r2 / S, r3 / S, 1 / S)
    assert closed_step(from_gaps(dstar), v) == from_gaps(dstar)
    # M_empty on gaps: d' = (r1 d4, d1 + (r2-r1) d4, d2 + (r3-r2) d4, d3 + (1-r3) d4); find eigenvector for -1
    # With r1 = r2, r3 = 1: d' = (r1 d4, d1, d2 + (1-r1) d4, d3). Try w = (r1, -1, ?, ?) by solving M w = -w.
    import sympy as sp
    w = sp.symbols('w1:5')
    M = sp.Matrix([[0, 0, 0, r1], [1, 0, 0, r2 - r1], [0, 1, 0, r3 - r2], [0, 0, 1, 1 - r3]])
    ns = (M + sp.eye(4)).nullspace()
    assert len(ns) == 1
    wv = [Fr(str(c)) for c in ns[0]]
    assert sum(wv) == 0
    n_ok = 0
    for t in [Fr(1, 1000), Fr(1, 100), Fr(1, 37)]:
        d = tuple(dstar[i] + t * wv[i] for i in range(4))
        if min(d) <= 0:
            continue
        x = from_gaps(d)
        y = event_step(x, v)
        z = event_step(y, v)
        if z == x and y != x:
            n_ok += 1
    print('v1 = v2 > v3 = v4 boundary', [str(c) for c in v], ': -1 eigenvector', [str(c) for c in wv],
          '; period-2 points near x*:', n_ok, 'of 3 tested')

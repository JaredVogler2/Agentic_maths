#!/usr/bin/env python3
"""Independent red-team reconstruction of Theorem M (PS-L055, step C8), 2026-10-03.

Written ONLY from research/P05_MPS1_CONSTRUCTION_2026-10-02.md (statement + closed forms).
No project search/verification code imported or read. Standard library only.

Algorithm (deliberately different from a point-list brute force):
  * Each generated object is turned into a congruence (r mod m), r in [1,m], where m is the
    common difference of its points and r its least point.  The congruence is then expanded
    ARITHMETICALLY over [1,n] (count = (n-r)//m + 1) and compared with the generated points, so
    'full class' is tested from the congruence, not from the gadget's own list.
  * Coverage/disjointness: per-point multiplicity counter (bytearray); require every entry == 1
    and the sum of class sizes == n.
  * Irredundancy: for every class, a witness point (its least element r) whose multiplicity is 1
    must exist; we check ALL points of every class have multiplicity 1 (stronger).
  * Moduli: sorted list compared with range(12t-h, 31t+h+1) exactly; distinctness via set size.
  * Per-object check: moduli of each object equal I(c) (or I(c1) u I(c2) for the absorber).
Usage: reconstruct_check.py TMAX [extra t ...]   (writes summary lines to stdout)
"""
import sys, time

K = 45
Z_PAIRS = [(0,31),(1,29),(2,32),(3,25),(5,28),(6,26),(12,41),(13,30),(16,42),(17,44),(18,43),(19,40)]
W_PAIRS = [(9,27)]
TRIPLES = [(20,16),(21,14),(22,12),(23,15),(24,13)]
ABS_X = 14  # absorber low blocks 14,15

def plan_inequalities(K=K, Z=Z_PAIRS, W=W_PAIRS, T=TRIPLES, X=ABS_X):
    """Check every lemma hypothesis for the plan; return list of failures."""
    bad = []
    for (x, y) in Z:
        if not (0 <= x < y < K and y >= 2*x+1 and 2*y-x >= K+1): bad.append(('Z', x, y))
    for (x, y) in W:
        if not (0 <= x < y < K and 2*y-x >= K and y >= 2*x+2): bad.append(('W', x, y))
    wins = []
    for (S, D) in T:
        if not (2*D >= S+1 and S+2*D >= K+1 and S >= D and S+D <= K-2): bad.append(('T', S, D))
        wins.append(S+D)
    s, e = min(wins), max(wins)
    if sorted(wins) != list(range(s, e+1)) or e < s+1: bad.append(('run', wins))
    if not (s-1 >= 2*X+4 and 2*(s-1)-X-2 >= K and e+1 <= K-1): bad.append(('abs', X, s, e))
    blocks = [b for p in Z+W for b in p] + [S for S, D in T] + [S-D for S, D in T] \
             + list(range(s-1, e+2)) + [X, X+1]
    if sorted(blocks) != list(range(K)): bad.append(('blocks', sorted(blocks)))
    cs = [y-x for x, y in Z+W] + [D for S, D in T] + [s-1-X, e-X]
    if len(set(cs)) != len(cs): bad.append(('coarse-dup', sorted(cs)))
    return bad, sorted(cs)

def build(t, Z=Z_PAIRS, W=W_PAIRS, T=TRIPLES, X=ABS_X, K=K):
    """Return list of (object_tag, coarse_c_set, [points]) from the paper's closed forms only."""
    h = (t-1)//2
    P = lambda b, o: b*t + 1 + o
    objs = []
    # Lemma 1, Z-type
    for (x, y) in Z:
        for j in range(t):
            objs.append((('Z', x, y), (y-x,), [P(x, j), P(y, (2*j+1) % t)]))
    # Lemma 2, W-type = mirror of Z-type on (K-1-Y, K-1-X)
    N = K*t + 1
    for (x, y) in W:
        xx, yy = K-1-y, K-1-x
        for j in range(t):
            a, b = P(xx, j), P(yy, (2*j+1) % t)
            objs.append((('W', x, y), (y-x,), sorted([N-a, N-b])))
    # Lemma 3, triples
    wins = []
    for (S, D) in T:
        wins.append(S+D)
        for j in range(t):
            d = D*t - h + j
            sj = P(S, (2*j) % t)
            objs.append((('T', S, D), (D,), [sj-d, sj, sj+d]))
    # thirds pattern sets lo, hi (from the explicit formula o_j, not the closed forms)
    o = [((2*j) % t) + j - h for j in range(t)]
    lo = sorted(v+t for v in o if v < 0)
    hi = sorted(v-t for v in o if v >= t)
    # Lemma 5 sigma: four reversals
    if t % 6 == 1:
        a1, a3 = h, t+h+1
    else:
        a1, a3 = h+1, t+h
    sigma = [0]*(2*t)
    for (a, b) in [(0, a1), (a1, t), (t, a3), (a3, 2*t)]:
        for y in range(a, b):
            sigma[y] = a + b - 1 - y
    s, e = min(wins), max(wins)
    loset, hiset = set(lo), set(hi)
    B = set(y for y in range(t) if y not in loset) | set(v+t for v in hi)
    for x in range(2*t):
        y = sigma[x]
        low = P(X, 0) + x
        if y in B:
            objs.append((('A', 'B'), (s-1-X,), [low, P(s-1, 0) + y]))
        else:
            objs.append((('A', 'T'), (e-X,), [low, P(e, 0) + y]))
    return objs, lo, hi

def check(t, objs, verbose=False, expect_family=True):
    """Return (ok, reason). Checks the IRDCS definition literally plus claimed moduli."""
    h = (t-1)//2
    n = K*t
    cnt = bytearray(n+2)
    moduli = []
    per_obj = {}
    total = 0
    for tag, cs, pts in objs:
        pts = sorted(pts)
        if len(pts) < 2: return False, 'class with <2 generated points'
        m = pts[1] - pts[0]
        if m < 2: return False, f'modulus {m} < 2'
        r = pts[0] % m
        if r == 0: r = m
        if pts[0] < 1 or pts[-1] > n: return False, f'point out of [1,n]: {pts}'
        size = (n - r)//m + 1
        full = list(range(r, r + size*m, m))
        if full != pts: return False, f'not a full class: {pts} vs {r} mod {m} -> {full[:4]}...'
        if size not in (2, 3): return False, f'class size {size}'
        for p in full:
            cnt[p] += 1
        total += size
        moduli.append(m)
        per_obj.setdefault((tag, cs), []).append(m)
    if total != n: return False, f'sum of class sizes {total} != n={n}'
    if cnt[0] or cnt[n+1]: return False, 'touches 0 or n+1'
    # coverage + disjointness: every point multiplicity exactly 1
    if cnt.count(1, 1, n+1) != n:
        bad = [x for x in range(1, n+1) if cnt[x] != 1][:5]
        return False, f'coverage/disjointness fails at {bad} (mult {[cnt[x] for x in bad]})'
    # irredundancy witness: least point of each class has multiplicity 1 (implied above; explicit)
    for tag, cs, pts in objs:
        if cnt[min(pts)] != 1: return False, 'no unique witness'
    if len(set(moduli)) != len(moduli): return False, 'repeated modulus'
    if not expect_family:
        return True, 'IRDCS ok'
    if sorted(moduli) != list(range(12*t-h, 31*t+h+1)):
        return False, 'moduli not exactly [12t-h, 31t+h]'
    if min(moduli) * 2 != 23*t + 1: return False, 'min modulus != (23t+1)/2'
    if len(objs) != 20*t: return False, 'class count != 20t'
    # per-object moduli: I(c) for pairs/triples; absorber halves together give I(19) u I(24)
    absm = []
    for (tag, cs), ms in per_obj.items():
        if tag[0] == 'A':
            absm += ms
            c = cs[0]
            if sorted(ms) != list(range(c*t-h, c*t+h+1)): return False, f'absorber half {tag} moduli != I({c})'
        else:
            c = cs[0]
            if sorted(ms) != list(range(c*t-h, c*t+h+1)): return False, f'object {tag} moduli != I({c})'
    return True, 'ok'

def closed_forms_ok(t, lo, hi):
    h = (t-1)//2
    if t % 6 == 1:
        k = (t-1)//6
        return lo == [h+1+3*i for i in range(k)] and hi == [1+3*i for i in range(k)]
    k = (t-5)//6
    return lo == [h+1+3*i for i in range(k+1)] and hi == [3*i for i in range(k+1)]

def main():
    tmax = int(sys.argv[1])
    extra = [int(a) for a in sys.argv[2:]]
    bad, cs = plan_inequalities()
    print(f'plan inequalities failures: {bad}; coarse differences = {cs}')
    assert not bad and cs == list(range(12, 32))
    ts = [t for t in range(5, tmax+1) if t % 2 and t % 3] + extra
    t0 = time.time(); nok = 0; nclasses = 0; npoints = 0
    for t in ts:
        objs, lo, hi = build(t)
        assert closed_forms_ok(t, lo, hi), f'closed form lo/hi mismatch at t={t}'
        ok, why = check(t, objs)
        if not ok:
            print(f'FAIL t={t}: {why}'); sys.exit(1)
        nok += 1; nclasses += len(objs); npoints += K*t
    print(f'checked {nok} admissible t values (all t<= {tmax} with gcd(t,6)=1, t>=5, plus {extra}); '
          f'{nclasses} classes, {npoints} covered points; all PASS; {time.time()-t0:.1f}s')

if __name__ == '__main__':
    main()

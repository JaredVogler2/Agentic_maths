#!/usr/bin/env python3
"""Self-checks for src/p06/explore/gm.py (independent of src/p06/gogmagog.py).

  python3 src/p06/explore/selfcheck.py [NMAX_TRIANGLE_CHECK]

Checks:
  * counts of the generators vs the published / frozen table (FROZEN sec. 6);
  * every generated object passes the definition-level validator; no duplicates;
  * Gog(n,k) generator == set of first-k-column truncations of an independent
    monotone-triangle generator (n <= 6);
  * Magog(n,k) generator == brute force over all rows (n <= 6);
  * Bettinelli Phi/Psi mutually inverse and land in the right sets (n = 3..8);
  * Schuetzenberger involution: BK product == RSK evacuation, involutive, on all
    Magog and Gog triangles n <= 6;
  * fibre DPs == Counter of the restriction maps (k = 2,3; n <= 7).
"""
import sys, os, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *

TABLE = {  # FROZEN sec. 6 (#Gog = #Magog)
    (1, 1): 1, (2, 1): 2, (2, 2): 2, (3, 1): 5, (3, 2): 7, (3, 3): 7,
    (4, 1): 14, (4, 2): 35, (4, 3): 42, (4, 4): 42,
    (5, 1): 42, (5, 2): 219, (5, 3): 387, (5, 4): 429, (5, 5): 429,
    (6, 1): 132, (6, 2): 1594, (6, 3): 4862, (6, 4): 7007,
    (7, 1): 429, (7, 2): 12935, (7, 3): 76505,
    (8, 1): 1430, (8, 2): 113945, (8, 3): 1426308,
}

ok = True
def check(cond, msg):
    global ok
    print(('PASS ' if cond else 'FAIL ') + msg)
    ok &= bool(cond)

t0 = time.time()
for (n, k), N in sorted(TABLE.items()):
    if N > 2_000_000:
        continue
    G = list(gen_gog(n, k)); M = list(gen_magog(n, k))
    val = all(is_gog(g, n, k) for g in G) and all(is_magog(m, n, k) for m in M)
    check(len(G) == N == len(M) and len(set(G)) == N and len(set(M)) == N and val,
          f'counts+validity ({n},{k}): {len(G)} {len(M)} expected {N}')

# Gog vs truncations of an independent triangle generator; Magog vs brute force
for n in range(2, 7):
    T = list(gen_gog_triangles(n))
    assert all(is_gog_triangle(a, n) for a in T)
    for k in range(1, n + 1):
        trunc = set(tuple(r[:k] for r in a) for a in T)
        check(trunc == set(gen_gog(n, k)), f'Gog({n},{k}) == first-{k}-column truncations of monotone triangles')
    # brute force Magog: all tuples of rows with entries 1..j (validator filter)
    for k in range(1, min(n, 4) + 1):
        rowsets = [list(itertools.product(*[range(1, j + 1) for j in range(1, n + 2 - r)])) for r in range(1, k + 1)]
        bf = set(c for c in itertools.product(*rowsets) if is_magog(c, n, k))
        check(bf == set(gen_magog(n, k)), f'Magog({n},{k}) == brute force ({len(bf)})')

# Bettinelli
for n in range(3, 9):
    M = list(gen_magog(n, 2)); Gs = set(gen_gog(n, 2)); Ms = set(M)
    img = [bett_phi(c, n) for c in M]
    a = all(g in Gs for g in img) and len(set(img)) == len(M)
    b = all(bett_psi(g, n) == c for g, c in zip(img, M))
    c2 = all(bett_psi(g, n) in Ms for g in Gs) and all(bett_phi(bett_psi(g, n), n) == g for g in Gs)
    check(a and b and c2, f'Bettinelli Phi/Psi bijective and mutually inverse, n={n} ({len(M)})')
# worked examples from FROZEN sec. 5
check(bett_phi(((1, 1, 3, 3), (1, 1, 3)), 4) == ((1, 2), (1, 3), (1, 3), (1,)), 'Bettinelli example 1133/113')
check(bett_phi(((1, 1, 3, 4), (1, 1, 3)), 4) == ((1, 2), (1, 3), (1, 4), (1,)), 'Bettinelli example 1134/113')
check(bett_phi(((1, 1, 1), (1, 1)), 3) == ((1, 2), (1, 2), (2,)), 'Bettinelli example 111/11')

# Schuetzenberger
for n in range(2, 7):
    good = True; inv = True
    for c in gen_magog(n, n):
        X = magog_to_gt(c, n)
        Y = schutz(X)
        good &= (Y == schutz_rsk(X)) and is_gt(Y, n)
        inv &= (schutz(Y) == X)
    for a in gen_gog_triangles(n):
        X = [list(a[n - i]) for i in range(1, n + 1)]
        Y = schutz(X)
        good &= (Y == schutz_rsk(X))
        inv &= (schutz(Y) == X)
    check(good and inv, f'S (BK product) == RSK evacuation and S^2 = id on Magog+Gog triangles n={n}')

# fibre DPs
for n in range(3, 8):
    for k in (2, 3):
        if k > n:
            continue
        G = list(gen_gog(n, k)); M = list(gen_magog(n, k))
        cg = Counter(piG_last(d, k) for d in G)
        cm = Counter(piM_last(c, k) for c in M)
        A = all(is_gog(g, n, k - 1) for g in cg) and all(is_magog(m, n, k - 1) for m in cm)
        B = all(cg.get(g, 0) == fG_last(g, n, k) for g in gen_gog(n, k - 1))
        C = all(cm.get(m, 0) == fM_last(m, n, k) for m in gen_magog(n, k - 1))
        check(A and B and C, f'last restriction ({n},{k})->({n},{k-1}): valid images, DP fibres == enumeration')
        cg = Counter(piG_first(d) for d in G)
        cm = Counter(piM_first(c) for c in M)
        A = all(is_gog(g, n - 1, k - 1) for g in cg) and all(is_magog(m, n - 1, k - 1) for m in cm)
        B = all(cg.get(g, 0) == fG_first(g, n, k) for g in gen_gog(n - 1, k - 1))
        C = all(cm.get(m, 0) == fM_first(m, n, k) for m in gen_magog(n - 1, k - 1))
        check(A and B and C, f'first restriction ({n},{k})->({n-1},{k-1}): valid images, DP fibres == enumeration')
# explicit witnesses used in the lemmas of research/P06_FIBRES.md sec. 4
for k in (2, 3, 4):
    for n in range(k + 2, 13):
        # Lemma A witness: Magog(n,k-1) with every row = (1,...,1,2,...,2), 2s from position n-k on
        c = tuple(tuple(1 if j < n - k else 2 for j in range(1, n + 2 - r)) for r in range(1, k))
        check(is_magog(c, n, k - 1) and fM_last(c, n, k) == 3, f'Lemma A witness: Magog fibre 3, (n,k)=({n},{k})')
for n in range(4, 13):
    # Lemma B witness: row 1 of m' in Magog(n-1,k-1) equal to (1,2,...,n-3,n-3,n-1), rows below all 1
    for k in (2, 3):
        r1 = tuple(list(range(1, n - 2)) + [n - 3, n - 1])
        mp = (r1,) + tuple(tuple([1] * (n - 1 - r)) for r in range(1, k - 1))
        check(is_magog(mp, n - 1, k - 1) and fM_first(mp, n, k) == 4, f'Lemma B witness: Magog first-fibre 4, (n,k)=({n},{k})')
    # Lemma C witness: all-max Gog(n-1,3) has size-restriction fibre 2 (enumerated extension count)
    if n <= 8:
        gmax = tuple(tuple(i + j - 1 for j in range(1, min(3, n - i) + 1)) for i in range(1, n))
        ext = sum(1 for d in gen_gog(n, 3) if piG_size(d, n) == gmax) if n <= 7 else None
        check(is_gog(gmax, n - 1, 3) and (ext is None or ext == 2), f'Lemma C witness: all-max Gog({n-1},3) valid, size-fibre {ext}')
print('ALL', 'PASS' if ok else 'FAIL', f'{time.time()-t0:.1f}s')
sys.exit(0 if ok else 1)

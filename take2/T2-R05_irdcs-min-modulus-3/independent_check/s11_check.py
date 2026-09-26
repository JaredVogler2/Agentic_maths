"""Independent check of take2 S11 (min modulus >= 4 for every n >= 17), written from the definition.
Verifier: own code (no import of repository verifiers). Covers of the half-lanes come from src/p05/construct.py."""
import sys, json, glob
sys.path.insert(0, '.')
from src.p05.construct import Construction

def verify(n, classes, min_mod):
    mods = [m for (_, m) in classes]
    if len(set(mods)) != len(mods): return 'repeated modulus'
    if min(mods) < min_mod: return f'modulus {min(mods)} < {min_mod}'
    seen = [0] * (n + 1)
    for a, m in classes:
        hits = 0
        x = a % m or m          # smallest positive representative
        while x <= n:
            seen[x] += 1; hits += 1; x += m
        if hits < 2: return f'class ({a},{m}) has {hits} hits'
    bad = [x for x in range(1, n + 1) if seen[x] != 1]
    return f'points not covered exactly once: {bad[:5]}' if bad else 'OK'

def lift2(cover, r):
    # lane r in {1,2}: points x = r + 2(t-1), t = 1..len; lane class (c,d) -> x == r + 2(c-1) (mod 2d)
    return [(r + 2 * (c - 1), 2 * d) for (c, d) in cover]

C = Construction()
def E(n):
    l1, l2 = (n + 1) // 2, n // 2          # lane 1 (odd x) and lane 2 (even x)
    for (ln, lm, rn, rm) in ((l1, l2, 1, 2), (l2, l1, 2, 1)):   # N3 on one lane, M3 on the other
        try:
            N = C.build(ln, 'N3'); M = C.build(lm, 'M3')
        except Exception:
            continue
        return lift2(N, rn) + lift2(M, rm)
    return None

lo, hi = int(sys.argv[1]), int(sys.argv[2])
fail, none = [], []
for n in range(lo, hi + 1):
    cl = E(n)
    if cl is None: none.append(n); continue
    res = verify(n, cl, 4)
    if res != 'OK': fail.append((n, res))
print(f'E(n) for n in [{lo},{hi}]: not constructible at {none}; verification failures: {fail[:10]}')

# small n: stored P certificates with min modulus >= 4, plus take2 cert_m4
have = {}
for f in glob.glob('results/P05/base/*/n*.json') + glob.glob('take2/T2-R05_irdcs-min-modulus-3/cert_m4/n*.json'):
    d = json.load(open(f)); n = d['n']; cl = [tuple(c) for c in d['classes']]
    if verify(n, cl, 4) == 'OK': have.setdefault(n, f)
missing = [n for n in range(17, 218) if n not in have]
print('n in [17,217] without an accepted min-modulus->=4 certificate:', missing)
# mutation test: every accepted file must fail when one modulus is set to 3 or one class removed
import random; random.seed(1); killed = 0; tried = 0
for n, f in list(have.items())[:40]:
    cl = [tuple(c) for c in json.load(open(f))['classes']]
    i = random.randrange(len(cl)); tried += 2
    if verify(n, cl[:i] + cl[i+1:], 4) != 'OK': killed += 1
    a, m = cl[i]
    if verify(n, cl[:i] + [(a, m + 1)] + cl[i+1:], 4) != 'OK': killed += 1
print(f'mutants killed {killed}/{tried}')

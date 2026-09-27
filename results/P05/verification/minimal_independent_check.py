# Reviewer-sized check of the 351 files of H351 (standard library only; no asserts, so python -O cannot weaken it).
# For every manifest row: SHA-256, filename n == JSON n, directory == family, integer pairs, 1 <= a <= m, m >= 2,
# distinct moduli, family predicate, every x in [1, n] hit exactly once, every class hit >= 2 times. Then it checks
# the exact ranges and replays the two recursions up to n = 5000. Exit status 1 on any failure.
import hashlib, itertools, json, re, sys
bad = []
def fail(msg): bad.append(msg); print('bad', msg)
fams, pred = {}, {'P': lambda m: m >= 3, 'N3': lambda m: m % 3 != 0, 'M3': lambda m: m % 3 == 0}
for line in open('results/P05/verification/H351_manifest.sha256'):
    digest, p = line.split()
    f, n = re.fullmatch(r'results/P05/base/(P|N3|M3)/n(\d{4})\.json', p).groups(); n = int(n)
    raw = open(p, 'rb').read(); d = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != digest: fail(f'hash {p}')
    if type(d['n']) is not int or d['n'] != n or d['family'] != f: fail(f'header {p}')
    C = d['classes']; mods = [c[1] for c in C]; cov = [0] * (n + 1)
    for c in C:
        if not (type(c) is list and len(c) == 2 and all(type(v) is int for v in c)): fail(f'pair {p} {c}'); continue
        a, m = c
        if not (m >= 2 and 1 <= a <= m and pred[f](m)): fail(f'class {p} {c}')
        hits = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(hits) < 2: fail(f'hits {p} {c}')
        for x in hits: cov[x] += 1
    if len(set(mods)) != len(mods) or any(v != 1 for v in cov[1:]): fail(f'cover {p}')
    fams.setdefault(f, []).append(n)
for f, v in sorted(fams.items()): print(f, len(v), min(v), max(v))
if {f: sorted(v) for f, v in fams.items()} != {'N3': list(range(41, 82)), 'M3': list(range(109, 327)), 'P': list(range(17, 109))}:
    fail('ranges')
N3, M3 = set(fams['N3']), set(fams['M3'])  # recursion closure (any lane assignment for M3; the proof fixes one)
for a in range(82, 5000):
    if a // 2 not in N3: fail(f'N3 closure {a}')
    N3.add(a)
for n in range(327, 5000):
    L = [len(range(r, n + 1, 3)) for r in (1, 2, 3)]
    if not any(L[i] >= 2 and L[j] in N3 and L[k] in M3 for i, j, k in itertools.permutations(range(3))): fail(f'M3 closure {n}')
    M3.add(n)
print('bad', len(bad), 'closure ok' if not bad else 'FAILED')
sys.exit(1 if bad else 0)

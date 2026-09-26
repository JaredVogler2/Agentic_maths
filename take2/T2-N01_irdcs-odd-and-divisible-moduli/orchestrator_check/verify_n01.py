"""Orchestrator's independent check of T2-N01 certificates (own code, from the definition)."""
import json, glob, sys
def check(n, classes, pred):
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods): return 'repeated modulus'
    if any(m < 2 for m in mods): return 'modulus < 2'
    bad = [m for m in mods if not pred(m)]
    if bad: return f'moduli violating family predicate: {bad[:5]}'
    cnt = [0] * (n + 1)
    for a, m in classes:
        if not (1 <= a <= m): return f'unnormalised class ({a},{m})'
        pts = list(range(a, n + 1, m))
        if len(pts) < 2: return f'class ({a},{m}) has {len(pts)} points'
        for x in pts: cnt[x] += 1
    if any(c != 1 for c in cnt[1:]): return 'not an exact partition of [1,n]'
    return 'OK'
fams = {'odd': lambda m: m % 2 == 1, 'div4': lambda m: m % 4 == 0}
root = 'take2/T2-N01_irdcs-odd-and-divisible-moduli/certs'
for sub, fam in [('emanuel', 'odd'), ('odd', 'odd'), ('div4', 'div4'), ('div4_ext', 'div4'), ('mo344', 'div4')]:
    files = sorted(glob.glob(f'{root}/{sub}/*.json'))
    res = {}
    for f in files:
        d = json.load(open(f)); n = d['n']; cl = [tuple(c) for c in d['classes']]
        r = check(n, cl, fams[fam])
        res.setdefault(r, []).append(n)
        if r == 'OK' and fam == 'odd':
            heft = sum(1 / m for _, m in cl)
    for r, ns in res.items():
        print(f'{sub:9s} [{fam}] {r}: n = {sorted(set(ns))}')

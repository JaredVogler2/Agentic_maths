#!/usr/bin/env python3
"""R3: forced pairs (singleton classes of the 5-statistic refinement) and tests of candidate row rules.
EXPERIMENTAL.  Height picture of statlib.py: Gog (p short outer, q long inner), Mo (b short inner, a long outer).
"""
import sys
from collections import Counter, defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W
from statlib import gog_heights, mo_heights, feats
from deutsch import phi, rphi, h2w, w2h, rev_w, phi_w
from wbubble import bubble_row

KG = lambda f: (f['S.ret'], f['L.fph'], f['L.dr'], f['S.dr'], f['X.eq1'])
KM = lambda f: (f['S.fph'], f['L.ret'], f['L.val'], f['S.val'], f['L.last'])


def classes(n):
    cls = defaultdict(lambda: ([], []))
    for R in W.gen_gog_w(n, 2):
        p, q = gog_heights(R)
        cls[KG(feats(p, q))][0].append((p, q))
    for R in W.gen_mo_w(n, 2):
        b, a = mo_heights(R)
        cls[KM(feats(b, a))][1].append((b, a))
    return cls


def rev_h(h):
    return w2h(rev_w(h2w(h)))


if __name__ == "__main__":
    for n in range(4, int(sys.argv[1]) + 1):
        cls = classes(n)
        forced = [(g[0], m[0]) for g, m in cls.values() if len(g) == 1]
        tests = Counter()
        for (p, q), (b, a) in forced:
            tests['b=phi(p)'] += b == phi(p)
            tests['a=rphi(q)'] += a == rphi(q)
            tests['a=phi(q)'] += a == phi(q)
            tests['b=rphi(p)'] += b == rphi(p)
            tests['both phi,rphi'] += (b == phi(p) and a == rphi(q))
            tests['b=p'] += b == p
            tests['a=q'] += a == q
        print(n, "forced pairs:", len(forced), dict(tests), flush=True)

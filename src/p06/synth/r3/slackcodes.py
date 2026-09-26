#!/usr/bin/env python3
"""R3 step 3: recursive slack-deletion codes, one rule per family; look for rule pairs whose code sets coincide.
EXPERIMENTAL search.  Frame F1 (common.py): rows X[0] (length n), X[1] (length n-1), bound of position i is i.

A rule deletes one entry per step until both rows are empty and records (row, key) with key = slack or value:
  rowsel : 'alt' (A,B,A,B,...,A), 'balt' (B,A,B,...,A,A), 'glob' (global min slack, ties -> A), 'globB' (ties -> B),
           'Aall' (all of A first), 'Ball'
  pos    : 'Lmin' leftmost min slack, 'Rmin' rightmost min slack, 'left', 'right'
  slack  : 'up' (bound - v), 'lo' (v - 1)
  align  : 'R' right-aligned bounds (Krattenthaler's kappa), 'L' static (left-aligned) bounds
  key    : 'slack' or 'value'
For k = 1 with (Lmin, up, R, slack) this is kappa.  A pair (rule_G, rule_M) is a candidate when both codes are
injective and the code sets coincide; the map decode_M o encode_G is then a bijection with explicit inverse.
"""
import itertools
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import common as C

ROWSEL = ['alt', 'balt', 'glob', 'globB', 'Aall', 'Ball']
POS = ['Lmin', 'Rmin', 'left', 'right']
SLACK = ['up', 'lo']
ALIGN = ['R', 'L']
KEY = ['slack', 'value']


def code(X, n, rule):
    rowsel, pos, slack, align, key = rule
    rows = [list(X[0]), list(X[1])]
    # static bounds per entry (left-aligned) = original position (1-based)
    bnd = [list(range(1, n + 1)), list(range(1, n))]
    top = [n, n - 1]
    out = []
    step = 0
    while rows[0] or rows[1]:
        def sl(r, j):
            b = bnd[r][j] if align == 'L' else top[r] - len(rows[r]) + j + 1
            return (b - rows[r][j]) if slack == 'up' else (rows[r][j] - 1)
        if rowsel in ('alt', 'balt'):
            order = [0, 1] if rowsel == 'alt' else [1, 0]
            r = order[step % 2]
            if not rows[r]:
                r = 1 - r
        elif rowsel in ('Aall', 'Ball'):
            r = 0 if rowsel == 'Aall' else 1
            if not rows[r]:
                r = 1 - r
        else:
            cands = [(sl(r, j), (0 if (r == 0) == (rowsel == 'glob') else 1), r) for r in (0, 1) for j in range(len(rows[r]))]
            r = min(cands)[2]
        L = len(rows[r])
        if pos == 'left':
            j = 0
        elif pos == 'right':
            j = L - 1
        else:
            s = [sl(r, jj) for jj in range(L)]
            m = min(s)
            j = s.index(m) if pos == 'Lmin' else L - 1 - s[::-1].index(m)
        k = sl(r, j) if key == 'slack' else rows[r][j]
        out.append((r, k))
        del rows[r][j]
        del bnd[r][j]
        step += 1
    return tuple(out)


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    rules = list(itertools.product(ROWSEL, POS, SLACK, ALIGN, KEY))
    data = {n: (list(C.gen('G', n, 2)), list(C.gen('M', n, 2))) for n in range(3, nmax + 1)}
    alive = None
    for n in range(3, nmax + 1):
        G, M = data[n]
        cg = {}
        cm = {}
        for rule in rules:
            codes = [code(X, n, rule) for X in G]
            if len(set(codes)) == len(codes):
                cg[rule] = (frozenset(codes), codes)
            codes = [code(X, n, rule) for X in M]
            if len(set(codes)) == len(codes):
                cm[rule] = (frozenset(codes), codes)
        pairs = [(rg, rm) for rg in cg for rm in cm if cg[rg][0] == cm[rm][0]] if alive is None else \
                [(rg, rm) for rg, rm in alive if rg in cg and rm in cm and cg[rg][0] == cm[rm][0]]
        # statistics check
        good = []
        for rg, rm in pairs:
            inv = {c: X for c, X in zip(cm[rm][1], M)}
            ok = all(C.st('G', X) == C.st('M', inv[c]) for c, X in zip(cg[rg][1], G))
            good.append((rg, rm, ok))
        print(f"n={n}: injective rules Gog {len(cg)}/{len(rules)}, Magog {len(cm)}/{len(rules)}; "
              f"coinciding code-set pairs {len(pairs)}; of which (s,t)-preserving {sum(1 for g in good if g[2])}",
              flush=True)
        alive = pairs
        if not pairs:
            break
    if alive:
        for p in alive[:20]:
            print("  survivor", p)


if __name__ == "__main__":
    main()

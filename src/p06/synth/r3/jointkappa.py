#!/usr/bin/env python3
"""R3 step 3: joint slack-deletion ("two-row kappa") codes.  EXPERIMENTAL search.

Gog object in the W-frame (= F1 rows) A (length n), B (length n-1).  Repeat n-1 times: with current lengths
(l, l-1), right-aligned bounds bnd(j) = n - l + j (1-based j) for BOTH rows, choose a position jA in A and jB in
B by a rule, delete them, output (slackA, slackB) = (bnd(jA) - A(jA), bnd(jB) - B(jB)); finally output the slack of
the last A entry.  Code -> Mo W-rows  A'(i) = i - slackA_i,  B'(i) = i - slackB_i.
For a single row with rule "leftmost minimal slack" this is Krattenthaler's kappa (= W-bubbling), so rule
KAPPA x KAPPA reproduces the product map beta.

A rule is (orderA_first, choiceA, choiceB) where the second choice may depend on the first position.
Report for each rule and n: #images in Mo, injectivity, (s,t) preservation.
"""
import itertools
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W


def argmin_left(sl, allowed):
    best, bj = None, None
    for j in allowed:
        if best is None or sl[j] < best:
            best, bj = sl[j], j
    return bj


def argmin_right(sl, allowed):
    best, bj = None, None
    for j in allowed:
        if best is None or sl[j] <= best:
            best, bj = sl[j], j
    return bj


WINDOWS = {
    'all': lambda j0, L: range(L),
    'ge': lambda j0, L: range(min(j0, L - 1), L) if L else range(0),
    'ge-1': lambda j0, L: range(max(0, j0 - 1), L),
    'le': lambda j0, L: range(0, min(j0, L - 1) + 1),
    'le+1': lambda j0, L: range(0, min(j0 + 1, L - 1) + 1),
    'eq/eq-1': lambda j0, L: [j for j in (j0, j0 - 1) if 0 <= j < L][:1] or [L - 1],
    'gt': lambda j0, L: range(min(j0 + 1, L - 1), L),
    'lt': lambda j0, L: range(0, max(1, min(j0, L))),
}
PICK = {'L': argmin_left, 'R': argmin_right}


def run(A, B, n, rule):
    first, pick1, pick2, win = rule
    A = list(A)
    B = list(B)
    outA, outB = [], []
    while len(B) > 0:
        l = len(A)
        slA = [n - l + j + 1 - v for j, v in enumerate(A)]
        slB = [n - l + j + 1 - v for j, v in enumerate(B)]
        if first == 'A':
            jA = PICK[pick1](slA, range(len(A)))
            allowed = list(WINDOWS[win](jA, len(B)))
            if not allowed:
                return None
            jB = PICK[pick2](slB, allowed)
        else:
            jB = PICK[pick1](slB, range(len(B)))
            allowed = list(WINDOWS[win](jB, len(A)))
            if not allowed:
                return None
            jA = PICK[pick2](slA, allowed)
        outA.append(slA[jA])
        outB.append(slB[jB])
        del A[jA]
        del B[jB]
    outA.append(n - A[0])
    Ap = tuple(i + 1 - s for i, s in enumerate(outA))
    Bp = tuple(i + 1 - s for i, s in enumerate(outB))
    return Ap, Bp


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    data = {n: (list(W.gen_gog_w(n, 2)), set(W.gen_mo_w(n, 2))) for n in range(3, nmax + 1)}
    rules = [(f, p1, p2, w) for f in 'AB' for p1 in 'LR' for p2 in 'LR' for w in WINDOWS]
    res = []
    for rule in rules:
        row = []
        alive = True
        for n in range(3, nmax + 1):
            G, Ms = data[n]
            img = Counter()
            inM = stok = 0
            for R in G:
                out = run(R[0], R[1], n, rule)
                if out is None:
                    continue
                if out in Ms:
                    inM += 1
                    img[out] += 1
                    if W.st_w(out) == W.st_w(R):
                        stok += 1
            inj = all(v == 1 for v in img.values())
            row.append((n, inM, len(G), inj, stok))
        res.append((sum(r[1] for r in row), rule, row))
    res.sort(reverse=True)
    for tot, rule, row in res[:12]:
        print(rule, row, flush=True)
    full = [r for r in res if all(x[1] == x[2] and x[3] for x in r[2])]
    print("rules tested:", len(rules), " rules landing in Mo bijectively for all n:", len(full))


if __name__ == "__main__":
    main()

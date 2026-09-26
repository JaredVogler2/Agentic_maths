#!/usr/bin/env python3
"""R3 next step (a): search for a Gog-side realisation of the s = 2 identity in the HEIGHT picture
(statlib.py: Gog = {(p,q)}: p short outer, q long inner, p_i <= min(q_i, q_{i+1}); s = ret(p), t = fph(q)).
s = 2: p = [U P1 D][U P2 D], second return at index i0 (1-based, p_{i0} = 0).
p-operations:  'k1': delete index i0 of p and lower the rest after it by 1 (the k = 1 solution);
               'D1first': delete index 1 of p and lower indices < i0-1 by 1 (inside of the first component).
q-operations:  delete index j in {1, 2, i0-1, i0, i0+1, fr} (fr = first return of q after index 1, or n+1) and
               lower the new indices in [a, b) by 1, a, b in {1, 2, i0-1, i0, i0+1, fr, end}.
Look for two operations op1, op2 such that: op1 is valid (image in Gog(n-1)) on a set V1 and maps V1 bijectively
onto Gog(n-1); op2 maps the complement bijectively onto Gog(n-1); one keeps t, the other lowers it by 1.
EXPERIMENTAL search.
"""
import itertools
import sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W
from statlib import gog_heights
from offset import fph

TAGS = ['1', '2', 'i0-1', 'i0', 'i0+1', 'fr']
ENDS = ['1', '2', 'i0-1', 'i0', 'i0+1', 'fr', 'end']


def pos(tag, i0, fr, L):
    return {'1': 1, '2': 2, 'i0-1': i0 - 1, 'i0': i0, 'i0+1': i0 + 1, 'fr': fr, 'end': L + 1}[tag]


def is_dyck(h):
    return h and h[0] == 0 and all(0 <= h[i + 1] <= h[i] + 1 for i in range(len(h) - 1)) and min(h) >= 0


def valid(p, q):
    return is_dyck(p) and is_dyck(q) and all(p[i] <= min(q[i], q[i + 1]) for i in range(len(p)))


def pop(p, i0, kind):
    if kind == 'k1':
        return tuple(list(p[:i0 - 1]) + [v - 1 for v in p[i0:]])
    return tuple([v - 1 if (i + 1) < i0 - 1 else v for i, v in enumerate(p[1:])])


def qop(q, i0, fr, op):
    j, a, b = op
    L = len(q)
    jj = pos(j, i0, fr, L)
    if not 1 <= jj <= L:
        return None
    r = list(q[:jj - 1]) + list(q[jj:])
    if a is not None:
        aa, bb = pos(a, i0, fr, L - 1), pos(b, i0, fr, L - 1)
        r = [v - 1 if aa <= i + 1 < bb else v for i, v in enumerate(r)]
    return tuple(r)


def main():
    NS = [int(x) for x in sys.argv[1:]] or [4, 5, 6]
    data = {}
    for n in NS:
        fib = []
        for R in W.gen_gog_w(n, 2):
            if W.st_w(R)[0] == 2:
                p, q = gog_heights(R)
                i0 = [i + 1 for i in range(1, len(p)) if p[i] == 0][0]
                fr = next((i + 1 for i in range(1, len(q)) if q[i] == 0), len(q) + 1)
                fib.append((p, q, i0, fr))
        small = set(gog_heights(R) for R in W.gen_gog_w(n - 1, 2))
        data[n] = (fib, small)
    qops = [(j, None, None) for j in TAGS] + [(j, a, b) for j in TAGS for a in ENDS for b in ENDS if a != b]
    ops = [(pk, qo) for pk in ('k1', 'D1first') for qo in qops]
    # per op and n: map index -> image or None, and t-change
    table = {}
    for op in ops:
        rec = {}
        for n in NS:
            fib, small = data[n]
            imgs = []
            for (p, q, i0, fr) in fib:
                pp = pop(p, i0, op[0])
                qq = qop(q, i0, fr, op[1])
                X = (pp, qq) if qq is not None else None
                if X is not None and (X not in small or not valid(pp, qq)):
                    X = None
                imgs.append((X, fph(q) - (fph(qq) if X is not None else 0)))
            rec[n] = imgs
        table[op] = rec
    found = []
    for op1 in ops:
        for op2 in ops:
            if op1 == op2:
                continue
            ok = True
            for n in NS:
                fib, small = data[n]
                A = table[op1][n]
                B = table[op2][n]
                im1, im2 = [], []
                d1, d2 = set(), set()
                for (x1, dt1), (x2, dt2) in zip(A, B):
                    if x1 is not None:
                        im1.append(x1)
                        d1.add(dt1)
                    elif x2 is not None:
                        im2.append(x2)
                        d2.add(dt2)
                    else:
                        ok = False
                        break
                if not ok:
                    break
                if not (len(im1) == len(set(im1)) == len(small) and len(im2) == len(set(im2)) == len(small)):
                    ok = False
                    break
                if not ((d1 == {0} and d2 == {1}) or (d1 == {1} and d2 == {0})):
                    ok = False
                    break
            if ok:
                found.append((op1, op2))
    print(f"operations: {len(ops)}; ordered pairs tested: {len(ops) * (len(ops) - 1)}; realisations found: {len(found)}")
    for f in found[:20]:
        print("  ", f)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Internal-consistency check of Chen et al. (2026, JCGS) Tables S1 (K = 4) and S2 (K = 5).

Every K = 4 design becomes a K = 5 design with identical alpha, power and EN0 by inserting a vacuous look
(N, R) with R equal to the previous cumulative boundary (it can never stop the trial, since cumulative counts
never decrease).  The JCGS five-stage class allows such looks (Table S2 itself contains them, e.g.
0/13, 0/21, 1/22, ...).  We insert the look at the first position where the result stays in the JCGS
parameterisation (n_k >= 1 and 0 <= R_k - R_{k-1} <= n_k), evaluate the embedded design EXACTLY with an
integer evaluator written here (no shared code), and compare it with the published five-stage design at
the same (p0, p1, alpha, beta).  A five-stage 'optimal' design with larger EN0, or a 'minimax' design with
larger N (or equal N and larger EN0), than an embedded four-stage design is not optimal/minimax in its own
class.  Prints counts; asserts it checked all 16 Table S2 rows.
"""
import json, os
from fractions import Fraction as F
from math import comb
here = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(here, '../work/A2_published_check/published_checked.json')))


def ev(design, pstr):
    P = round(float(pstr) * 100)
    dist = {0: 1}; prev = 0; scale = 1; en = F(0)
    for R, N in design:
        n = N - prev
        en += n * F(sum(dist.values()), scale)
        t = [comb(n, y) * P**y * (100 - P)**(n - y) for y in range(n + 1)]
        new = {}
        for x, w in dist.items():
            for y, v in enumerate(t):
                new[x + y] = new.get(x + y, 0) + w * v
        scale *= 100**n
        dist = {x: w for x, w in new.items() if x > R}
        prev = N
    return F(sum(dist.values()), scale), en


def parse(s):
    return [tuple(map(int, x.split('/'))) for x in s.replace(' ', '').split(',')]


def in_C(d):
    pR = pN = 0
    for R, N in d:
        if N - pN < 1 or not (0 <= R - pR <= N - pN):
            return False
        pR, pN = R, N
    return True


def embed(d4):
    for k in range(len(d4)):          # insert (R_k, N_k + 1) after stage k (k < K) ...
        R, N = d4[k]
        cand = d4[:k + 1] + [(R, N + 1)] + d4[k + 1:]
        if k + 1 < len(d4) and N + 1 >= d4[k + 1][1]:
            continue
        if k + 1 == len(d4):
            continue                  # a look after the final stage would add a patient
        if in_C(cand):
            return cand
    return None


idx = {(d['K'], d['p0'], d['alpha'], d['beta'], d['type']): d for d in D}
n = bad = 0
ctrl_ok = 0
for d in D:
    if d['K'] != 5:
        continue
    n += 1
    e = idx[(4, d['p0'], d['alpha'], d['beta'], d['type'])]
    d5, d4 = parse(d['design']), parse(e['design'])
    emb = embed(d4)
    assert emb is not None and len(emb) == 5 and in_C(emb)
    a4, en4 = ev(d4, d['p0']); b4, _ = ev(d4, d['p1'])
    ae, ene = ev(emb, d['p0']); be_, _ = ev(emb, d['p1'])
    assert (a4, en4, b4) == (ae, ene, be_)                       # vacuous look changes nothing
    assert ae <= F(d['alpha']) and be_ >= 1 - F(d['beta'])       # embedded design feasible
    a5, en5 = ev(d5, d['p0']); b5, _ = ev(d5, d['p1'])
    assert a5 <= F(d['alpha']) and b5 >= 1 - F(d['beta'])
    if d['type'] == 'optimal':
        worse = ene < en5
    else:
        worse = emb[-1][1] < d5[-1][1] or (emb[-1][1] == d5[-1][1] and ene < en5)
    if worse:
        bad += 1
    print(f"p0={d['p0']} {d['type']:8s} published K5 {d['design']:32s} N={d5[-1][1]} EN0={float(en5):.4f} | "
          f"embedded K4 {', '.join(f'{r}/{m}' for r, m in emb):32s} N={emb[-1][1]} EN0={float(ene):.4f}"
          + ("  <-- published K5 design NOT optimal in its class" if worse else ""))
# negative control: a non-vacuous insertion must change the operating characteristics
d4 = parse('1/3,10/13,17/20,26/30'); nv = [(1, 3), (2, 4)] + d4[1:]
assert ev(nv, '0.8') != ev(d4, '0.8'); ctrl_ok += 1
print(f"Table S2 rows checked: {n}; published five-stage designs beaten by the paper's own embedded four-stage "
      f"design: {bad}; negative controls passed: {ctrl_ok}")
assert n == 16

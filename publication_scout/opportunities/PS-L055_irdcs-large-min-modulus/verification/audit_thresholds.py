#!/usr/bin/env python3
"""PS-L055 threshold / boundary / hidden-assumption audit for Theorem M (standard library only).

Stages (each asserts and prints how many objects it checked):
  A. Plan inequalities of Lemmas 1-5 for the K = 45 plan, with slack; block usage; coarse differences 12..31;
     the absorber's unstated condition e + 1 <= K - 1 (red-team remark) is checked too.
  B. Lemma-level exhaustive audit: for EVERY parameter pair allowed by the hypotheses of Lemma 1, Lemma 2 and
     Lemma 3 (not just the plan's), and several t, the lemma's conclusion is checked from the definition (full
     classes, which blocks are used, moduli = I(c)). Sharpness probes: pairs that violate a hypothesis by exactly
     one are tried and the number that fail is recorded (informational: hypotheses are sufficient conditions).
  C. Lemma 5: D(B) and D(T') are each exactly [-h, h], for every admissible t <= 301.
  D. Smallest admissible t (5, 7, 11, 13: both residues mod 6) checked in full; inadmissible t (3 | t, t even)
     must be REJECTED by the definition-level check; t = 1 (excluded by the statement) is recorded, not required.
  E. Off-by-one perturbations of tight plan inequalities must break the IRDCS: W block (9,27) treated as Z-type
     (violates 2Y - X >= K + 1 by one), absorber moved to X = 13.
  F. Arithmetic identities used in the statement: 12t - h = (23t + 1)/2 and 90t/(23t+1) < 90/23.
usage: audit_thresholds.py [--json OUT]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_definition as cd  # noqa: E402

K = cd.K
summary = {'audit': 'audit_thresholds.py'}
failures = []


def req(cond, msg):
    if not cond:
        failures.append(msg)
        print('AUDIT FAIL:', msg)


def is_full(pts, n):
    p = sorted(pts)
    m = p[1] - p[0]
    a = p[0] % m or m
    return m >= 2 and p[0] >= 1 and p[-1] <= n and p == list(cd.trace(a, m, n))


def block(b, t):
    return set(range(b * t + 1, b * t + t + 1))


# ---------------------------------------------------------------------------------------------------- A
def stage_a():
    rows = []
    for (x, y) in cd.Z_PAIRS:
        rows += [('Z(%d,%d)' % (x, y), 'Y >= 2X+1', y - (2 * x + 1)), ('Z(%d,%d)' % (x, y), '2Y-X >= K+1', 2 * y - x - (K + 1))]
    for (x, y) in cd.W_PAIRS:
        rows += [('W(%d,%d)' % (x, y), '2Y-X >= K', 2 * y - x - K), ('W(%d,%d)' % (x, y), 'Y >= 2X+2', y - (2 * x + 2))]
    wins = []
    for (S, D) in cd.TRIPLES:
        wins.append(S + D)
        tag = 'T(%d,%d)' % (S, D)
        rows += [(tag, '2D >= S+1', 2 * D - (S + 1)), (tag, 'S+2D >= K+1', S + 2 * D - (K + 1)),
                 (tag, 'S >= D', S - D), (tag, 'S+D <= K-2', K - 2 - (S + D))]
    s, e = min(wins), max(wins)
    X = cd.ABSORBER_X
    rows += [('run', 'windows consecutive, each once', 0 if sorted(wins) == list(range(s, e + 1)) else -1),
             ('run', 'e >= s+1', e - (s + 1)),
             ('absorber', 's-1 >= 2X+4', (s - 1) - (2 * X + 4)),
             ('absorber', '2(s-1)-X-2 >= K', 2 * (s - 1) - X - 2 - K),
             ('absorber', 'e+1 <= K-1 (unstated in write-up)', K - 1 - (e + 1))]
    for r in rows:
        req(r[2] >= 0, 'plan inequality %s %s fails (slack %d)' % r)
    blocks = [b for p in cd.Z_PAIRS + cd.W_PAIRS for b in p] + [S for S, D in cd.TRIPLES] \
        + [S - D for S, D in cd.TRIPLES] + list(range(s - 1, e + 2)) + [X, X + 1]
    req(sorted(blocks) == list(range(K)), 'blocks not used exactly once')
    cs = sorted([y - x for x, y in cd.Z_PAIRS + cd.W_PAIRS] + [D for S, D in cd.TRIPLES] + [s - 1 - X, e - X])
    req(cs == list(range(12, 32)), 'coarse differences %s != 12..31' % cs)
    tight = [r for r in rows if r[2] == 0 and r[0] != 'run']
    print('[A] plan: %d inequalities checked, all hold; %d tight (slack 0): %s; blocks %d used once; coarse '
          'differences = 12..31' % (len(rows), len(tight), ['%s %s' % (a, b) for a, b, _ in tight], len(blocks)))
    req(len(rows) > 0, 'stage A checked nothing')
    summary['A_plan'] = {'inequalities': len(rows), 'tight': [list(r[:2]) for r in tight], 'coarse': cs}


# ---------------------------------------------------------------------------------------------------- B
def z_block(x, y, t):
    P = lambda b, o: b * t + 1 + o
    return [(P(x, j), P(y, (2 * j + 1) % t)) for j in range(t)]


def w_block(x, y, t):
    N = K * t + 1
    return [tuple(sorted((N - a, N - b))) for (a, b) in z_block(K - 1 - y, K - 1 - x, t)]


def t_block(S, D, t):
    h = (t - 1) // 2
    P = lambda b, o: b * t + 1 + o
    out = []
    for j in range(t):
        d = D * t - h + j
        s = P(S, (2 * j) % t)
        out.append((s - d, s, s + d))
    return out


def pair_conclusion(cls, x, y, c, t):
    n = K * t
    h = (t - 1) // 2
    if not all(is_full(p, n) for p in cls):
        return False
    pts = [q for p in cls for q in p]
    if len(set(pts)) != 2 * t or set(pts) != block(x, t) | block(y, t):
        return False
    return sorted(p[1] - p[0] for p in cls) == list(range(c * t - h, c * t + h + 1))


def triple_conclusion(cls, S, D, t):
    n = K * t
    h = (t - 1) // 2
    if not all(min(p) >= 1 and max(p) <= n and is_full(p, n) for p in cls):
        return False
    if set(p[1] for p in cls) != block(S, t) or set(p[0] for p in cls) != block(S - D, t):
        return False
    P = lambda b, o: b * t + 1 + o
    thirds = [P(S + D, (2 * j) % t + j - h) for j in range(t)]
    if [p[2] for p in cls] != thirds:
        return False
    return sorted(p[1] - p[0] for p in cls) == list(range(D * t - h, D * t + h + 1))


def stage_b():
    ts = [5, 7, 11, 13, 17, 19, 23, 25]
    counts = {'L1': 0, 'L2': 0, 'L3': 0}
    sharp = {'L1_viol_by_one': [0, 0], 'L2_viol_by_one': [0, 0], 'L3_viol_by_one': [0, 0]}  # [tried, failed]
    for t in ts:
        for x in range(K):
            for y in range(x + 1, K):
                h1 = y >= 2 * x + 1 and 2 * y - x >= K + 1
                if h1:
                    counts['L1'] += 1
                    req(pair_conclusion(z_block(x, y, t), x, y, y - x, t), 'Lemma 1 fails at (X,Y)=(%d,%d) t=%d' % (x, y, t))
                elif (y == 2 * x and 2 * y - x >= K + 1) or (y >= 2 * x + 1 and 2 * y - x == K):
                    sharp['L1_viol_by_one'][0] += 1
                    sharp['L1_viol_by_one'][1] += not pair_conclusion(z_block(x, y, t), x, y, y - x, t)
                h2 = 2 * y - x >= K and y >= 2 * x + 2
                if h2:
                    counts['L2'] += 1
                    req(pair_conclusion(w_block(x, y, t), x, y, y - x, t), 'Lemma 2 fails at (X,Y)=(%d,%d) t=%d' % (x, y, t))
                elif (2 * y - x == K - 1 and y >= 2 * x + 2) or (2 * y - x >= K and y == 2 * x + 1):
                    sharp['L2_viol_by_one'][0] += 1
                    sharp['L2_viol_by_one'][1] += not pair_conclusion(w_block(x, y, t), x, y, y - x, t)
        for S in range(K):
            for D in range(1, S + 1):
                hyp = [2 * D >= S + 1, S + 2 * D >= K + 1, S >= D, S + D <= K - 2]
                if all(hyp):
                    counts['L3'] += 1
                    req(triple_conclusion(t_block(S, D, t), S, D, t), 'Lemma 3 fails at (S,D)=(%d,%d) t=%d' % (S, D, t))
                elif (2 * D == S and all(hyp[1:])) or (S + 2 * D == K and hyp[0] and all(hyp[2:])):
                    sharp['L3_viol_by_one'][0] += 1
                    sharp['L3_viol_by_one'][1] += not triple_conclusion(t_block(S, D, t), S, D, t)
    print('[B] lemma-level audit over all admissible parameter pairs, t in %s: Lemma 1 %d blocks, Lemma 2 %d, '
          'Lemma 3 %d, all conclusions hold. Hypothesis violated by one [tried, conclusion failed]: %s'
          % (ts, counts['L1'], counts['L2'], counts['L3'], sharp))
    req(min(counts.values()) > 0, 'stage B checked nothing')
    summary['B_lemmas'] = {'t': ts, 'checked': counts, 'violated_by_one_tried_failed': sharp}


# ---------------------------------------------------------------------------------------------------- C
def stage_c():
    cnt = 0
    for t in range(5, 302):
        if not cd.admissible(t):
            continue
        h = (t - 1) // 2
        lo, hi = cd.thirds_sets(t)
        req((lo, hi) == cd.thirds_closed_forms(t), 'lo/hi closed form mismatch t=%d' % t)
        a1, a3 = (h, t + h + 1) if t % 6 == 1 else (h + 1, t + h)
        sigma = list(range(2 * t))
        for (a, b) in ((0, a1), (a1, t), (t, a3), (a3, 2 * t)):
            for y in range(a, b):
                sigma[y] = a + b - 1 - y
        req(sorted(sigma) == list(range(2 * t)) and all(sigma[sigma[y]] == y for y in range(2 * t)),
            'sigma not an involution t=%d' % t)
        B = (set(range(t)) - set(lo)) | set(y + t for y in hi)
        T2 = set(lo) | set(y + t for y in range(t) if y not in set(hi))
        req(B.isdisjoint(T2) and B | T2 == set(range(2 * t)), 'B, T\' not a partition of [0,2t) t=%d' % t)
        Dv = lambda y: y - sigma[y]  # sigma^{-1} = sigma
        req(sorted(Dv(y) for y in B) == list(range(-h, h + 1)), 'D(B) != [-h,h] t=%d' % t)
        req(sorted(Dv(y) for y in T2) == list(range(-h, h + 1)), "D(T') != [-h,h] t=%d" % t)
        cnt += 1
    print('[C] Lemma 5 (and thirds closed forms) checked for %d admissible t <= 301' % cnt)
    req(cnt > 0, 'stage C checked nothing')
    summary['C_lemma5_t_checked'] = cnt


# ---------------------------------------------------------------------------------------------------- D
def stage_d():
    smallest = [5, 7, 11, 13]
    recs = []
    for t in smallest:
        try:
            recs.append(cd.check_t(t))
        except cd.CheckFailure as e:
            req(False, 'smallest admissible t=%d fails: %s' % (t, e))
    print('[D] smallest admissible t: %s pass (min moduli %s)' % (smallest, [r['min_modulus'] for r in recs]))
    rejected = {}
    for t in [3, 9, 15, 21, 27, 33, 4, 6, 8, 10, 12, 14]:
        n, objs = cd.build_object(t)
        try:
            cd.check_irdcs(n, cd.to_congruences(objs))
            req(False, 'inadmissible t=%d was ACCEPTED as an IRDCS' % t)
        except cd.CheckFailure as e:
            rejected[t] = str(e).split(':')[0]
    print('[D] inadmissible t rejected by the definition-level check: %s' % rejected)
    n, objs = cd.build_object(1)
    try:
        cd.check_irdcs(n, cd.to_congruences(objs))
        t1 = 'ACCEPT (IRDCS of [1,45], moduli 12..31; outside the claim, which needs t >= 5)'
    except cd.CheckFailure as e:
        t1 = 'REJECT (%s)' % e
    print('[D] t = 1 (informational, excluded by the statement): %s' % t1)
    req(len(recs) == 4 and len(rejected) == 12, 'stage D incomplete')
    summary['D_boundary'] = {'smallest_admissible': recs, 'inadmissible_rejected': rejected, 't1_informational': t1}


# ---------------------------------------------------------------------------------------------------- E
def stage_e():
    out = {}
    for t in [5, 7, 11, 13]:
        n, objs = cd.build_object(t, z_pairs=cd.Z_PAIRS + [(9, 27)], w_pairs=[])
        try:
            cd.check_irdcs(n, cd.to_congruences(objs))
            req(False, 'W block (9,27) as Z-type accepted at t=%d' % t)
        except cd.CheckFailure as e:
            out['(9,27) as Z, t=%d' % t] = str(e).split(':')[0]
        n, objs = cd.build_object(t, absorber_x=13)
        try:
            cd.check_irdcs(n, cd.to_congruences(objs))
            req(False, 'absorber at X=13 accepted at t=%d' % t)
        except cd.CheckFailure as e:
            out['absorber X=13, t=%d' % t] = str(e).split(':')[0]
    print('[E] off-by-one plan perturbations rejected: %d of 8 %s' % (len(out), out))
    req(len(out) == 8, 'stage E: not all perturbations rejected')
    summary['E_perturbations'] = out


# ---------------------------------------------------------------------------------------------------- F
def stage_f():
    cnt = 0
    for t in range(5, 100001):
        if cd.admissible(t):
            h = (t - 1) // 2
            req(2 * (12 * t - h) == 23 * t + 1, 'min identity t=%d' % t)
            req(90 * t * 23 < 90 * (23 * t + 1), 'ratio t=%d' % t)
            req(12 * t - h >= 58, 'min modulus >= 58 t=%d' % t)
            cnt += 1
    print('[F] identities 12t-h=(23t+1)/2, 45t/((23t+1)/2) < 90/23, min >= 58: %d admissible t <= 100000' % cnt)
    summary['F_identities_t_checked'] = cnt


def main(argv):
    for st in (stage_a, stage_b, stage_c, stage_d, stage_e, stage_f):
        st()
    summary['failures'] = failures
    if '--json' in argv:
        with open(argv[argv.index('--json') + 1], 'w') as f:
            json.dump(summary, f, indent=1)
            f.write('\n')
    if failures:
        print('AUDIT FAILED: %d failures' % len(failures))
        return 1
    print('audit_thresholds: all stages pass')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

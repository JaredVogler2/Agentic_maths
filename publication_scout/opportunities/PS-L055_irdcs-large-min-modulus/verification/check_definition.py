#!/usr/bin/env python3
"""PS-L055 definition-level checker for Theorem M (mirrors verification/SPEC.md; standard library only).

Theorem M (research/P05_MPS1_CONSTRUCTION_2026-10-02.md, frozen at commit aa1ff33): for every t >= 5 with
gcd(t, 6) = 1 and h = (t - 1)/2 there is an IRDCS of [1, 45t] whose classes have 2 or 3 points and whose moduli
are exactly the integers in [12t - h, 31t + h]; its minimum modulus is (23t + 1)/2.

The object for parameter t is RE-IMPLEMENTED here from the written statement (Notation, Lemmas 1-5, plan table).
Nothing is imported from project search, generator or verification code. Committed certificates (JSON files
written by the project generator) can be checked as data with --certs; they are then also compared with the
object built here.

Every object is reduced to a list of congruences (a mod m), 1 <= a <= m. All definition checks are recomputed
from the congruences alone: the trace of (a mod m) on [1, n] is {a, a+m, a+2m, ...} intersected with [1, n].

usage:
  check_definition.py --range A B [--jobs J] [--json OUT]   all admissible t in [A, B]
  check_definition.py --t T [T ...] [--json OUT]           listed t (each must be admissible)
  check_definition.py --certs FILE [FILE ...] [--json OUT] committed certificates irdcs_n<n>_t<t>.json
  check_definition.py --emit T                             print "n k" then "C m a" lines (C checker input)
Exit status 0 only if every object passes and at least one object was checked.
"""
import json
import os
import re
import sys
import time

K = 45
# Plan table of research/P05_MPS1_CONSTRUCTION_2026-10-02.md, section "The plan (K = 45)".
Z_PAIRS = [(0, 31), (1, 29), (2, 32), (3, 25), (5, 28), (6, 26), (12, 41), (13, 30), (16, 42), (17, 44),
           (18, 43), (19, 40)]
W_PAIRS = [(9, 27)]
TRIPLES = [(20, 16), (21, 14), (22, 12), (23, 15), (24, 13)]  # (S, D)
ABSORBER_X = 14  # low blocks 14, 15


class CheckFailure(Exception):
    pass


def require(cond, msg):
    if not cond:
        raise CheckFailure(msg)


def admissible(t):
    return t >= 5 and t % 2 == 1 and t % 3 != 0


# ----------------------------------------------------------------------------------------------------------
# Construction (from the written statement only)
# ----------------------------------------------------------------------------------------------------------

def thirds_sets(t):
    """lo, hi of the 'Thirds pattern' paragraph, computed from the definition o_j = rho(j) + j - h."""
    h = (t - 1) // 2
    offs = [(2 * j) % t + j - h for j in range(t)]
    lo = sorted(o + t for o in offs if o < 0)
    hi = sorted(o - t for o in offs if o >= t)
    return lo, hi


def thirds_closed_forms(t):
    """The closed forms stated in the document (only meaningful for gcd(t, 6) = 1)."""
    h = (t - 1) // 2
    if t % 6 == 1:
        k = (t - 1) // 6
        return [h + 1 + 3 * i for i in range(k)], [1 + 3 * i for i in range(k)]
    k = (t - 5) // 6
    return [h + 1 + 3 * i for i in range(k + 1)], [3 * i for i in range(k + 1)]


def build_object(t, z_pairs=None, w_pairs=None, triples=None, absorber_x=None):
    """Return (n, objects) where objects is a list of (coarse_c, tag, points) built from Lemmas 1-5.

    The plan arguments exist only so that negative controls / boundary audits can perturb the plan."""
    z_pairs = Z_PAIRS if z_pairs is None else z_pairs
    w_pairs = W_PAIRS if w_pairs is None else w_pairs
    triples = TRIPLES if triples is None else triples
    X = ABSORBER_X if absorber_x is None else absorber_x
    h = (t - 1) // 2
    n = K * t
    N = n + 1

    def P(b, o):
        return b * t + 1 + o

    objs = []
    # Lemma 1 (Z-type): pairs {P(X, j), P(Y, (2j+1) mod t)}
    for (x, y) in z_pairs:
        for j in range(t):
            objs.append((y - x, 'Z%d,%d' % (x, y), (P(x, j), P(y, (2 * j + 1) % t))))
    # Lemma 2 (W-type): mirror mu(z) = N - z of the Z-type block on (K-1-Y, K-1-X)
    for (x, y) in w_pairs:
        xm, ym = K - 1 - y, K - 1 - x
        for j in range(t):
            objs.append((y - x, 'W%d,%d' % (x, y), (N - P(ym, (2 * j + 1) % t), N - P(xm, j))))
    # Lemma 3 (queens triples): d_j = Dt - h + j, s_j = P(S, 2j mod t), triple (s_j - d_j, s_j, s_j + d_j)
    windows = []
    for (S, D) in triples:
        windows.append(S + D)
        for j in range(t):
            d = D * t - h + j
            s = P(S, (2 * j) % t)
            objs.append((D, 'T%d,%d' % (S, D), (s - d, s, s + d)))
    # Lemma 4 / Lemma 5 (run absorber)
    s0, e0 = min(windows), max(windows)
    lo, hi = thirds_sets(t)
    if t % 6 == 1:
        a1, a3 = h, t + h + 1
    else:
        a1, a3 = h + 1, t + h
    sigma = list(range(2 * t))
    for (a, b) in ((0, a1), (a1, t), (t, a3), (a3, 2 * t)):
        for y in range(a, b):
            sigma[y] = a + b - 1 - y
    loset = set(lo)
    Bset = set(y for y in range(t) if y not in loset) | set(y + t for y in hi)
    for x in range(2 * t):
        y = sigma[x]
        if y in Bset:
            objs.append((s0 - 1 - X, 'A-B', (P(X, 0) + x, P(s0 - 1, 0) + y)))
        else:
            objs.append((e0 - X, 'A-T', (P(X, 0) + x, P(e0, 0) + y)))
    return n, objs


def to_congruences(objs):
    """Reduce each generated progression to a congruence (a mod m), 1 <= a <= m, from its two least points."""
    cong = []
    for (_c, _tag, pts) in objs:
        p = sorted(pts)
        m = p[1] - p[0]
        a = p[0] % m if m > 0 else p[0]
        if m > 0 and a == 0:
            a = m
        cong.append((a, m))
    return cong


# ----------------------------------------------------------------------------------------------------------
# Definition-level check (SPEC.md section 3)
# ----------------------------------------------------------------------------------------------------------

def trace(a, m, n):
    """{x in [1, n] : x = a (mod m)} for m >= 1."""
    first = a % m
    if first == 0:
        first = m
    return range(first, n + 1, m)


def check_irdcs(n, cong, skip=()):
    """D0-D4 of SPEC.md. Returns a dict of statistics; raises CheckFailure on any violation.

    `skip` is used ONLY by negative_controls_gate.py to show that the D4 code path rejects on its own (D4 is
    implied by D2 + D3, so no system can fail D4 while passing D3). The publication checks never pass it."""
    require(isinstance(n, int) and n >= 1, 'D0: interval length must be a positive integer')
    require(len(cong) >= 1, 'D0: empty system')
    mult = bytearray(n + 1)  # multiplicity of every x in [1, n] (saturates at 255; only ==1 / ==0 used)
    seen_moduli = set()
    sizes = {}
    traces_len = []
    for i, (a, m) in enumerate(cong):
        require(isinstance(m, int) and isinstance(a, int), 'D0: non-integer congruence %r' % ((a, m),))
        require(m >= 2, 'D1: modulus %d < 2 (class %d)' % (m, i))
        require(m not in seen_moduli, 'D1: repeated modulus %d' % m)
        seen_moduli.add(m)
        tr = trace(a, m, n)
        L = len(tr)
        require(L >= 2 or 'D3' in skip, 'D3: class %d (%d mod %d) has %d < 2 points in [1, %d]' % (i, a, m, L, n))
        traces_len.append(L)
        sizes[L] = sizes.get(L, 0) + 1
        for x in tr:
            if mult[x] < 255:
                mult[x] += 1
    uncovered = mult.count(0, 1, n + 1)
    covered_once = mult.count(1, 1, n + 1)
    require(uncovered == 0, 'D2: %d integers of [1, %d] uncovered (first: %s)'
            % (uncovered, n, [x for x in range(1, n + 1) if mult[x] == 0][:5]))
    require(covered_once == n, 'D2: %d integers of [1, %d] covered more than once (first: %s)'
            % (n - covered_once, n, [x for x in range(1, n + 1) if mult[x] > 1][:5]))
    require(sum(traces_len) == n, 'D2: class sizes sum to %d != n = %d' % (sum(traces_len), n))
    # D4 irredundancy: each class has an integer of [1, n] that no other class covers.
    for i, (a, m) in enumerate(cong):
        require(any(mult[x] == 1 for x in trace(a, m, n)),
                'D4: class %d (%d mod %d) has no point covered by it alone' % (i, a, m))
    return {'n': n, 'classes': len(cong), 'min_modulus': min(seen_moduli), 'max_modulus': max(seen_moduli),
            'class_sizes': {str(k): v for k, v in sorted(sizes.items())}}


def check_theorem_m_claims(t, n, cong, stats, objs=None, claimed_min=None):
    """C1-C6 of SPEC.md (the quantitative part of Theorem M)."""
    h = (t - 1) // 2
    require(n == 45 * t, 'C0: n = %d != 45t = %d' % (n, 45 * t))
    require(set(stats['class_sizes']) <= {'2', '3'}, 'C1: class sizes %s not in {2, 3}' % stats['class_sizes'])
    mods = sorted(m for _a, m in cong)
    require(mods == list(range(12 * t - h, 31 * t + h + 1)), 'C2: moduli are not exactly [12t-h, 31t+h]')
    require(2 * mods[0] == 23 * t + 1, 'C3: minimum modulus %d != (23t+1)/2' % mods[0])
    bound = (23 * t + 1) // 2 if claimed_min is None else claimed_min
    require(mods[0] >= bound, 'C3: minimum modulus %d < claimed bound %d' % (mods[0], bound))
    require(len(cong) == 20 * t, 'C4: %d classes != 20t' % len(cong))
    if objs is not None:
        # C5: each listed progression is the whole trace of its congruence (Fact 0)
        for (c, tag, pts), (a, m) in zip(objs, cong):
            require(sorted(pts) == list(trace(a, m, n)), 'C5: %s points %s are not the full class %d mod %d'
                    % (tag, sorted(pts), a, m))
        # C6: each coarse object fills I(c) = [ct-h, ct+h]
        groups = {}
        for (c, tag, _pts), (_a, m) in zip(objs, cong):
            groups.setdefault((tag, c), []).append(m)
        for (tag, c), ms in groups.items():
            require(sorted(ms) == list(range(c * t - h, c * t + h + 1)), 'C6: object %s moduli != I(%d)' % (tag, c))
        lo, hi = thirds_sets(t)
        require((lo, hi) == thirds_closed_forms(t), 'C6: lo/hi closed forms disagree with the definition')


def check_t(t):
    """Build and fully check the Theorem M object for one t. Returns a JSON-able record."""
    require(admissible(t), 't = %d is not admissible (t >= 5, gcd(t, 6) = 1)' % t)
    n, objs = build_object(t)
    cong = to_congruences(objs)
    stats = check_irdcs(n, cong)
    check_theorem_m_claims(t, n, cong, stats, objs)
    return {'t': t, 'n': n, 'classes': stats['classes'], 'min_modulus': stats['min_modulus'],
            'max_modulus': stats['max_modulus'], 'class_sizes': stats['class_sizes']}


CERT_RE = re.compile(r'^irdcs_n(\d+)_t(\d+)\.json$')


def check_cert(path):
    """Check a committed certificate as data: filename <-> parameter consistency, D0-D4, C0-C4, and equality
    (as a set of congruences) with the object built here from the statement."""
    base = os.path.basename(path)
    mo = CERT_RE.match(base)
    require(mo is not None, 'certificate filename %s does not match irdcs_n<n>_t<t>.json' % base)
    n_name, t = int(mo.group(1)), int(mo.group(2))
    with open(path) as f:
        d = json.load(f)
    require(d['n'] == n_name == 45 * t, '%s: n field %r / filename n %d / 45t %d disagree' % (base, d['n'], n_name, 45 * t))
    require(admissible(t), '%s: t = %d not admissible' % (base, t))
    cong = []
    for cls in d['classes']:
        first, m = cls
        require(type(first) is int and type(m) is int and 1 <= first <= m,
                '%s: malformed class %r (need integers 1 <= first point <= modulus)' % (base, cls))
        a = first % m or m
        cong.append((a, m))
    stats = check_irdcs(d['n'], cong)
    check_theorem_m_claims(t, d['n'], cong, stats)
    require(d.get('min_modulus') == stats['min_modulus'], '%s: stated min_modulus %r != actual %d'
            % (base, d.get('min_modulus'), stats['min_modulus']))
    n2, objs = build_object(t)
    require(sorted(cong) == sorted(to_congruences(objs)), '%s: differs from the object built from the statement' % base)
    return {'file': base, 't': t, 'n': d['n'], 'classes': stats['classes'], 'min_modulus': stats['min_modulus']}


def _worker(t):
    try:
        return ('ok', check_t(t))
    except CheckFailure as e:
        return ('fail', {'t': t, 'reason': str(e)})


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    out_json = None
    if '--json' in argv:
        i = argv.index('--json')
        out_json = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    jobs = 1
    if '--jobs' in argv:
        i = argv.index('--jobs')
        jobs = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    mode = argv[0]
    t0 = time.time()
    records, failures = [], []
    if mode == '--emit':
        t = int(argv[1])
        n, objs = build_object(t)
        cong = to_congruences(objs)
        out = ['%d %d' % (n, len(cong))] + ['C %d %d' % (m, a) for a, m in cong]
        sys.stdout.write('\n'.join(out) + '\n')
        return 0
    if mode == '--certs':
        for p in argv[1:]:
            try:
                records.append(check_cert(p))
            except CheckFailure as e:
                failures.append({'file': p, 'reason': str(e)})
        kind = 'committed certificates'
    else:
        if mode == '--range':
            A, B = int(argv[1]), int(argv[2])
            ts = [t for t in range(A, B + 1) if admissible(t)]
        elif mode == '--t':
            ts = [int(x) for x in argv[1:]]
        else:
            print('unknown mode %s' % mode)
            return 2
        if jobs > 1 and len(ts) > 1:
            import multiprocessing as mp
            # largest t first for load balance; results re-sorted below
            with mp.Pool(jobs) as pool:
                res = pool.map(_worker, sorted(ts, reverse=True), chunksize=1)
        else:
            res = [_worker(t) for t in ts]
        for status, rec in res:
            (records if status == 'ok' else failures).append(rec)
        records.sort(key=lambda r: r['t'])
        kind = 'Theorem M objects (admissible t)'
    elapsed = time.time() - t0
    n_classes = sum(r['classes'] for r in records)
    n_points = sum(r['n'] for r in records)
    summary = {'checker': 'check_definition.py', 'mode': mode, 'objects_checked': len(records),
               'objects_failed': len(failures), 'classes_checked': n_classes, 'points_checked': n_points,
               'seconds': round(elapsed, 2), 'failures': failures,
               't_values': [r['t'] for r in records] if 't' in (records[0] if records else {}) else [],
               'sample': records[:3] + records[-2:]}
    print('checked %d %s: %d classes, %d covered points, %d failures, %.1fs'
          % (len(records), kind, n_classes, n_points, len(failures), elapsed))
    for f in failures[:10]:
        print('FAIL', f)
    if out_json:
        with open(out_json, 'w') as f:
            json.dump(summary, f, indent=1)
            f.write('\n')
    if failures:
        return 1
    if not records:
        print('FAIL: zero objects checked')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

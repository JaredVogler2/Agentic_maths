#!/usr/bin/env python3
"""PS-L055 negative controls for check_definition.py (standard library only).

Each control mutates a correct Theorem M object and asserts that the definition-level checker REJECTS it, and
that the rejection comes from the expected clause of SPEC.md (D1-D4 = definition of IRDCS, C0-C3 = quantitative
claims). Positive controls (the unmutated objects) must pass. Exit 0 only if every control behaves as expected
and the number of controls is > 0.

usage: negative_controls_gate.py [--json OUT] [--seed S]
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_definition as cd  # noqa: E402  (the checker under test, same folder)

T_ALL_DROPS = (5, 7)              # every single class dropped
T_SAMPLED = (11, 13, 25, 49, 97)  # sampled mutations


def outcome(fn):
    try:
        fn()
        return 'ACCEPT', ''
    except cd.CheckFailure as e:
        return 'REJECT', str(e)


def full_check(t, n, cong, claimed_min=None, skip=()):
    def run():
        stats = cd.check_irdcs(n, cong, skip=skip)
        cd.check_theorem_m_claims(t, n, cong, stats, claimed_min=claimed_min)
    return run


def definition_only(n, cong, skip=()):
    return lambda: cd.check_irdcs(n, cong, skip=skip)


def main(argv):
    out_json = None
    seed = 20261003
    if '--json' in argv:
        out_json = argv[argv.index('--json') + 1]
    if '--seed' in argv:
        seed = int(argv[argv.index('--seed') + 1])
    rng = random.Random(seed)
    results = []
    bad = []

    def expect(label, t, want, fn, codes=None):
        got, why = outcome(fn)
        ok = (got == want) and (want == 'ACCEPT' or codes is None or why.split(':')[0] in codes)
        results.append({'label': label, 't': t, 'expected': want, 'got': got, 'reason': why, 'ok': ok})
        if not ok:
            bad.append(results[-1])

    for t in T_ALL_DROPS + T_SAMPLED:
        n, objs = cd.build_object(t)
        cong = cd.to_congruences(objs)
        k = len(cong)
        h = (t - 1) // 2
        # positive control
        expect('unmutated object', t, 'ACCEPT', full_check(t, n, cong))
        # 1. drop a congruence (every class for small t, 25 sampled otherwise) -> uncovered points (D2)
        idx = range(k) if t in T_ALL_DROPS else rng.sample(range(k), 25)
        for i in idx:
            expect('drop class %d' % i, t, 'REJECT', definition_only(n, cong[:i] + cong[i + 1:]), {'D2'})
        # 2. duplicate a modulus: class i takes the modulus of class j (residue kept) -> D1
        for _ in range(10):
            i, j = rng.sample(range(k), 2)
            mut = list(cong)
            mut[i] = (cong[i][0] % cong[j][1] or cong[j][1], cong[j][1])
            expect('class %d takes modulus of class %d' % (i, j), t, 'REJECT', definition_only(n, mut), {'D1'})
        # 3. shift a residue by +1 -> overlap / gap (D2) or a 1-point class (D3)
        for _ in range(10):
            i = rng.randrange(k)
            a, m = cong[i]
            mut = list(cong)
            mut[i] = (a % m + 1, m)
            expect('shift residue of class %d by +1' % i, t, 'REJECT', definition_only(n, mut), {'D2', 'D3'})
        # 4. swap the residues of two classes -> D2 (or D3)
        i, j = rng.sample(range(k), 2)
        mut = list(cong)
        mut[i] = (cong[j][0] % cong[i][1] or cong[i][1], cong[i][1])
        mut[j] = (cong[i][0] % cong[j][1] or cong[j][1], cong[j][1])
        expect('swap residues of classes %d,%d' % (i, j), t, 'REJECT', definition_only(n, mut), {'D2', 'D3'})
        # 5. shrink the minimum modulus: minimum-modulus class (a, m0) -> (a, m0 - 1)
        i0 = min(range(k), key=lambda i: cong[i][1])
        a0, m0 = cong[i0]
        mut = list(cong)
        mut[i0] = (a0 % (m0 - 1) or (m0 - 1), m0 - 1)
        expect('minimum modulus %d -> %d' % (m0, m0 - 1), t, 'REJECT', full_check(t, n, mut), {'D1', 'D2', 'D3', 'C2', 'C3'})
        # 6. claim a larger minimum modulus than the object has (threshold off by one) -> C3
        expect('claimed bound (23t+1)/2 + 1', t, 'REJECT', full_check(t, n, cong, claimed_min=m0 + 1), {'C3'})
        expect('claimed bound (23t+1)/2 exactly', t, 'ACCEPT', full_check(t, n, cong, claimed_min=(23 * t + 1) // 2))
        # 7. restricted condition: split a 2-point class into two 1-point classes with fresh moduli > n -> D3
        pair = next(i for i in range(k) if len(cd.trace(cong[i][0], cong[i][1], n)) == 2)
        a, m = cong[pair]
        x1, x2 = list(cd.trace(a, m, n))
        mut = cong[:pair] + cong[pair + 1:] + [(x1, n + 3), (x2, n + 5)]
        expect('split pair class %d into two singletons' % pair, t, 'REJECT', definition_only(n, mut), {'D3'})
        # 8. add an empty class (modulus n + 7, residue 0) -> D3; with D3 switched off, D4 must still reject
        mut = cong + [(n + 7, n + 7)]
        expect('add empty class', t, 'REJECT', definition_only(n, mut), {'D3'})
        expect('add empty class, D3 disabled (exercise D4 path)', t, 'REJECT',
               definition_only(n, mut, skip=('D3',)), {'D4'})
        # 9. add a class with an unused modulus that covers already-covered points -> D2
        mfree = 31 * t + h + 1
        expect('add class 1 mod %d (unused modulus)' % mfree, t, 'REJECT', definition_only(n, cong + [(1, mfree)]), {'D2'})
        # 10. wrong interval length n - 1, n + 1: rejected at definition level
        expect('same congruences on [1, n-1]', t, 'REJECT', definition_only(n - 1, cong), {'D2', 'D3'})
        expect('same congruences on [1, n+1]', t, 'REJECT', definition_only(n + 1, cong), {'D2', 'D3'})
        # 11. modulus 1 / modulus 0 guard
        mut = list(cong)
        mut[0] = (1, 1)
        expect('modulus 1', t, 'REJECT', definition_only(n, mut), {'D1'})
        # 12. claims-only controls (review 2026-10-03): the C-clauses C0, C1, C2, C5, C6 are otherwise never reached
        #     by a mutation (the D-clauses fire first), so each is exercised directly on check_theorem_m_claims with
        #     the true IRDCS statistics and one claim-level input falsified. (C4 and the equality part of C3 are
        #     implied by C2, so they cannot fire on their own.)
        stats = cd.check_irdcs(n, cong)

        def claims(tt, cg, st, ob):
            return lambda: cd.check_theorem_m_claims(tt, n, cg, st, ob)
        expect('claims: object of t=%d checked as t=%d (C0)' % (t, t + 2), t, 'REJECT',
               claims(t + 2, cong, stats, objs), {'C0'})
        st4 = dict(stats, class_sizes=dict(stats['class_sizes'], **{'4': 1}))
        expect('claims: a 4-point class in the size statistics (C1)', t, 'REJECT', claims(t, cong, st4, objs), {'C1'})
        imax = max(range(k), key=lambda i: cong[i][1])
        mut = list(cong)
        mut[imax] = (1, 31 * t + h + 1)
        expect('claims: maximum modulus 31t+h -> 31t+h+1 (C2)', t, 'REJECT', claims(t, mut, stats, None), {'C2'})
        mut = list(cong)
        mut[i0] = (1, 12 * t - h - 1)
        expect('claims: minimum modulus 12t-h -> 12t-h-1 (C2)', t, 'REJECT', claims(t, mut, stats, None), {'C2'})
        ipair = next(i for i in range(k) if len(objs[i][2]) == 2)
        c_, tag_, (p0, p1) = objs[ipair]
        m_ = abs(p1 - p0)
        mobjs = list(objs)
        mobjs[ipair] = (c_, tag_, (p0 + m_, p1 + m_) if p0 + m_ <= n and p1 + m_ <= n else (p0 - m_, p1 - m_))
        expect('claims: a listed pair is not the full class (C5)', t, 'REJECT',
               claims(t, cd.to_congruences(mobjs), stats, mobjs), {'C5'})
        mobjs = list(objs)
        c_, tag_, pts_ = objs[0]
        mobjs[0] = (c_ + 1, tag_, pts_)
        expect('claims: one class assigned to coarse difference c+1 (C6)', t, 'REJECT',
               claims(t, cong, stats, mobjs), {'C6'})

    n_reject = sum(1 for r in results if r['expected'] == 'REJECT')
    n_accept = sum(1 for r in results if r['expected'] == 'ACCEPT')
    print('negative controls: %d mutated objects expected REJECT, %d positive controls expected ACCEPT; '
          '%d behaved unexpectedly' % (n_reject, n_accept, len(bad)))
    for r in bad[:20]:
        print('UNEXPECTED', r)
    summary = {'gate': 'negative_controls_gate.py', 'seed': seed, 'controls_total': len(results),
               'expected_reject': n_reject, 'expected_accept': n_accept, 'unexpected': bad,
               'reason_codes_seen': sorted(set(r['reason'].split(':')[0] for r in results if r['reason'])),
               't_values': list(T_ALL_DROPS + T_SAMPLED)}
    if out_json:
        with open(out_json, 'w') as f:
            json.dump(summary, f, indent=1)
            f.write('\n')
    if n_reject == 0 or n_accept == 0:
        print('FAIL: zero controls run')
        return 1
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

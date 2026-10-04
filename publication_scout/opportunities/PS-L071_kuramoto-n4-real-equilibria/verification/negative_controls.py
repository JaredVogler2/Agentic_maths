#!/usr/bin/env python3
"""PS-L071 negative controls, assumption audit and family stress for the minimal checker (standard library only).

Stages (selected with --stage):
  audit     hidden-assumption audit from the definition: sum_{i=1..4} E_i == 0 identically (so dropping the i = 4
            equation with P4 = -(P1+P2+P3) loses nothing); all six couplings of F05 and F08(N=20) exactly > 0;
            F08 JSON equals the family formula at N = 20.
  controls  instances whose published/recorded exact counts are below 20 must be reported with exactly that count
            (the checker is not counting blindly), a coupling mutation of F05 must not be reported as 20, and two
            tampered certificates must be rejected (S2 / S6 assertions fire).
  family    F08 formula b = N^3 + N*beta, P = (6, 9, -27) rebuilt from the definition: N = 17 -> 18 real (control),
            N = 18 and N = 30 -> 20 real (stress beyond the frozen N = 20 file).
Writes a JSON summary with --json; exits non-zero on any unexpected outcome.
"""
import argparse
import json
import os
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
OPP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import minimal_checker as mc  # noqa: E402  (the reviewer-sized checker in this folder)

BETA = {(1, 2): -7, (1, 3): 7, (1, 4): -8, (2, 3): 7, (2, 4): -7, (3, 4): 8}
F08_P = [Fraction(6), Fraction(9), Fraction(-27)]


def family(N):
    b = {}
    for (i, k), be in BETA.items():
        b[(i, k)] = b[(k, i)] = Fraction(N ** 3 + N * be)
    return b, list(F08_P)


def run(b, P, **kw):
    return mc.certify(b, P, **kw)


def stage_audit():
    out = {'checks': []}
    # 1. sum of the four equations from the definition is identically zero
    b, P = mc.parse_params(os.path.join(OPP, 'findings/F05_twenty-real-positive-coupling/certificate_params.json'))
    S = {1: mc.unit(0), 2: mc.unit(2), 3: mc.unit(4)}
    Cc = {1: mc.unit(1), 2: mc.unit(3), 3: mc.unit(5)}
    P4 = -(P[0] + P[1] + P[2])
    Pall = P + [P4]
    total = {}

    def add(m, c):
        total[m] = total.get(m, 0) + c
        if total[m] == 0:
            del total[m]
    # E_i with s4 = 0, c4 = 1 written as a list of (monomial-or-const, coefficient) for sin(th_i - th_k)
    def sin_diff(i, k):
        # s_i c_k - c_i s_k
        si = S.get(i)
        ci = Cc.get(i)
        sk = S.get(k)
        ck = Cc.get(k)
        terms = []
        if si is not None:
            terms.append((si if k == 4 else mc.mmul(si, ck), 1))
        if k != 4 and i != 4:
            terms.append((mc.mmul(ci, sk), -1))
        if i == 4:  # s4 = 0, c4 = 1: sin(0 - th_k) = -s_k
            terms.append((sk, -1))
        return terms
    for i in (1, 2, 3, 4):
        for k in (1, 2, 3, 4):
            if k != i:
                for m, sgn in sin_diff(i, k):
                    add(m, sgn * b[(i, k)])
        add(mc.ZERO, -Pall[i - 1])
    assert total == {}, 'sum of E_1..E_4 is not identically zero: %r' % total
    out['checks'].append('sum_{i=1..4} E_i == 0 identically (F05 parameters, P4 = -(P1+P2+P3))')
    # 2. positivity
    for name, path in [('F05', 'findings/F05_twenty-real-positive-coupling/certificate_params.json'),
                       ('F08_N20', 'findings/F08_integer-family-twenty-real/family_N20.json')]:
        bb, _ = mc.parse_params(os.path.join(OPP, path))
        assert all(v > 0 for v in bb.values()), name + ': a coupling is not positive'
        out['checks'].append(name + ': all six couplings > 0 (exact)')
    # 3. F08 file equals the family formula
    bb, PP = mc.parse_params(os.path.join(OPP, 'findings/F08_integer-family-twenty-real/family_N20.json'))
    fb, fP = family(20)
    assert bb == fb and PP == fP, 'family_N20.json differs from the F08 formula at N = 20'
    out['checks'].append('family_N20.json == formula(N=20)')
    # 4. the F05 P4 and the claim of nonzero small injections
    out['F05_P'] = [str(x) for x in Pall]
    out['objects_checked'] = len(out['checks'])
    return out


CONTROLS = [
    ('F05 rounded to 1e-4 (cand20_pos_den10000)', 'work/A3_discriminant_search/cert/cand20_pos_den10000.json', 16),
    ('F02 certified 18 (P = 0, signed)', 'findings/F02_certified-18-real-p0/certificate_params.json', 18),
    ('F04 certified 16 (positive)', 'findings/F04_positive-coupling-16-real/certificate_params.json', 16),
    ('third20 rounded to 1e-3', 'work/A3_discriminant_search/cert/third20_posP_s22_maxcv_den1000.json', 14),
]


def stage_controls():
    res = {'count_controls': [], 'mutations': [], 'tamper': [], 'unexpected': []}
    for name, path, want in CONTROLS:
        b, P = mc.parse_params(os.path.join(OPP, path))
        r = run(b, P)
        ok = r['D'] == 20 and r['squarefree'] and r['n_real'] == want
        res['count_controls'].append({'name': name, 'path': path, 'expected_real': want, 'D': r['D'],
                                      'n_real': r['n_real'], 'ok': ok, 'seconds': r['seconds']})
        print(json.dumps(res['count_controls'][-1])); sys.stdout.flush()
        if not ok:
            res['unexpected'].append(name)
    # coupling mutation of F05: b12 -> 2*b12 must not be reported as a 20-real certificate
    b, P = mc.parse_params(os.path.join(OPP, 'findings/F05_twenty-real-positive-coupling/certificate_params.json'))
    b2 = dict(b)
    b2[(1, 2)] = b2[(2, 1)] = 2 * b[(1, 2)]
    r = run(b2, P)
    ok = not (r['D'] == 20 and r['squarefree'] and r['n_real'] == 20)
    res['mutations'].append({'name': 'F05 with b12 doubled', 'D': r['D'], 'n_real': r['n_real'],
                             'rejected_as_20': ok})
    print(json.dumps(res['mutations'][-1])); sys.stdout.flush()
    if not ok:
        res['unexpected'].append('mutation b12 doubled reported 20 real')
    # tampered certificates: the checker's own assertions must fire
    bN, PN = family(20)
    for mode, expect_msg in [('drop_gb', ('S-pair', 'input polynomial', 'not zero-dimensional', 'cyclic')),
                             ('rur', ('does not vanish', 'sum u_j'))]:
        try:
            run(bN, PN, tamper=mode)
            fired = None
        except AssertionError as e:
            fired = str(e)
        ok = fired is not None and any(m in fired for m in expect_msg)
        res['tamper'].append({'mode': mode, 'assertion': fired, 'rejected': ok})
        print(json.dumps(res['tamper'][-1])); sys.stdout.flush()
        if not ok:
            res['unexpected'].append('tamper ' + mode + ' not rejected')
    res['objects_checked'] = len(res['count_controls']) + len(res['mutations']) + len(res['tamper'])
    return res


def stage_family():
    res = {'members': [], 'unexpected': []}
    for N, want in [(17, 18), (18, 20), (30, 20)]:
        b, P = family(N)
        r = run(b, P)
        ok = r['D'] == 20 and r['squarefree'] and r['n_real'] == want
        res['members'].append({'N': N, 'expected_real': want, 'D': r['D'], 'n_real': r['n_real'], 'ok': ok,
                               'seconds': r['seconds']})
        print(json.dumps(res['members'][-1])); sys.stdout.flush()
        if not ok:
            res['unexpected'].append(N)
    res['objects_checked'] = len(res['members'])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', choices=['audit', 'controls', 'family'], required=True)
    ap.add_argument('--json')
    a = ap.parse_args()
    t0 = time.time()
    out = {'audit': stage_audit, 'controls': stage_controls, 'family': stage_family}[a.stage]()
    out['seconds'] = round(time.time() - t0, 1)
    out.setdefault('unexpected', [])
    print('stage %s: objects checked: %d; unexpected: %r' % (a.stage, out['objects_checked'], out['unexpected']))
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    sys.exit(1 if out['unexpected'] else 0)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Exact verifier of a cycle-inequality dual certificate for a PESP weighted-slack lower bound (PS-L072).
Independent of the search code: re-reads the instance, re-derives every cycle's residue r from the instance,
checks every cycle is a closed walk using each arc at most once, and evaluates the bound in exact rationals.

Certificate: {"cuts": [{"cycle": [[activity_id, +1|-1(, flip 0|1)], ...], "y": nonneg number}, ...]}
A flipped arc (flip=1) is read as the reversed activity with bounds [-u, -l] and slack cap - s (an equivalent PESP);
the cut is the simple cycle inequality of the transformed cycle (flip inequality), written back in s.
Bound (proof in SPEC.md): for slack s = x - l, 0 <= s <= cap, every cycle gives
   (T-r) * sum_{C+} s + r * sum_{C-} s >= r (T-r)      (r != 0)
With colsum_a = sum_C y_C coef_{C,a} and mu_a = max(0, colsum_a - w_a):
   OPT >= max( sum_C y_C r_C (T-r_C) - sum_a mu_a cap_a ,  lambda * sum_C y_C r_C (T-r_C) ),
   lambda = min(1, min_a w_a / colsum_a).  The integer bound is the ceiling (objective is integral).
Usage: check_lb_certificate.py INSTANCE CERT [CLAIMED_INT_LB]"""
import sys, json, math
from fractions import Fraction
T = 60

def load_instance(path):
    acts = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'): continue
        n, o, t, l, u, w = map(int, line.split(';'))
        assert n not in acts
        acts[n] = (o, t, l, u, w)
    return acts

def verify(acts, cert):
    total = Fraction(0); colsum = {}
    ncuts = 0
    for k, cut in enumerate(cert['cuts']):
        y = Fraction(cut['y'])
        if y < 0: raise ValueError('cut %d: negative multiplier' % k)
        cyc = cut['cycle']
        if len(cyc) < 1: raise ValueError('cut %d: empty cycle' % k)
        used = set()
        # walk: forward arc goes O->H, backward arc goes H->O (geometric traversal is unchanged by flipping)
        start = None; cur = None
        for e in cyc:
            a, sg = e[0], e[1]; fl = e[2] if len(e) > 2 else 0
            if fl not in (0, 1): raise ValueError('cut %d: bad flip flag' % k)
            if a not in acts: raise ValueError('cut %d: unknown activity %d' % (k, a))
            if sg not in (1, -1): raise ValueError('cut %d: bad sign' % k)
            if a in used: raise ValueError('cut %d: activity %d used twice' % (k, a))
            used.add(a)
            o, t = acts[a][0], acts[a][1]
            frm, to = (o, t) if sg == 1 else (t, o)
            if start is None: start = frm
            elif frm != cur: raise ValueError('cut %d: walk broken at activity %d' % (k, a))
            cur = to
        if cur != start: raise ValueError('cut %d: walk not closed' % k)
        # transformed cycle: unflipped arc keeps (sign sg, lower l); flipped arc gets sign -sg and lower -u
        d = 0
        for e in cyc:
            a, sg = e[0], e[1]; fl = e[2] if len(e) > 2 else 0
            d += sg * acts[a][2] if not fl else (-sg) * (-acts[a][3])
        r = (-d) % T
        if r == 0: raise ValueError('cut %d: residue 0 (no valid cut)' % k)
        # cut: sum_unflipped c(sg) s_a + sum_flipped c(-sg) (cap_a - s_a) >= r (T - r),  c(+1)=T-r, c(-1)=r
        const = 0
        for e in cyc:
            a, sg = e[0], e[1]; fl = e[2] if len(e) > 2 else 0
            if not fl:
                cf = (T - r) if sg == 1 else r
            else:
                cc = r if sg == 1 else (T - r)
                cf = -cc; const += cc * (acts[a][3] - acts[a][2])
            colsum[a] = colsum.get(a, Fraction(0)) + y * cf
        total += y * (r * (T - r) - const)
        ncuts += 1
    pen = sum(max(Fraction(0), cs - acts[a][4]) * (acts[a][3] - acts[a][2]) for a, cs in colsum.items())
    lb1 = total - pen
    if all(cs >= 0 for cs in colsum.values()):
        lam = min([Fraction(1)] + [Fraction(acts[a][4]) / cs for a, cs in colsum.items() if cs > acts[a][4]])
        lb2 = lam * total
    else:
        lb2 = Fraction(0)  # scaled form not used when some coefficient is negative
    lb = max(lb1, lb2, Fraction(0))
    return ncuts, len(colsum), lb1, lb2, lb

if __name__ == '__main__':
    acts = load_instance(sys.argv[1]); cert = json.load(open(sys.argv[2]))
    ncuts, narcs, lb1, lb2, lb = verify(acts, cert)
    assert ncuts > 0, 'empty certificate'
    ilb = math.ceil(lb)
    print('checked %d cuts touching %d activities of %d' % (ncuts, narcs, len(acts)))
    print('LB (penalty form) = %.6f, LB (scaled form) = %.6f' % (float(lb1), float(lb2)))
    print('CERTIFIED INTEGER LB =', ilb)
    if len(sys.argv) > 3:
        assert ilb >= int(sys.argv[3]), 'claimed LB %s not certified' % sys.argv[3]
        print('claimed LB', sys.argv[3], 'certified')

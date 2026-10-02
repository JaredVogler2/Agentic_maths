"""Blow up a coarse plan (coarse.py output) into a fine IRDCS of [1, K t] and check it.

usage: python3 build.py PLAN.json t [t ...]      (PLAN.json: one JSON line from coarse.py)
       writes certs/K{K}_t{t}.json in the P05 certificate format {"n", "min_modulus", "classes":[[r,m],...]}
"""
import sys, json, os
from gadgets import po_z, po_w, tq, tr, qq, mirror, pi_z, chain_pieces, pieces_C, check


def blow_up(K, plan, t):
    assert t % 2 == 1 and t % 3 != 0 and t >= 5
    lo, mid, hi = chain_pieces(t)
    PS = {'A': {'lo': lo, 'mid': mid, 'hi': hi}, 'C': dict(zip(('lo', 'mid', 'hi'), pieces_C(t)))}
    cl = []
    for name, args in plan:
        if name == 'PZ':
            cl += po_z(args[0], args[1], t, K)
        elif name == 'PW':
            cl += po_w(args[0], args[1], t, K)
        elif name in ('TQ', 'MTQ', 'TR', 'MTR', 'QQ', 'MQQ'):
            g = {'TQ': tq, 'TR': tr, 'QQ': qq}[name.lstrip('M')](args[0], args[1], t, K)
            cl += mirror(g, t, K) if name.startswith('M') else g
        elif name.lstrip('M')[:2] == 'AZ':
            P = PS[name[-1]]
            X, asg = args
            g = []
            for j in range(t):
                o = pi_z(j, t)
                tau = [k for k in P if o in P[k]][0]
                g.append([X * t + 1 + j, asg[tau] * t + 1 + o])
            cl += mirror(g, t, K) if name.startswith('M') else g
        elif name.lstrip('M')[:2] == 'AS':
            P = PS[name[-1]]
            asg, Y = args
            g = []
            for j in range(t):
                tau = [k for k in P if j in P[k]][0]
                g.append([asg[tau] * t + 1 + j, Y * t + 1 + pi_z(j, t)])
            cl += mirror(g, t, K) if name.startswith('M') else g
        else:
            raise ValueError(name)
    n = K * t
    cl = [[p for p in c if 1 <= p <= n] for c in cl]  # truncated gadgets: points outside [1,n] are dropped
    return cl


def to_cert(cl, n):
    classes = []
    for c in cl:
        d = c[1] - c[0]
        classes.append([c[0], d])  # c[0] <= d, so c[0] is the least positive residue
    classes.sort(key=lambda x: x[1])
    return {'n': n, 'min_modulus': min(m for _, m in classes), 'classes': classes}


if __name__ == '__main__':
    rec = json.loads(open(sys.argv[1]).read().strip().splitlines()[0])
    K, plan = rec['K'], rec['plan']
    os.makedirs('certs', exist_ok=True)
    for t in map(int, sys.argv[2:]):
        cl = blow_up(K, plan, t)
        n = K * t
        ok, msg, mm = check(cl, n)
        print('K=%d t=%d n=%d: %s min modulus %s' % (K, t, n, msg, mm), flush=True)
        if ok:
            json.dump(to_cert(cl, n), open('certs/K%d_t%d.json' % (K, t), 'w'))

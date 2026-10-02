"""Blow up a coarse6 plan into a fine IRDCS of [1, K t] and check it.

Run absorbers are solved per t by CP-SAT (exact bipartite matching whose differences fill the two moduli intervals);
everything else is explicit.  usage: python3 build6.py plans/K45.json t [t ...]
Writes certs6/K{K}_t{t}.json in the P05 certificate format.
"""
import sys, json, os
from ortools.sat.python import cp_model
from gadgets import po_z, po_w, tq, qq, mirror, check, h_of


def absorb(L, F, Ds, tl=120):
    """Bijection L -> F with differences y - x exactly the set Ds. Returns list of pairs or None."""
    Fs = set(F)
    m = cp_model.CpModel()
    v = {}
    for x in L:
        for D in Ds:
            if x + D in Fs:
                v[x, D] = m.NewBoolVar('')
    byx, byD, byy = {}, {}, {}
    for (x, D), var in v.items():
        byx.setdefault(x, []).append(var)
        byD.setdefault(D, []).append(var)
        byy.setdefault(x + D, []).append(var)
    for x in L:
        m.AddExactlyOne(byx.get(x, []))
    for D in Ds:
        m.AddExactlyOne(byD.get(D, []))
    for y in F:
        m.AddExactlyOne(byy.get(y, []))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = 4
    r = s.Solve(m)
    if r not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None
    return [[x, x + D] for (x, D), var in v.items() if s.Value(var)]


def blow_up(K, plan, t):
    assert t % 2 == 1 and t % 3 != 0 and t >= 5
    h = h_of(t)
    n = K * t
    cl = []
    thirds = {False: {}, True: {}}  # mirrored? -> window -> list of unmirrored third positions
    for name, args in plan:
        if name == 'PZ':
            cl += po_z(args[0], args[1], t, K)
        elif name == 'PW':
            cl += po_w(args[0], args[1], t, K)
        elif name in ('TQ', 'MTQ'):
            S, D = args
            g = tq(S, D, t, K)
            thirds[name == 'MTQ'].setdefault(S + D, []).extend(c[2] for c in g)
            cl += mirror(g, t, K) if name == 'MTQ' else g
        elif name in ('QQ', 'MQQ'):
            raise NotImplementedError('QQ absorbers')
    for name, args in plan:
        if not name.startswith('ABS'):
            continue
        mir = name.startswith('ABSM')
        s, e, X, tag = args
        r = e - s + 1
        Xp = X + 1 if tag == 'g1' else X + r
        occ = set()
        for w in range(s, e + 1):
            occ |= set(thirds[mir].get(w, []))
        F = [y for y in range((s - 1) * t + 1, (e + 2) * t + 1) if y not in occ]
        L = list(range(X * t + 1, X * t + t + 1)) + list(range(Xp * t + 1, Xp * t + t + 1))
        c1, c2 = (s - 1) - X, (e + 1) - Xp
        Ds = list(range(c1 * t - h, c1 * t + h + 1)) + list(range(c2 * t - h, c2 * t + h + 1))
        assert len(F) == 2 * t, (len(F), args)
        pairs = absorb(L, F, Ds)
        if pairs is None:
            raise RuntimeError('absorber failed %r t=%d' % (args, t))
        cl += mirror(pairs, t, K) if mir else pairs
    cl = [[p for p in c if 1 <= p <= n] for c in cl]
    return cl


def to_cert(cl, n):
    classes = sorted(([c[0], c[1] - c[0]] for c in cl), key=lambda x: x[1])
    return {'n': n, 'min_modulus': min(m for _, m in classes), 'classes': classes}


if __name__ == '__main__':
    rec = json.load(open(sys.argv[1]))
    K, plan = rec['K'], rec['plan']
    os.makedirs('certs6', exist_ok=True)
    for t in map(int, sys.argv[2:]):
        cl = blow_up(K, plan, t)
        n = K * t
        ok, msg, mm = check(cl, n)
        print('K=%d t=%d n=%d: %s; min modulus %s; ratio n/minmod %.3f' % (K, t, n, msg, mm, n / mm if mm else 0), flush=True)
        if ok:
            json.dump(to_cert(cl, n), open('certs6/K%d_t%d.json' % (K, t), 'w'))

#!/usr/bin/env python3
"""Red-team independent checker (written from the PESP definition, not from project code).

Usage:
  rt_verify.py sol INSTANCE SOLFILE            -> objective, feasibility (union-find with offsets), omitted acts
  rt_verify.py cert INSTANCE CERT.json          -> exact LB (integer-scaled arithmetic, no Fraction class)

LB derivation used here (independent re-derivation): for each cut, transform flipped arcs (x -> -x, bounds
[-u,-l]); for the transformed simple cycle with forward set P and backward set M, r = (-(l(P) - l(M))) mod T;
the valid inequality (T-r) sum_P s' + r sum_M s' >= r(T-r), s' slack of transformed arc (s' = cap - s if flipped).
Weak duality: w.s >= sum_a g_a s_a - sum_a max(0, g_a - w_a) cap_a  where g = aggregated coefficient on s,
and sum_a g_a s_a >= sum_C y_C [r_C(T-r_C) - sum_{flipped} c cap].
"""
import sys, json
from math import gcd

T = 60

def load(path):
    acts = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        p = [int(v) for v in line.split(';')]
        acts[p[0]] = tuple(p[1:6])  # O, H, l, u, w
    return acts

def solcheck(inst, solf):
    acts = load(inst)
    x = {}
    for line in open(solf):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        a, d = [int(v) for v in line.split(';')]
        assert a not in x, 'dup'
        x[a] = d
    # union-find with offsets: pot[v] = pot[root] + off[v] (mod T)
    parent, off = {}, {}
    def find(v):
        if v not in parent:
            parent[v] = v; off[v] = 0
        path = []
        while parent[v] != v:
            path.append(v); v = parent[v]
        root = v
        # compress
        acc = 0
        for u in reversed(path):
            acc = (acc + off[u]) % T  # wrong order guard handled below
        # recompute properly
        for u in path:
            o = 0; w = u
            while parent[w] != w:
                o += off[w]; w = parent[w]
            off[u] = o % T
        for u in path:
            parent[u] = root
        return root
    bad_bound, bad_cyc, obj = 0, 0, 0
    for a, (O, H, l, u, w) in acts.items():
        if a not in x:
            continue
        d = x[a]
        if not (l <= d <= u):
            bad_bound += 1
        obj += w * (d - l)
        ro, rh = find(O), find(H)
        # want pot[H] - pot[O] == d mod T
        if ro != rh:
            parent[rh] = ro
            off[rh] = (off[O] + d - off[H]) % T
        else:
            if (off[H] - off[O] - d) % T != 0:
                bad_cyc += 1
    omitted = [a for a in acts if a not in x]
    extra = [a for a in x if a not in acts]
    om_w = sum(1 for a in omitted if acts[a][4] != 0)
    # complete omitted activities
    om_bad = 0; spans = {}
    roots = set()
    for a in omitted:
        O, H, l, u, w = acts[a]
        spans[u - l] = spans.get(u - l, 0) + 1
        ro, rh = find(O), find(H)
        if ro != rh:
            om_bad += 1; continue
        t = (off[H] - off[O]) % T
        d = l + ((t - l) % T)
        if d > u:
            om_bad += 1
    print('listed', len(x), 'instance', len(acts), 'omitted', len(omitted), 'omitted_nonzero_w', om_w,
          'omitted_spans', spans, 'extra', len(extra))
    print('bound_viol', bad_bound, 'cycle_viol', bad_cyc, 'omitted_uncompletable', om_bad)
    print('OBJ', obj)
    return obj, bad_bound + bad_cyc + om_bad + om_w

def certcheck(inst, cf):
    acts = load(inst)
    cert = json.load(open(cf))
    cuts = cert['cuts']
    # exact rationals by hand: each float y = m * 2^e exactly
    ys = []
    for c in cuts:
        y = float(c['y'])
        assert y >= 0 and y == y and y != float('inf')
        n, d = y.as_integer_ratio()
        ys.append((n, d))
    D = 1
    for n, d in ys:
        D = D * d // gcd(D, d)
    Y = [n * (D // d) for n, d in ys]  # y_C = Y_C / D, Y integers
    G = {}  # D * g_a
    rhs = 0  # D * sum y (r(T-r) - flip constants)
    for k, c in enumerate(cuts):
        arcs = c['cycle']
        seen = set()
        # closed walk check
        start = None; cur = None
        P_l = 0; M_l = 0
        coefs = []
        for e in arcs:
            a, sg = e[0], e[1]
            fl = e[2] if len(e) > 2 else 0
            assert a in acts, 'unknown act'
            assert sg in (1, -1) and fl in (0, 1)
            assert a not in seen, 'repeat'
            seen.add(a)
            O, H, l, u, w = acts[a]
            tail, head = (O, H) if sg == 1 else (H, O)
            if start is None:
                start = tail; cur = tail
            assert cur == tail, 'walk broken cut %d' % k
            cur = head
            # transformed arc
            tsg = sg if fl == 0 else -sg
            tl = l if fl == 0 else -u
            if tsg == 1:
                P_l += tl
            else:
                M_l += tl
            coefs.append((a, tsg, fl))
        assert cur == start, 'not closed cut %d' % k
        r = (-(P_l - M_l)) % T
        assert r != 0, 'r=0'
        rr = r * (T - r)
        const = 0
        for a, tsg, fl in coefs:
            c_ = (T - r) if tsg == 1 else r
            cap = acts[a][3] - acts[a][2]
            if fl == 0:
                G[a] = G.get(a, 0) + Y[k] * c_
            else:  # c*(cap - s)
                G[a] = G.get(a, 0) - Y[k] * c_
                const += c_ * cap
        rhs += Y[k] * (rr - const)
    pen = 0
    for a, g in G.items():
        w = acts[a][4] * D
        if g > w:
            pen += (g - w) * (acts[a][3] - acts[a][2])
    num = rhs - pen  # LB = num / D
    lb_int = -((-num) // D)
    print('cuts', len(cuts), 'acts touched', len(G), 'LB =', num / D, 'ceil =', lb_int, 'denominator bits', D.bit_length())
    return lb_int

if __name__ == '__main__':
    if sys.argv[1] == 'sol':
        solcheck(sys.argv[2], sys.argv[3])
    else:
        certcheck(sys.argv[2], sys.argv[3])

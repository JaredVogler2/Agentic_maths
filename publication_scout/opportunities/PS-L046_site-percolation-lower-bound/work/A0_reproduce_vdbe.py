"""Reproduce van den Berg & Ermakov (1996), Random Struct. Alg. 8:199-212, Theorem 2.1 (p_c^site(Z^2) > 0.556).

Part 1: closed-form mixture mu_hat of their Proposition 2.10 (eq. 2.10, reconstructed from the OCR'd thesis text and
        re-derived from the definitions; see ../deep_dive.md Sect. 3), table of the 13 increasing events at p = 0.444.
Part 2: independent brute force of their Proposition 2.6: for both local configurations (Fig. 2a/2b), all 48
        conditioning events E in M, enumerate eps on the 8 vertices exactly (rational arithmetic) and test
        stochastic domination of the conditional law of (eta(a1),eta(a2),eta(a3)) over pi_{1-p} on all 18
        non-trivial up-sets of {0,1}^3.
Part 3: critical p for each method by exact bisection on rationals (monotonicity in p checked on a grid).
"""
import sys
from fractions import Fraction as F
from itertools import product
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import STATES, eta, prior, upsets, prod_prob, dominates

UPS3 = upsets(3)
assert len(UPS3) == 18, len(UPS3)


def pi(probs):
    return {x: prod_prob([x], probs) for x in product((0, 1), repeat=len(probs))}


def mix(ws_dists):
    out = {}
    for w, d in ws_dists:
        for x, v in d.items():
            out[x] = out.get(x, 0) + w * v
    return out


def mu_hat(p):
    q = 1 - p
    r0 = (1 - q * q) / (2 - q * q)
    t = 1 - q * q
    return mix([(r0 * p / (1 + q) + (1 - r0) * (1 - q - q / (1 + q)), pi([t, t, t])),
                (q / (1 + q), pi([t, t, p])),
                (r0 * q / (1 + q) + (1 - r0) * q, pi([p, p, t]))])


# ---------- Part 2: brute force of Proposition 2.6 ----------
CONF = {
    'I': {'c': (0, 0), 'b2': (1, 0), 'a2': (2, 0), 'a1': (1, 1), 'a3': (1, -1), 'd': (-1, 0), 'b1': (0, 1),
          'b3': (0, -1)},
    'II': {'c': (0, 0), 'b2': (1, 0), 'a2': (2, 0), 'a1': (1, 1), 'a3': (1, -1), 'd': (0, 1), 'b1': (-1, 0),
           'b3': (0, -1)},
}
VERTS = ['a1', 'a2', 'a3', 'b1', 'b2', 'b3', 'c', 'd']


def edge_eta(conf, u, w, e):
    pu, pw = conf[u], conf[w]
    assert abs(pu[0] - pw[0]) + abs(pu[1] - pw[1]) == 1, (u, w)
    if sum(pu) < sum(pw):
        return eta(e[u], e[w])
    return eta(e[w], e[u])


def events_M():
    """48 events: eps(d) in {10,01,11}; each of b1,b3: eta=0, or eta=1 & eps in {10,01,11}."""
    opts_b = [('eta0', None)] + [('eta1', s) for s in ('10', '01', '11')]
    for ed in ('10', '01', '11'):
        for o1 in opts_b:
            for o3 in opts_b:
                yield ed, o1, o3


def brute_force(conf, p):
    pr = prior(p)
    # accumulate joint weights per event
    acc = {}
    for vals in product(STATES, repeat=8):
        e = dict(zip(VERTS, vals))
        if edge_eta(conf, 'c', 'b2', e) != 1 or edge_eta(conf, 'd', 'c', e) != 1:
            continue
        key_b = []
        for b in ('b1', 'b3'):
            if edge_eta(conf, 'c', b, e) == 0:
                key_b.append(('eta0', None))
            else:
                key_b.append(('eta1', e[b]))
        key = (e['d'], key_b[0], key_b[1])
        w = 1
        for v in vals:
            w *= pr[v]
        x = tuple(edge_eta(conf, 'b2', a, e) for a in ('a1', 'a2', 'a3'))
        acc.setdefault(key, {})
        acc[key][x] = acc[key].get(x, 0) + w
    return acc


def check_all(p, verbose=False):
    """Returns (min slack over everything, count of (conf,E,A) inequalities checked)."""
    q = 1 - p
    worst = None
    n = 0
    for name, conf in CONF.items():
        acc = brute_force(conf, p)
        assert len(acc) == 48, (name, len(acc))
        for key in events_M():
            d = acc[key]
            Z = sum(d.values())
            mu = {x: v / Z for x, v in d.items()}
            ok, s, A, m = dominates(mu, 3, q, UPS3)
            n += m
            if worst is None or s < worst[0]:
                worst = (s, name, key, A)
    return worst, n


def crit(test, lo=F(2, 5), hi=F(1, 2), iters=40):
    """Smallest p in [lo,hi] with test(p) True, by bisection (assumes monotone)."""
    assert not test(lo) and test(hi)
    for _ in range(iters):
        mid = (lo + hi) / 2
        if test(mid):
            hi = mid
        else:
            lo = mid
    return lo, hi


if __name__ == '__main__':
    p = F(444, 1000)
    mh = mu_hat(p)
    print('Part 1: mu_hat of vdBE Prop. 2.10 at p = 0.444 vs pi_0.556 (paper Table, Sect. 4)')
    names = {}
    A1 = lambda x: x[0] == 1
    rows = [('A1', lambda x: x[0]), ('A3', lambda x: x[2]), ('A1nA2', lambda x: x[0] and x[1]),
            ('A1nA3', lambda x: x[0] and x[2]), ('A1nA2nA3', lambda x: x[0] and x[1] and x[2]),
            ('A1uA2', lambda x: x[0] or x[1]), ('A1uA3', lambda x: x[0] or x[2]),
            ('A1u(A2nA3)', lambda x: x[0] or (x[1] and x[2])), ('(A1nA2)uA3', lambda x: (x[0] and x[1]) or x[2]),
            ('(A1nA2)u(A1nA3)', lambda x: x[0] and (x[1] or x[2])),
            ('(A1nA3)u(A2nA3)', lambda x: x[2] and (x[0] or x[1])), ('A1uA2uA3', lambda x: x[0] or x[1] or x[2]),
            ('maj', lambda x: x[0] + x[1] + x[2] >= 2)]
    pts = list(product((0, 1), repeat=3))
    for nm, f in rows:
        A = [x for x in pts if f(x)]
        print(f'  {nm:18s} mu_hat={float(sum(mh[x] for x in A)):.6f}  pi_0.556={float(prod_prob(A, [1 - p] * 3)):.6f}')
    ok, s, A, n = dominates(mh, 3, 1 - p, UPS3)
    print(f'  domination at p=0.444: {ok}, min slack {float(s):.3e}, up-sets checked {n}')
    lo, hi = crit(lambda t: dominates(mu_hat(t), 3, 1 - t, UPS3)[0])
    print(f'  critical p (mu_hat) in [{float(lo):.10f}, {float(hi):.10f}] => lower bound 1-p* = {float(1 - hi):.10f}')

    print('Part 2: brute force of Prop. 2.6 (2 configurations x 48 events x 18 up-sets)')
    worst, n = check_all(p)
    print(f'  p=0.444: inequalities checked {n}; min slack {float(worst[0]):.3e} at conf {worst[1]}, '
          f'E={worst[2]}, A={sorted(worst[3])}')
    # monotonicity grid
    grid = [F(k, 200) for k in range(80, 101)]
    signs = [check_all(t)[0][0] >= 0 for t in grid]
    print('  grid p=0.400..0.500 step 0.005, domination holds:', ''.join('1' if s_ else '0' for s_ in signs))
    lo, hi = crit(lambda t: check_all(t)[0][0] >= 0, iters=30)
    print(f'  critical p (brute force, all 1248+ inequalities) in [{float(lo):.10f}, {float(hi):.10f}]'
          f' => lower bound {float(1 - hi):.10f}')

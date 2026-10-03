"""F07 hostile referee: exact true-map tests of Theorem A' at tie speed vectors.
Usage: python3 run_ties.py [cap] > run_ties.out
Uses only bb.py (own code). Two worker processes at most.
"""
import sys, random, time, json
from fractions import Fraction as Fr
from multiprocessing import Pool
from bb import event_step, closed_step, gaps, zero_set, from_gaps, rclass, claimed_orbits

F = Fr
CAP = int(sys.argv[1]) if (__name__ == "__main__" and len(sys.argv) > 1) else 6000
NSTART = 100

def V(*a):
    return tuple(Fr(t) for t in a)

TIES = {
 # v2 = v3 > v4
 'A01': V(3, 2, 2, 1), 'A02': V(5, F(3, 2), F(3, 2), 1), 'A03': V(2, F(3, 2), F(3, 2), 1), 'A04': V(10, 9, 9, 1),
 'A05': V(4, 3, 3, 1), 'A06': V(6, 4, 4, 2), 'A07': V(2, F(101, 100), F(101, 100), 1),
 'A08': V(F(201, 100), 2, 2, 1), 'A09': V(3, F(1001, 1000), F(1001, 1000), 1), 'A10': V(F(11, 10), F(21, 20), F(21, 20), 1),
 'A11': V(1000, 2, 2, 1), 'A12': V(F(3, 2), F(5, 4), F(5, 4), 1), 'A13': V(5, 4, 4, 3), 'A14': V(9, 5, 5, 4),
 'A15': V(F(2001, 1000), 2, 2, 1),
 # v2 > v3 = v4
 'B01': V(3, 2, 1, 1), 'B02': V(5, 3, 1, 1), 'B03': V(F(7, 2), F(3, 2), 1, 1), 'B04': V(3, F(3, 2), 1, 1),
 'B05': V(4, 3, 1, 1), 'B06': V(6, 4, 2, 2), 'B07': V(2, F(101, 100), 1, 1), 'B08': V(F(11, 10), F(21, 20), 1, 1),
 'B09': V(F(201, 100), 2, 1, 1), 'B10': V(3, F(1001, 1000), 1, 1), 'B11': V(100, 99, 1, 1), 'B12': V(1000, 2, 1, 1),
 'B13': V(F(13, 10), F(6, 5), 1, 1), 'B14': V(50, 7, 1, 1), 'B15': V(F(1001, 1000), F(1, 1) + F(1, 2000), 1, 1),
}
NEAR = {  # strict but near a tie face (controls)
 'C01': V(3, 2, F(1001, 1000), 1), 'C02': V(3, F(2001, 1000), 2, 1), 'C03': V(3, F(1002, 1000), F(1001, 1000), 1),
}


def is_std(x):
    return len(zero_set(x)) == 3


def orbit_check(v, name):
    """Check every claimed exceptional orbit with the event-driven true map."""
    res = []
    co = claimed_orbits(v)
    r3 = v[2] / v[3]
    for cls, phases in co.items():
        for k, d in enumerate(phases):
            assert sum(d) == 1, (name, cls, k)
            assert all(c >= 0 for c in d), (name, cls, k, d)
        x0 = from_gaps(phases[0])
        Z0 = zero_set(x0)
        assert rclass(Z0) == cls, (name, cls, Z0)
        # iterate true map, require return with minimal period len(phases), same zero-set class, phases match set
        orb = [x0]
        x = x0
        for _ in range(len(phases)):
            x = event_step(x, v)
            assert x == closed_step(orb[-1], v)
            orb.append(x)
        p = len(phases)
        assert orb[p] == x0, (name, cls, 'not periodic')
        assert len(set(orb[:p])) == p, (name, cls, 'period smaller')
        assert set(orb[:p]) == set(from_gaps(d) for d in phases), (name, cls, 'phases differ')
        for y in orb[:p]:
            assert len(zero_set(y)) == len(Z0)
        res.append((cls, p))
    # O_adj degenerate check at r3 = 1: evaluate the closed form with r3 = 1 directly
    if r3 == 1:
        r1 = v[0] / v[3]
        a = r1 * (r3 - 1) / (r1 * r3 - 1)
        ph = [(0, 0, a, 1 - a), (r3 * (r1 - 1) / (r1 * r3 - 1), 0, 0, (r3 - 1) / (r1 * r3 - 1)), (a, 1 - a, 0, 0), (0, a, 1 - a, 0)]
        for d in ph:
            assert sorted(d) == [0, 0, 0, 1], d
        res.append(('adj-degenerate-on-std', 4))
    # distinctness of all states
    allstates = [from_gaps(d) for ph in co.values() for d in ph]
    assert len(set(allstates)) == len(allstates)
    assert not any(is_std(x) for x in allstates)
    return res


def rand_state(rng, mode):
    if mode == 'big':
        q = rng.randint(10**8, 10**9)
    else:
        q = rng.randint(2, 10**4)
    xs = sorted(F(rng.randint(0, q), q) for _ in range(3))
    x = [F(0)] + xs
    if mode == 'coinc':
        c = rng.randint(0, 4)
        if c == 0:
            x[1] = F(0)
        elif c in (1, 2):
            x[c + 1] = x[c]
        elif c == 3:
            x[3] = F(1)
        else:
            x[2] = x[3] = x[1]
        x = [F(0)] + sorted(x[1:])
    return tuple(x)


def preimage_starts(v, rng, target, tries=400):
    """Random x with F(x) = target and g(x) < g(target) (a catch-up at the reset creates glue)."""
    out = []
    r = [v[i] / v[3] for i in range(4)]
    z = (target[1], target[2], target[3], F(1))  # z1..z4
    for _ in range(tries):
        if z[0] > 0 and z[0] < z[1]:
            s = z[0] / r[0]
        else:
            s = F(rng.randint(1, 999), 1000)
        x = [None, None, None, 1 - s]
        ok = True
        for i in (2, 1, 0):
            if z[i] < z[i + 1]:
                x[i] = z[i] - r[i] * s
            else:
                lo = z[i + 1] - r[i] * s
                hi = x[i + 1]
                if lo > hi:
                    ok = False; break
                if i == 0 and lo <= 0 <= hi:
                    x[i] = F(0)
                else:
                    x[i] = lo + (hi - lo) * F(rng.randint(0, 1000), 1000)
            if x[i] < 0 or (i < 3 and x[i] > x[i + 1]):
                ok = False; break
        if not ok or x[0] != 0:
            continue
        x = tuple(x)
        if event_step(x, v) == target and len(zero_set(x)) < len(zero_set(target)):
            out.append(x)
    return list(dict.fromkeys(out))


def classify(x0, v, cap, ev_steps=30):
    """Iterate; returns dict(outcome, t0 (first time g constant), mu (preperiod), period, cls)."""
    x = x0
    hist = {}
    g_prev = None
    last_change = 0
    t = 0
    while t <= cap:
        Z = zero_set(x)
        g = len(Z)
        if g != g_prev:
            hist = {}
            last_change = t
            g_prev = g
        if x in hist:
            mu = hist[x]
            p = t - mu
            return dict(out='cycle', cls=rclass(Z), t0=last_change, mu=mu, p=p, state=x)
        hist[x] = t
        if t < ev_steps:
            y = event_step(x, v)
            assert y == closed_step(x, v), ('event/closed mismatch', x, v)
        else:
            y = closed_step(x, v)
        # Lemma 1 check: glue never lost, rotation inclusion
        Zy = zero_set(y)
        rot = frozenset((k % 4) + 1 for k in Z)
        assert rot <= Zy, ('Lemma 1 violated', x, v)
        x = y
        t += 1
    return dict(out='unresolved', cls=rclass(zero_set(x)), t0=last_change, state=x, g=len(zero_set(x)))


def run_vector(args):
    name, v, cap, seed = args
    rng = random.Random(seed)
    t_start = time.time()
    rep = dict(name=name, v=[str(c) for c in v])
    rep['orbits'] = orbit_check(v, name)
    co = claimed_orbits(v)
    exc_states = {}
    for cls, ph in co.items():
        for d in ph:
            exc_states[from_gaps(d)] = cls
    starts = []
    for i in range(NSTART):
        mode = 'coinc' if i % 5 == 4 else ('big' if i % 10 == 3 else 'plain')
        starts.append(('rand-' + mode, rand_state(rng, mode)))
    # engineered preimages of exceptional phase points (exercise landing with g increase)
    for cls, ph in co.items():
        if cls == 'empty':
            continue
        for d in ph:
            for x in preimage_starts(v, rng, from_gaps(d), tries=300)[:4]:
                starts.append(('pre-' + cls, x))
    counts = {}
    bad = []
    unresolved = []
    maxsteps = 0
    for kind, x0 in starts:
        r = classify(x0, v, cap)
        if r['out'] == 'unresolved':
            unresolved.append(dict(kind=kind, x0=[str(c) for c in x0], cls=r['cls'], g=r['g'], t0=r['t0']))
            counts['UNRESOLVED'] = counts.get('UNRESOLVED', 0) + 1
            continue
        maxsteps = max(maxsteps, r['mu'] + r['p'])
        cyc_ok = False
        if r['cls'] == 'std':
            cyc_ok = (r['p'] == 4)
            lab = 'STD'
        else:
            lab = 'EXC-' + r['cls']
            cyc_ok = exc_states.get(r['state']) == r['cls'] and r['p'] == len(co[r['cls']])
        # landing exactly at t0 (first time g is constant)
        if not cyc_ok or r['mu'] != r['t0']:
            bad.append(dict(kind=kind, x0=[str(c) for c in x0], r={k: str(val) for k, val in r.items()}))
        key = lab + ('' if kind.startswith('rand') else '(' + kind + ')')
        counts[key] = counts.get(key, 0) + 1
    rep.update(nstarts=len(starts), counts=counts, bad=bad, unresolved=unresolved, maxsteps=maxsteps,
               secs=round(time.time() - t_start, 1))
    return rep


if __name__ == '__main__':
    jobs = []
    allv = dict(TIES); allv.update(NEAR)
    for i, (name, v) in enumerate(sorted(allv.items())):
        assert v[0] > v[1] >= v[2] >= v[3] > 0 and v[1] > v[3]
        jobs.append((name, v, CAP, 1000 + i))
    print("cap", CAP, "tie vectors", len(TIES), "near-tie controls", len(NEAR))
    tot = dict(starts=0, bad=0, unres=0, orbits=0)
    reps = []
    with Pool(2) as pool:
        for rep in pool.imap(run_vector, jobs):
            reps.append(rep)
            tot['starts'] += rep['nstarts']; tot['bad'] += len(rep['bad']); tot['unres'] += len(rep['unresolved'])
            tot['orbits'] += len(rep['orbits'])
            print(rep['name'], rep['v'], 'orbits', rep['orbits'], 'starts', rep['nstarts'], rep['counts'],
                  'bad', len(rep['bad']), 'unres', len(rep['unresolved']), 'maxsteps', rep['maxsteps'], 's', rep['secs'],
                  flush=True)
            for b in rep['bad']:
                print('   BAD', b, flush=True)
    json.dump(reps, open('run_ties_%d.json' % CAP, 'w'), indent=1)
    assert len(TIES) >= 30
    print("TOTAL", tot)
    print("speed vectors checked:", len(jobs), "(ties: %d)" % len(TIES))

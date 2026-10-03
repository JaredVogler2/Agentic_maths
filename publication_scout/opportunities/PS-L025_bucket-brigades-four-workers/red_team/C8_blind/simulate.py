"""C8 blind numerical test of Theorem A (n=4), exact rational arithmetic.
For each orbit: iterate the true reset map up to BOUND resets; classify
  STD  : reaches a state with glue count g = 3 (standard 4-cycle) -- checked to then cycle with period 4
  EXC  : lands exactly on a point of an exceptional periodic orbit (computed independently in exceptional.py)
  NEITHER : neither within BOUND.
Also checks at every step: (M) Z(x') contains rot(Z(x)) (zero-gap monotonicity); (F) whenever Z(x') == rot(Z(x)),
x' equals the 'no-new-glue' leader formula (face map); (P) for EXC orbits, the landing is exact and the orbit stays.
"""
import random, sys, time
from fractions import Fraction as F
from bbmap import reset_min, gaps, zeroset
from exceptional import exceptional_orbits, face_step, rot, d_to_x

NEITHER_DUMP = []
import decimal
def excdist(x, v):
    """exact: is x on the closure of its face's exceptional candidate? returns 'zero' if x equals candidate else 'nonzero'."""
    from exceptional import candidate
    Z = zeroset(x)
    d = candidate(Z, v) if len(Z) < n-1 else None
    return 'equal-to-candidate' if (d is not None and d == gaps(x)) else 'differs-from-candidate'
def cont_decimal(x, v, maxsteps=400000, prec=150):
    """NON-EXACT continuation (Decimal, 150 digits) of an unresolved orbit; returns (outcome, extra steps, Z at exit)."""
    ctx = decimal.Context(prec=prec); D = ctx.create_decimal
    X = [D(a.numerator) / D(a.denominator) for a in x]
    V = [D(a.numerator) / D(a.denominator) for a in v]
    R = [ctx.divide(a, V[-1]) for a in V]
    one = D(1); zero = D(0)
    for t in range(maxsteps):
        g = [X[k+1]-X[k] for k in range(n-1)] + [one - X[-1]]
        if sum(1 for a in g if a == 0) == n-1: return ('STD(decimal)', t)
        sx = one - X[-1]
        z = [None]*n; z[-1] = one
        for i in range(n-2, -1, -1):
            z[i] = min(X[i] + R[i]*sx, z[i+1])
        X = [zero] + z[:n-1]
    return ('UNRESOLVED(decimal)', maxsteps)
n = 4
random.seed(20261003)
BOUND = int(sys.argv[1]) if len(sys.argv) > 1 else 3000

SPEEDS = [(4,3,2,1), (5,3,2,1), (10,3,2,1), (100,99,2,1), (3,2,F(3,2),1), (2,F(19,10),F(9,5),1),
          (F(11,10),F(21,20),F(101,100),1),                 # near ties, ratios <= 1.1
          (F(1003,1000),F(1002,1000),F(1001,1000),1),       # very near ties (0.1%)
          (F(7,2),F(7,2)-F(1,1000),2,1),                    # near tie v1 ~ v2
          (5,2,2-F(1,1000),1),                              # near tie v2 ~ v3
          (5,3,1+F(1,1000),1),                              # near tie v3 ~ v4
         ]
for _ in range(5):  # random decreasing rational speed vectors
    vals = sorted({F(random.randint(2, 400), random.randint(1, 40)) for _ in range(6)}, reverse=True)[:3]
    SPEEDS.append(tuple(vals) + (1,)) if len(vals) == 3 else None

def leader(i, Z):
    j = i
    while j < n and j in Z: j += 1
    return j

def run(x, v, excpts):
    r = {i+1: v[i]/v[n-1] for i in range(n)}
    viol = []
    for t in range(BOUND + 1):
        Z = zeroset(x)
        if len(Z) == n - 1:
            # confirm standard cycle
            y = x
            for _ in range(4): y = reset_min(y, v); assert len(zeroset(y)) == 3
            assert y == x
            return 'STD', t, viol
        if tuple(x[1:]) in excpts:
            name = excpts[tuple(x[1:])]
            # confirm it stays periodic
            y = x
            for _ in range(4): y = reset_min(y, v)
            assert y == x or reset_min(reset_min(x, v), v) == x
            return 'EXC:' + name, t, viol
        xn = reset_min(x, v)
        Zn = zeroset(xn)
        if not (rot(Z) <= Zn): viol.append(('M', t))
        if Zn == rot(Z):
            dn = face_step(gaps(x), Z, r)
            if d_to_x(dn) != xn: viol.append(('F', t))
        x = xn
    NEITHER_DUMP.append(([str(a) for a in v], sorted(zeroset(x)), str(excdist(x, v)), cont_decimal(x, v)))
    return 'NEITHER', BOUND, viol

def rand_state(den):
    xs = sorted(F(random.randint(0, den), den) for _ in range(n-1))
    return [F(0)] + xs

def rand_face_state(Z0, den):
    """random point with zero set exactly containing Z0 (gaps in Z0 are 0)."""
    while True:
        d = [F(0) if (k+1) in Z0 else F(random.randint(1, den)) for k in range(n)]
        S = sum(d); d = [a/S for a in d]
        return d_to_x(d)

def preimages(target, v, tries=400):
    """random exact preimages of target under the true map (sampling + exact check)."""
    out = []
    z = target[1:] + [F(1)]  # z_1..z_n
    r = [a/v[n-1] for a in v]
    for _ in range(tries):
        if z[0] > 0 and random.random() < 0.7:
            s = z[0]/r[0]
        else:
            s = F(random.randint(1, 1000), 1000)
        if not (0 < s <= 1): continue
        x = [F(0)] * n; x[n-1] = 1 - s
        okk = True
        for i in range(n-2, 0, -1):   # workers 2..n-1 (0-based 1..n-2)
            if random.random() < 0.6:
                x[i] = z[i] - r[i]*s
            else:
                lo = max(F(0), z[i+1] - r[i]*s); hi = x[i+1]
                if lo > hi: okk = False; break
                x[i] = lo + (hi-lo)*F(random.randint(0, 20), 20)
        if not okk: continue
        if all(0 <= x[k] <= x[k+1] for k in range(n-1)) and x[n-1] <= 1 and reset_min(x, v) == target:
            if x not in out: out.append(x)
    return out

def main():
    counts = {}; per_speed = []; allviol = []; maxsteps = {}
    t0 = time.time()
    for v in SPEEDS:
        v = [F(a) for a in v]
        exc = exceptional_orbits(v)
        excpts = {}
        for name, val in exc.items():
            if val and val[0]:
                for p in val[1]: excpts[p] = name
        tests = []
        for _ in range(150): tests.append(('random', rand_state(random.choice([7, 60, 997]))))
        for Z0 in [frozenset({1}), frozenset({2}), frozenset({1,2}), frozenset({2,3}), frozenset({1,3}), frozenset({2,4})]:
            for _ in range(5): tests.append(('face' + ''.join(map(str, sorted(Z0))), rand_face_state(Z0, 50)))
        # exact exceptional points and tiny perturbations along the face
        for p, name in excpts.items():
            x = [F(0)] + list(p)
            tests.append(('exact-exc', x))
            Z = zeroset(x); d = gaps(x)
            free = [k for k in range(n) if (k+1) not in Z]
            if len(free) >= 2:
                eps = F(1, 10**6); dd = list(d); dd[free[0]] += eps; dd[free[-1]] -= eps
                tests.append(('perturbed-exc', d_to_x(dd)))
        # exact preimages (depth 1..3) of exceptional points
        for p, name in list(excpts.items()):
            level = [[F(0)] + list(p)]
            for depth in range(3):
                nxt = []
                for tgt in level[:3]:
                    nxt += preimages(tgt, v, tries=300)[:3]
                for x in nxt:
                    if tuple(x[1:]) not in excpts: tests.append(('preimage-d%d' % (depth+1), x))
                level = nxt
                if not level: break
        sc = {}
        for kind, x in tests:
            res, t, viol = run(x, v, excpts)
            key = (kind.split('-d')[0] if kind.startswith('preimage') else kind, res.split(':')[0])
            counts[key] = counts.get(key, 0) + 1
            sc[res] = sc.get(res, 0) + 1
            maxsteps[res.split(':')[0]] = max(maxsteps.get(res.split(':')[0], 0), t)
            if kind.startswith('preimage') and not res.startswith('EXC'):
                print('PREIMAGE NOT LANDING?', v, x, res)
            if viol: allviol.append((v, x, viol[:3]))
        per_speed.append(([str(a) for a in v], len(tests), sc, sorted(set(excpts.values()))))
        print([str(a) for a in v], len(tests), sc, 'admissible exceptional:', sorted(set(excpts.values())), '%.0fs' % (time.time()-t0), flush=True)
    print('TOTAL orbits', sum(counts.values()))
    for k in sorted(counts): print('  ', k, counts[k])
    print('max steps to classification by outcome:', maxsteps)
    print('violations of M/F checks:', len(allviol))
    for a in allviol[:5]: print(a)
    import json
    json.dump(NEITHER_DUMP, open('neither_states.json', 'w'))
    print('dumped', len(NEITHER_DUMP), 'NEITHER final states to neither_states.json')

if __name__ == '__main__':
    main()

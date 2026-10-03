"""F07 referee: (1) Lemma 2 leader formula vs the event-driven true map on random rigid-phase steps at tie speeds;
(2) return-map Jacobians of the TRUE map, by exact finite differences at the claimed exceptional points, with
certified (arb) eigenvalue moduli, at tie speeds. Own code only."""
import random
from fractions import Fraction as Fr
import flint
from bb import event_step, closed_step, gaps, zero_set, from_gaps, rclass, claimed_orbits
from run_ties import TIES, NEAR

rng = random.Random(7)
n_l2 = 0
n_jac = 0

def leader_step(d, Z, r):
    L = {}
    for i in range(1, 5):
        j = i
        while j < 4 and j in Z:
            j += 1
        L[i] = j
    rr = {1: r[0], 2: r[1], 3: r[2], 4: Fr(1)}
    s = d[3]
    out = [rr[L[1]] * s] + [d[k - 2] + (rr[L[k]] - rr[L[k - 1]]) * s for k in range(2, 5)]
    return tuple(out)

def rot(Z):
    return frozenset((k % 4) + 1 for k in Z)

ALL = dict(TIES); ALL.update(NEAR)
for name, v in sorted(ALL.items()):
    r = [v[i] / v[3] for i in range(3)]
    # (1) random face points
    hits = 0
    tries = 0
    while hits < 60 and tries < 20000:
        tries += 1
        k = rng.randint(0, 2)
        Z = frozenset(rng.sample([1, 2, 3, 4], k))
        q = rng.randint(2, 500)
        w = [Fr(0) if (i + 1) in Z else Fr(rng.randint(1, q)) for i in range(4)]
        S = sum(w)
        d = tuple(c / S for c in w)
        x = from_gaps(d)
        y = event_step(x, v)
        if len(zero_set(y)) == len(Z):
            assert zero_set(y) == rot(Z), (name, x)
            assert gaps(y) == leader_step(d, Z, r), (name, x, Z)
            hits += 1
            n_l2 += 1
        else:
            assert rot(Z) <= zero_set(y)
    # (2) true-map return map Jacobian at the claimed exceptional points
    for cls, ph in claimed_orbits(v).items():
        d0 = ph[0]
        Z0 = zero_set(from_gaps(d0))
        p = len(ph)
        free = [i for i in range(4) if (i + 1) not in Z0]
        # directions in V_Z (sum zero): e_free[j] - e_free[-1]
        dirs = []
        for j in free[:-1]:
            e = [Fr(0)] * 4; e[j] = Fr(1); e[free[-1]] = Fr(-1); dirs.append(tuple(e))
        if not dirs:
            continue
        h = Fr(1, 10**12)
        def ret(d):
            x = from_gaps(d)
            for _ in range(p):
                x = event_step(x, v)
            return gaps(x)
        base = ret(d0)
        assert base == d0
        cols = []
        for e in dirs:
            for hh in (h, h / 7):
                dd = tuple(d0[i] + hh * e[i] for i in range(4))
                img = ret(dd)
                col = tuple((img[i] - base[i]) / hh for i in range(4))
                if hh == h:
                    c1 = col
                else:
                    assert col == c1, (name, cls, 'not affine at scale h')  # piecewise affine: two scales agree
            cols.append(c1)
        # express columns in the basis dirs: coordinates are entries at free[:-1]
        m = len(dirs)
        A = [[cols[c][free[rw]] for c in range(m)] for rw in range(m)]
        M = flint.fmpq_mat(m, m, [flint.fmpq(x.numerator, x.denominator) for row in A for x in row])
        cp = M.charpoly()
        roots = cp.complex_roots()
        mods = [abs(rt[0]) for rt in roots]
        ok = all(md.lower() > 1 for md in mods)
        assert ok, (name, cls, cp, mods)
        n_jac += 1
        print(name, cls, 'charpoly', cp, 'min |root| >=', min(md.lower() for md in mods))
print('Lemma 2 rigid-phase steps checked:', n_l2)
print('true-map return-map Jacobians with certified |eig| > 1:', n_jac)

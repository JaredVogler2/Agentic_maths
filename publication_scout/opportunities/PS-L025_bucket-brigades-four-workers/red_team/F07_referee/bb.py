"""Independent exact implementation of the no-station 4-worker bucket brigade (ADLM 2026 Sec. 1.2.2 rules).
Written by the F07 hostile referee; imports no project code.

State: x = (x1, x2, x3, x4) with x1 = 0 <= x2 <= x3 <= x4 <= 1 (Fractions). Speeds v = (v1..v4) > 0 (Fractions).

event_step: simulates the blocking rules directly (piecewise-constant velocities between events):
  worker 4 walks at v4; worker i < 4 walks at v_i if strictly behind i+1, else at min(v_i, velocity of i+1).
  The inter-reset time is the smallest t with x4(t) = 1 (t = 0 if x4 = 1). At the reset the new state is
  (0, x1(T), x2(T), x3(T)).
closed_step: the min formula (Prop. 2.1 of the write-up), used only after it is cross-checked against event_step.
"""
from fractions import Fraction as Fr


def velocities(y, v):
    n = len(y)
    vel = [None] * n
    vel[n - 1] = v[n - 1]
    for i in range(n - 2, -1, -1):
        if y[i] < y[i + 1]:
            vel[i] = v[i]
        else:
            vel[i] = min(v[i], vel[i + 1])
    return vel


def event_step(x, v):
    y = list(x)
    n = len(y)
    guard = 0
    while y[n - 1] < 1:
        guard += 1
        assert guard < 100
        vel = velocities(y, v)
        # time for worker n to reach 1
        dt = (1 - y[n - 1]) / vel[n - 1]
        for i in range(n - 1):
            if y[i] < y[i + 1] and vel[i] > vel[i + 1]:
                dt = min(dt, (y[i + 1] - y[i]) / (vel[i] - vel[i + 1]))
        y = [y[i] + vel[i] * dt for i in range(n)]
        # snap exact catch-ups (exact arithmetic: equality is exact already)
        for i in range(n - 1):
            assert y[i] <= y[i + 1], "overtaking"
    return tuple([Fr(0)] + y[:n - 1])


def closed_step(x, v):
    n = len(x)
    s = 1 - x[n - 1]
    z = [None] * n
    z[n - 1] = Fr(1)
    for i in range(n - 2, -1, -1):
        z[i] = min(x[i] + v[i] / v[n - 1] * s, z[i + 1])
    return tuple([Fr(0)] + z[:n - 1])


def gaps(x):
    return tuple(x[k + 1] - x[k] for k in range(3)) + (1 - x[3],)


def zero_set(x):
    d = gaps(x)
    return frozenset(k + 1 for k in range(4) if d[k] == 0)


def from_gaps(d):
    x = [Fr(0)]
    for k in range(3):
        x.append(x[-1] + d[k])
    assert x[3] + d[3] == 1
    return tuple(x)


def rclass(Z):
    Z = frozenset(Z)
    if len(Z) == 0:
        return 'empty'
    if len(Z) == 1:
        return 'one'
    if len(Z) == 3:
        return 'std'
    a, b = sorted(Z)
    if (b - a) % 2 == 0:
        return 'opposite'
    return 'adjacent'


# ---- closed forms claimed in the write-up Sec. 7 (inputs to be TESTED, typed from the manuscript) ----
def claimed_orbits(v):
    r1, r2, r3 = [Fr(v[i]) / Fr(v[3]) for i in range(3)]
    out = {}
    S = r1 + r2 + r3 + 1
    out['empty'] = [(r1 / S, r2 / S, r3 / S, 1 / S)]
    b = r2 / (1 + r2)
    out['opposite'] = [(0, b, 0, 1 - b), (b, 0, 1 - b, 0)]
    if r3 > 1:
        a = r1 * (r3 - 1) / (r1 * r3 - 1)
        out['adjacent'] = [(0, 0, a, 1 - a), (r3 * (r1 - 1) / (r1 * r3 - 1), 0, 0, (r3 - 1) / (r1 * r3 - 1)),
                           (a, 1 - a, 0, 0), (0, a, 1 - a, 0)]
    G = r1**2 * r2 - 2 * r1 * r3 - r2**2 + r2 * r3**2 + 1
    NG = r1 * r2 - r1 * r3 - r2 + r3**2 - r3 + 1
    NB = r1**2 * r3 - r1**2 + r1 * r2 - r1 * r3**2 - r2**2 + r2 * r3**2 - r2 * r3 + r2
    NC = r1**2 - r1 * r3 - r1 + r2 * r3 - r2 + 1
    NE = r1 * r2 * r3 - 2 * r1 * r3 + r1 - r2**2 * r3 + r2**2 + r2 * r3**2 - r2 * r3 - r2 + r3
    NF = r1**2 + r1 * r2**2 - r1 * r2 * r3 - r1 * r2 - r1 - r2**2 + r2 * r3**2 + r2 - r3**2 + r3
    NH = (r2 - 1) * (r1 - r2 + r3 - 1)
    out['one'] = [tuple(Fr(c) / G for c in t) for t in
                  [(r1 * NG, NB, NC, 0), (0, r1 * NG, NB, NC), (r2 * NC, 0, NE, NH), (r1 * NH, NF, 0, NG)]]
    return {k: [tuple(Fr(c) for c in d) for d in vs] for k, vs in out.items()}


def lexkey(x):
    return tuple(x)

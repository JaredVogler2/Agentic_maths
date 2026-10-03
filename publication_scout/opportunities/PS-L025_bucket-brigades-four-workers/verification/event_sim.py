"""Independent verifier: event-driven exact simulation of the bucket brigade from the ODE
definition (ADLM 2026, Sec. 1.2.2), with Fractions.  Shares no code with work/A1_exact_reset_map.

Between resets: worker n moves at v_n; worker i < n moves at v_i if x_i < x_{i+1}, otherwise at
min(v_i, current velocity of worker i+1).  Events: some free worker reaches its successor, or
worker n reaches 1 (reset: x'_1 = 0, x'_{i+1} = x_i).
"""
from fractions import Fraction as Fr


def velocities(x, v):
    n = len(x)
    vel = [None] * n
    vel[n - 1] = v[n - 1]
    for i in range(n - 2, -1, -1):
        vel[i] = v[i] if x[i] < x[i + 1] else min(v[i], vel[i + 1])
    return vel


def one_reset(state, v):
    """state = (x2..xn) Fractions; v = speeds (Fractions). Returns state after next reset."""
    x = [Fr(0)] + [Fr(c) for c in state]
    n = len(x)
    assert all(x[i] <= x[i + 1] for i in range(n - 1)) and 0 <= x[0] and x[-1] <= 1
    guard = 0
    while True:
        guard += 1
        assert guard < 10 * n + 10, "too many events"
        vel = velocities(x, v)
        t_end = (1 - x[-1]) / vel[-1]
        t_ev = t_end
        for i in range(n - 1):
            if x[i] < x[i + 1] and vel[i] > vel[i + 1]:
                t = (x[i + 1] - x[i]) / (vel[i] - vel[i + 1])
                if t < t_ev:
                    t_ev = t
        x = [x[i] + vel[i] * t_ev for i in range(n)]
        # snap exact catch-ups (they are exact in Fractions already)
        for i in range(n - 2, -1, -1):
            if x[i] > x[i + 1]:
                raise AssertionError("overtaking: model violated")
        if t_ev == t_end:
            assert x[-1] == 1
            return tuple(x[i] for i in range(n - 1))

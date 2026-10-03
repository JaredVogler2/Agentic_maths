"""C8 blind reconstruction: own implementation of the no-station bucket brigade reset map.
State: list x = [x_1=0, x_2, ..., x_n] (positions just after a reset), speeds v (positive Fractions).
Two independent implementations:
  reset_min(x, v)   closed form  x'_{i+1} = min_{j>=i} (x_j + (v_j/v_n)(1-x_n))   (derived in the report)
  reset_event(x, v) event-driven simulation of the ODE (clusters, catch-up events), exact Fractions.
"""
from fractions import Fraction as F

def reset_min(x, v):
    n = len(x)
    s = 1 - x[-1]
    z = [None]*n
    z[n-1] = F(1)
    for i in range(n-2, -1, -1):
        z[i] = min(x[i] + v[i]/v[n-1]*s, z[i+1])
    return [F(0)] + z[:n-1]

def reset_event(x, v):
    """Simulate continuous dynamics until worker n reaches 1; then reset."""
    n = len(x)
    pos = list(x)
    while True:
        # effective velocities: process from front; worker i glued to i+1 if pos equal and v_i >= vel_{i+1}
        vel = [None]*n
        vel[n-1] = v[n-1]
        for i in range(n-2, -1, -1):
            if pos[i] == pos[i+1] and v[i] >= vel[i+1]:
                vel[i] = vel[i+1]
            else:
                vel[i] = v[i]
        # next event times
        tn = (1 - pos[n-1]) / vel[n-1]
        tmin = tn
        for i in range(n-1):
            if pos[i] < pos[i+1] and vel[i] > vel[i+1]:
                t = (pos[i+1]-pos[i])/(vel[i]-vel[i+1])
                if t < tmin:
                    tmin = t
        pos = [pos[i] + vel[i]*tmin for i in range(n)]
        if tmin == tn:
            pos[n-1] = F(1)
            # safety: no overtaking
            for i in range(n-1):
                assert pos[i] <= pos[i+1]
            return [F(0)] + pos[:n-1]

def gaps(x):
    n = len(x)
    return [x[k+1]-x[k] for k in range(n-1)] + [1 - x[-1]]

def zeroset(x):
    return frozenset(k+1 for k, d in enumerate(gaps(x)) if d == 0)

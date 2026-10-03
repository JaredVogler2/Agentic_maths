"""Red-team independent model implementation (written from ADLM 2026 Sec. 1.2 definition,
not from the discovery code). Exact (Fraction) or float event-driven simulation of one
production cycle ("reset") of a no-station bucket brigade.

Model: workers 0..n-1 on [0,1], worker n-1 most downstream. Worker i moves at speed v[i]
unless it is at the same position as worker i+1, in which case it moves at
min(v[i], actual velocity of i+1). When worker n-1 reaches 1, worker k takes over the
item of worker k-1 (positions shift down by one) and worker 0 restarts at 0.
State passed around: full position list p with p[0] == 0.
"""
from fractions import Fraction as Fr

def velocities(p, v):
    n = len(p)
    vel = [None]*n
    vel[n-1] = v[n-1]
    for i in range(n-2, -1, -1):
        if p[i] == p[i+1] and v[i] >= vel[i+1]:
            vel[i] = vel[i+1]
        else:
            vel[i] = v[i]
    return vel

def one_reset(p, v, tol=None, return_log=False):
    """Advance until the last worker hits 1, then hand off. tol=None -> exact."""
    p = list(p)
    n = len(p)
    events = 0
    while True:
        if (tol is None and p[n-1] == 1) or (tol is not None and p[n-1] >= 1 - tol):
            break
        vel = velocities(p, v)
        dt = (1 - p[n-1]) / vel[n-1]
        for i in range(n-1):
            gap = p[i+1] - p[i]
            rel = vel[i] - vel[i+1]
            if rel > 0 and (gap > 0 if tol is None else gap > tol):
                t = gap / rel
                if t < dt:
                    dt = t
        newp = [p[i] + vel[i]*dt for i in range(n)]
        # enforce no overtaking / snap (exact arithmetic gives equality automatically)
        if tol is not None:
            for i in range(n-2, -1, -1):
                if newp[i] > newp[i+1] - tol:
                    newp[i] = min(newp[i], newp[i+1])
                    if newp[i+1] - newp[i] < tol:
                        newp[i] = newp[i+1]
        p = newp
        events += 1
        if events > 10*n + 10:
            raise RuntimeError("too many events")
    if tol is not None:
        p[n-1] = 1.0
    out = [0*p[0]] + p[:n-1]
    out[0] = Fr(0) if tol is None else 0.0
    return out

def orbit(p, v, steps, tol=None):
    xs = [list(p)]
    for _ in range(steps):
        p = one_reset(p, v, tol)
        xs.append(p)
    return xs

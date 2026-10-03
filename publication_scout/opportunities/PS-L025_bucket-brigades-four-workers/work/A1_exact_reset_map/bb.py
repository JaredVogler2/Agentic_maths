"""Exact reset map of the no-station bucket brigade with constant velocities.

Model (Bartholdi-Eisenstein 1996; Alghouass-Driouch-Lagmah-Meunier 2026, Sec. 1.2):
positions 0 = x1 <= x2 <= ... <= xn <= 1 just after a reset; worker i moves at v_i unless
he is at the position of worker i+1, in which case his velocity is min(v_i, velocity of i+1).
The next reset happens when worker n reaches 1, i.e. after time T = (1 - xn)/vn; then
x'_1 = 0 and x'_{i+1} = y_i(T).

Closed form used here (derivation in ../../deep_dive.md, Sec. 3): the blocked trajectory is
  y_i(t) = min_{j >= i} (x_j + v_j t),
so with r_j = v_j / v_n,
  x'_{i+1} = min_{j >= i} ( x_j + r_j (1 - x_n) ),   i = 1..n-1   (x_1 = 0).
A state is the tuple (x2, ..., xn) of Fractions.  The *pattern* of a step records the argmin
index j chosen for each i (smallest j on ties; ties are flagged).
"""
from fractions import Fraction as Fr


def reset(state, r):
    """state = (x2..xn), r = (r1..rn) with rn = 1 (Fractions). Returns new state."""
    x = (Fr(0),) + tuple(state)
    n = len(x)
    s = 1 - x[-1]
    new = []
    cur = None
    # suffix minima, computed from the last worker downward
    vals = [x[j] + r[j] * s for j in range(n)]
    suf = [None] * n
    m = None
    for j in range(n - 1, -1, -1):
        m = vals[j] if m is None or vals[j] < m else m
        suf[j] = m
    return tuple(suf[i] for i in range(n - 1))


def reset_pattern(state, r):
    """Return (new_state, pattern, tie) where pattern[i] = argmin j (0-based worker index)."""
    x = (Fr(0),) + tuple(state)
    n = len(x)
    s = 1 - x[-1]
    vals = [x[j] + r[j] * s for j in range(n)]
    pat, tie, new = [], False, []
    for i in range(n - 1):
        best = min(vals[i:])
        js = [j for j in range(i, n) if vals[j] == best]
        if len(js) > 1:
            tie = True
        pat.append(js[0])
        new.append(best)
    return tuple(new), tuple(pat), tie


def fixed_point(r):
    """Balanced fixed point (v1, v1+v2, ...)/sum v  (ADLM 2026, Sec. 1.3)."""
    S = sum(r)
    out, c = [], Fr(0)
    for ri in r[:-1]:
        c += ri
        out.append(c / S)
    return tuple(out)


def orbit_class(state, r, max_iter=200000, conv_tol=Fr(1, 10**40)):
    """Iterate exactly. Returns dict with kind in {'fixed','cycle','converging','unresolved'}.
    'cycle': exact repetition found (preperiod, period, cycle states) -- rigorous.
    'converging': |x - fixed point|_inf < conv_tol at some iterate (observed, not proved).
    'fixed': initial state is exactly the fixed point."""
    fp = fixed_point(r)
    seen = {}
    traj = []
    s = tuple(Fr(c) for c in state)
    for k in range(max_iter):
        if s == fp:
            return dict(kind='fixed' if k == 0 else 'cycle', preperiod=k, period=1, cycle=[fp])
        if s in seen:
            k0 = seen[s]
            return dict(kind='cycle', preperiod=k0, period=k - k0, cycle=traj[k0:k])
        if max(abs(a - b) for a, b in zip(s, fp)) < conv_tol:
            return dict(kind='converging', iters=k)
        seen[s] = k
        traj.append(s)
        s = reset(s, r)
        # keep big denominators in check: if denominators explode, give up
        if k % 64 == 0 and max(c.denominator for c in s) > 10**600:
            return dict(kind='unresolved', iters=k, reason='denominator growth')
    return dict(kind='unresolved', iters=max_iter, reason='max_iter')


def reset_float(state, r):
    x = (0.0,) + tuple(state)
    n = len(x)
    s = 1 - x[-1]
    m = float('inf')
    out = [0.0] * (n - 1)
    for j in range(n - 1, -1, -1):
        v = x[j] + r[j] * s
        if v < m:
            m = v
        if j < n - 1:
            out[j] = m
    return tuple(out)

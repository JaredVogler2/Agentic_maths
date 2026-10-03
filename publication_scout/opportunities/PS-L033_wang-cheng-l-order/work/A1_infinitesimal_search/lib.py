"""Search-side library (float64). Infinitesimal reformulation of the Wang-Cheng conjecture.

Conjecture (Wang & Cheng 2022, eq. (2)): for sorted hazard vectors lam, mu (ascending),
  mu - lam in cone(basic l-vectors)  ==>  T(lam) >=_lr T(mu), i.e. f_lam(t)/f_mu(t) nondecreasing on t>0.
Equivalent infinitesimal form (integrate along the segment lam + s(mu-lam), which stays sorted):
  for every sorted lam>0 and basic l-vector v, h(t) = sum_i v_i d/dlam_i log f_lam(t) is nonincreasing in t.
"""
import itertools, numpy as np

def basic_l_vectors(n):
    """All basic l-vectors of length n (Wang-Cheng 2022, p.2): v1=1; exists p with v_i in {0,1} for i<=p,
    v_i in {-1,0} for i>p; #(+1) >= #(-1)."""
    out = set()
    for p in range(1, n + 1):
        for head in itertools.product((0, 1), repeat=p - 1):
            for tail in itertools.product((-1, 0), repeat=n - p):
                v = (1,) + head + tail
                if v.count(1) >= v.count(-1):
                    out.add(v)
    return sorted(out, reverse=True)

def h_vals(lam, v, t):
    """h(t) = sum_i v_i * d log f_lam(t) / d lam_i, vectorised over t (1-D array)."""
    lam = np.asarray(lam, float)[:, None]; v = np.asarray(v, float)[:, None]
    x = lam * t[None, :]
    phi = 1.0 / np.expm1(x)
    S = (lam * phi).sum(0)
    dphi = -phi * (1.0 + phi)
    g = t[None, :] * phi + (phi + x * dphi) / S[None, :]
    return (v * g).sum(0)

def max_increase(lam, v, t):
    h = h_vals(lam, v, t)
    runmin = np.minimum.accumulate(h)
    inc = h - runmin
    j = int(np.argmax(inc))
    k = int(np.argmin(h[:j + 1])) if j > 0 else 0
    return inc[j], t[k], t[j]

def g_terms(lam, t):
    """Matrix g[i, k] = d log f_lam(t_k) / d lam_i."""
    lam = np.asarray(lam, float)[:, None]
    x = lam * t[None, :]
    with np.errstate(over='ignore'):
        phi = 1.0 / np.expm1(x)
    S = (lam * phi).sum(0)
    dphi = -phi * (1.0 + phi)
    return t[None, :] * phi + (phi + x * dphi) / S[None, :]

def cancel_ratio(lam, v, t, rel=1e-5):
    """r(t) = h'(t) / sum_i |v_i g_i'(t)| in [-1,1]; conjecture <=> r <= 0 everywhere (t>0)."""
    tp, tm = t * (1 + rel), t * (1 - rel)
    dg = (g_terms(lam, tp) - g_terms(lam, tm)) / (tp - tm)[None, :]
    v = np.asarray(v, float)[:, None]
    num = (v * dg).sum(0); den = np.abs(v * dg).sum(0)
    return num / den

def dg_terms(lam, t):
    """Analytic d/dt of g_terms: matrix dg[i,k] = d/dt d log f_lam(t_k)/d lam_i."""
    lam = np.asarray(lam, float)[:, None]
    x = lam * t[None, :]
    with np.errstate(over='ignore', invalid='ignore'):
        phi = 1.0 / np.expm1(x)
    p1 = -phi * (1.0 + phi)
    p2 = phi * (1.0 + phi) * (1.0 + 2.0 * phi)
    S = (lam * phi).sum(0); Sp = (lam ** 2 * p1).sum(0)
    A = phi + x * p1
    Ap = lam * (2.0 * p1 + x * p2)
    return phi + x * p1 + (Ap * S[None, :] - A * Sp[None, :]) / (S ** 2)[None, :]

def hprime(lam, v, t):
    return (np.asarray(v, float)[:, None] * dg_terms(lam, t)).sum(0)

def worst_basic(a):
    """max over basic l-vectors v of sum v_i a_i (exact combinatorial maximisation, O(n^2 log n)).
    Returns (value, v)."""
    a = list(a); n = len(a); best = (-np.inf, None)
    for p in range(1, n + 1):
        head = sorted(range(1, p), key=lambda i: -a[i])          # best candidates for +1 first
        tail = sorted(range(p, n), key=lambda i: a[i])           # most negative first for -1
        for k in range(0, n - p + 1):
            if k - 1 > len(head):
                break
            v = [0] * n; v[0] = 1; val = a[0]
            for i in tail[:k]:
                v[i] = -1; val -= a[i]
            # ones: mandatory k-1 best head entries, plus any further positive ones
            for j, i in enumerate(head):
                if j < k - 1 or a[i] > 0:
                    v[i] = 1; val += a[i]
            if val > best[0]:
                best = (val, tuple(v))
    return best

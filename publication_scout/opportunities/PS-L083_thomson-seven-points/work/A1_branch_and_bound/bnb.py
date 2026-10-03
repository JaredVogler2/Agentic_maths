#!/usr/bin/env python3
"""PS-L083 A1: prototype Schwartz-style interval branch-and-bound for the Coulomb energy of N points on S^2.
COST PROBE ONLY: float64 numpy, no directed rounding (not a certificate). Its purpose is to count boxes.

Normalised configuration space (WLOG by rotation + relabelling): p0 = north pole; p1 = the point nearest p0, on the
meridian phi = 0; p2..p_{N-1} labelled by increasing phi in [0, 2pi]. Coordinates (dimension d = 2N-3):
  theta1, (theta_i, phi_i) for i = 2..N-1.  Constraints used for pruning: theta1 <= theta_i, phi_i <= phi_{i+1}.
Lower bound on a box = max(naive, taylor):
  naive : sum over pairs of 1/d_max, d_max^2 = 2 - 2 min(x_i . x_j) over the box (interval trig);
  taylor: E(c) - sum_k |dE/du_k(c)| h_k - 1/2 sum_pairs M_p |h_p|^2,  M_p = 4/r_min^3 + 2/r_min^2 (bound on the
          operator norm of the pair-energy Hessian in angle coordinates; derivation in README.md).
Proof structure being costed: (i) a local certificate on U = union of coordinate balls of (metric) radius rho
around every normalised copy of the known minimiser (E - E_min >= lambda/2 dist^2 there); (ii) a global branch and
bound proving E > E_min + delta on every box not contained in U. rho = sqrt(4 delta / lambda), so the boundary gap
lambda rho^2 / 2 = 2 delta exceeds delta. A box is pruned when LB > E_min + delta or it violates the ordering
constraints; it is a 'U' leaf when it lies inside U; it is 'stuck' when it is neither and its metric half-width is
below hmin (stuck > 0 means the run did not close). Usage: bnb.py N delta [hmin] [time_limit_s]
"""
import sys, json, time, math
import numpy as np
TWO_PI = 2 * math.pi
EMIN = {3: math.sqrt(3), 4: 3.674234614174767, 5: 6.474691494688162, 6: 9.985281374238570, 7: 14.452977414221343}

def icos(lo, hi):
    c1, c2 = np.cos(lo), np.cos(hi)
    mn, mx = np.minimum(c1, c2), np.maximum(c1, c2)
    kmax = np.ceil(lo / TWO_PI) * TWO_PI
    mx = np.where(kmax <= hi, 1.0, mx)
    kmin = np.ceil((lo - math.pi) / TWO_PI) * TWO_PI + math.pi
    mn = np.where(kmin <= hi, -1.0, mn)
    return mn, mx

def isin(lo, hi):
    return icos(lo - math.pi / 2, hi - math.pi / 2)

def imul(a, b):
    p = np.stack([a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]])
    return p.min(0), p.max(0)

def unpack(N, v):
    """v: (B, d) -> theta (B, N), phi (B, N) with p0 fixed (0,0) and phi1 = 0."""
    B = v.shape[0]
    th = np.zeros((B, N)); ph = np.zeros((B, N))
    th[:, 1] = v[:, 0]
    for i in range(2, N):
        th[:, i] = v[:, 1 + 2 * (i - 2)]; ph[:, i] = v[:, 2 + 2 * (i - 2)]
    return th, ph

def pos(th, ph):
    st, ct, sp_, cp = np.sin(th), np.cos(th), np.sin(ph), np.cos(ph)
    X = np.stack([st * cp, st * sp_, ct], -1)
    Xt = np.stack([ct * cp, ct * sp_, -st], -1)
    Xp = np.stack([-st * sp_, st * cp, np.zeros_like(st)], -1)
    return X, Xt, Xp

def energy_grad(N, c):
    th, ph = unpack(N, c)
    X, Xt, Xp = pos(th, ph)
    B = c.shape[0]
    E = np.zeros(B)
    F = np.zeros((B, N, 3))  # sum_j f'(t_ij) x_j
    for i in range(N):
        for j in range(i + 1, N):
            t = np.clip((X[:, i] * X[:, j]).sum(-1), -1, 1 - 1e-300)
            r2 = np.maximum(2 - 2 * t, 1e-300)
            E += r2 ** -0.5
            fp = r2 ** -1.5
            F[:, i] += fp[:, None] * X[:, j]; F[:, j] += fp[:, None] * X[:, i]
    gt = (Xt * F).sum(-1); gp = (Xp * F).sum(-1)
    g = np.zeros_like(c)
    g[:, 0] = gt[:, 1]
    for i in range(2, N):
        g[:, 1 + 2 * (i - 2)] = gt[:, i]; g[:, 2 + 2 * (i - 2)] = gp[:, i]
    return E, g

def lower_bound(N, lo, hi):
    B = lo.shape[0]
    thl, phl = unpack(N, lo); thh, phh = unpack(N, hi)
    cth = icos(thl, thh); sth = isin(thl, thh)
    naive = np.zeros(B)
    quad = np.zeros(B)
    h = (hi - lo) / 2
    hth, hph = unpack(N, h)
    hp2 = hth ** 2 + hph ** 2          # per point squared half-widths (theta, phi)
    anyzero = np.zeros(B, bool)
    for i in range(N):
        for j in range(i + 1, N):
            a = imul((cth[0][:, i], cth[1][:, i]), (cth[0][:, j], cth[1][:, j]))
            if i == 0:
                dlo, dhi = cth[0][:, j], cth[1][:, j]
            else:
                cd = icos(phl[:, i] - phh[:, j], phh[:, i] - phl[:, j])
                b = imul(imul((sth[0][:, i], sth[1][:, i]), (sth[0][:, j], sth[1][:, j])), cd)
                dlo, dhi = a[0] + b[0], a[1] + b[1]
            dlo = np.maximum(dlo, -1.0); dhi = np.minimum(dhi, 1.0)
            r2max = 2 - 2 * dlo; r2min = np.maximum(2 - 2 * dhi, 0.0)
            naive += r2max ** -0.5
            zero = r2min <= 1e-14
            anyzero |= zero
            rmin = np.sqrt(np.where(zero, 1.0, r2min))
            Mp = 4 / rmin ** 3 + 2 / rmin ** 2
            quad += 0.5 * Mp * (hp2[:, i] + hp2[:, j])
    c = (lo + hi) / 2
    Ec, g = energy_grad(N, c)
    taylor = Ec - (np.abs(g) * h).sum(1) - quad
    taylor = np.where(anyzero, -np.inf, taylor)
    return np.maximum(naive, taylor), Ec

def ordering_ok(N, lo, hi):
    ok = np.ones(lo.shape[0], bool)
    for i in range(2, N):
        ok &= hi[:, 1 + 2 * (i - 2)] >= lo[:, 0]              # theta_i >= theta_1 possible
    for i in range(2, N - 1):
        ok &= lo[:, 2 + 2 * (i - 2)] <= hi[:, 2 + 2 * (i - 1)]  # phi_i <= phi_{i+1} possible
    return ok

def metric_halfwidth(N, lo, hi):
    w = (hi - lo) / 2
    # scale phi widths by max sin(theta) of that point (metric length on the sphere)
    for i in range(2, N):
        k = 1 + 2 * (i - 2)
        smax = isin(lo[:, k], hi[:, k])[1]
        w[:, k + 1] = w[:, k + 1] * smax
    return w

LAMBDA = {4: 0.6889, 5: 0.2501, 6: 0.6035, 7: 0.009197}   # min Riemannian Hessian eigenvalue mod SO(3)

def minimiser(N):
    if N == 4:
        c = 1 / math.sqrt(3); return np.array([(c, c, c), (c, -c, -c), (-c, c, -c), (-c, -c, c)])
    if N == 6:
        return np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    k = {5: 3, 7: 5}[N]
    return np.array([(0, 0, 1), (0, 0, -1)] + [(math.cos(2 * math.pi * j / k), math.sin(2 * math.pi * j / k), 0)
                                               for j in range(k)])

def minimiser_copies(N):
    out = []
    for X0 in (minimiser(N), minimiser(N) * np.array([1, -1, 1])):
        for a in range(N):
            dots = X0 @ X0[a]
            others = [b for b in range(N) if b != a]
            m = max(dots[b] for b in others)
            for b in others:
                if dots[b] < m - 1e-9:
                    continue
                z = X0[a]; v = X0[b] - (X0[b] @ z) * z; xax = v / np.linalg.norm(v); yax = np.cross(z, xax)
                Y = X0 @ np.stack([xax, yax, z]).T
                rest = [i for i in range(N) if i not in (a, b)]
                th = np.arccos(np.clip(Y[:, 2], -1, 1)); ph = np.mod(np.arctan2(Y[:, 1], Y[:, 0]), 2 * math.pi)
                polar = [i for i in rest if abs(th[i] - math.pi) < 1e-9]
                rest.sort(key=lambda i: ph[i] if i not in polar else -1)
                # a point at the south pole has an arbitrary phi: try every slot for it
                orders = [rest]
                if polar:
                    p = polar[0]; base = [i for i in rest if i != p]
                    orders = [base[:k] + [p] + base[k:] for k in range(len(base) + 1)]
                for order in orders:
                    c = [th[b]]; free = [False]
                    for i in order:
                        c += [th[i], ph[i]]; free += [False, i in polar]
                    out.append((np.array(c), np.array(free)))
    return out

def inside_U(L, H, copies, rho):
    res = np.zeros(L.shape[0], bool)
    for c, free in copies:
        # phi coordinates: radius rho / sin(theta) (metric ball), free if the point is at a pole
        r = np.full(c.shape, rho)
        for k in range(2, len(c), 2):
            st = math.sin(c[k - 1])
            r[k] = np.inf if free[k] or st < 1e-12 else rho / st
        ok = np.all((L >= c - r) & (H <= c + r), axis=1)
        res |= ok
    return res

def run(N, delta, hmin=1e-3, maxboxes=2_000_000_00, chunk=400_000, time_limit=2400):
    d = 2 * N - 3
    lo = np.zeros((1, d)); hi = np.zeros((1, d))
    hi[0, 0] = math.pi
    for i in range(2, N):
        hi[0, 1 + 2 * (i - 2)] = math.pi; hi[0, 2 + 2 * (i - 2)] = TWO_PI
    stats = dict(N=N, d=d, delta=delta, hmin=hmin, processed=0, pruned_lb=0, pruned_order=0, leaves=0, near_leaves=0,
                 best_center_energy=float('inf'), levels=[])
    copies = minimiser_copies(N)
    rho = math.sqrt(4 * delta / LAMBDA[N])
    stats['rho'] = rho; stats['n_copies'] = len(copies)
    t0 = time.time()
    level = 0
    leaf_centers = []
    near_centers = []
    while lo.shape[0] and stats['processed'] < maxboxes and time.time() - t0 < time_limit:
        nxt_lo, nxt_hi = [], []
        for s in range(0, lo.shape[0], chunk):
            if time.time() - t0 > time_limit:
                nxt_lo.append(lo[s:]); nxt_hi.append(hi[s:]); break
            L, H = lo[s:s + chunk], hi[s:s + chunk]
            stats['processed'] += L.shape[0]
            ok = ordering_ok(N, L, H)
            stats['pruned_order'] += int((~ok).sum())
            L, H = L[ok], H[ok]
            if not L.shape[0]:
                continue
            lb, Ec = lower_bound(N, L, H)
            stats['best_center_energy'] = min(stats['best_center_energy'], float(Ec.min()))
            keep = lb <= EMIN[N] + delta
            stats['pruned_lb'] += int((~keep).sum())
            L, H, Ec = L[keep], H[keep], Ec[keep]
            near = inside_U(L, H, copies, rho)
            stats['near_leaves'] += int(near.sum())
            L, H = L[~near], H[~near]
            w = metric_halfwidth(N, L, H)
            leaf = w.max(1) < hmin
            stats['leaves'] += int(leaf.sum())
            if leaf.any() and len(leaf_centers) < 2000:
                leaf_centers += ((L[leaf] + H[leaf]) / 2).tolist()[:2000 - len(leaf_centers)]
            L, H, w = L[~leaf], H[~leaf], w[~leaf]
            k = w.argmax(1)
            idx = np.arange(L.shape[0])
            midv = (L[idx, k] + H[idx, k]) / 2
            L2, H1 = L.copy(), H.copy()
            H1[idx, k] = midv; L2[idx, k] = midv
            nxt_lo += [L, L2]; nxt_hi += [H1, H]
        lo = np.concatenate(nxt_lo) if nxt_lo else np.zeros((0, d))
        hi = np.concatenate(nxt_hi) if nxt_hi else np.zeros((0, d))
        stats['levels'].append([level, int(lo.shape[0])])
        print('level', level, 'open', lo.shape[0], 'processed', stats['processed'], 'U', stats['near_leaves'],
              'stuck', stats['leaves'], round(time.time() - t0, 1), file=sys.stderr, flush=True)
        if lo.shape[0] > 40_000_000:
            break
        level += 1
    stats['open_at_stop'] = int(lo.shape[0])
    stats['complete'] = lo.shape[0] == 0
    stats['seconds'] = round(time.time() - t0, 1)
    if leaf_centers:
        Ec, _ = energy_grad(N, np.array(leaf_centers))
        stats['leaf_center_energy_minus_Emin_max'] = float(Ec.max() - EMIN[N])
    return stats

if __name__ == '__main__':
    N = int(sys.argv[1]); delta = float(sys.argv[2])
    hmin = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-3
    tl = float(sys.argv[4]) if len(sys.argv) > 4 else 2400
    st = run(N, delta, hmin, time_limit=tl)
    print(json.dumps({k: v for k, v in st.items() if k != 'levels'}))
    with open(f'runs_N{N}.jsonl', 'a') as f:
        f.write(json.dumps(st) + '\n')

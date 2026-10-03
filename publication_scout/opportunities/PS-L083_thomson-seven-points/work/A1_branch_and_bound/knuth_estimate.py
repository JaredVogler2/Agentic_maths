#!/usr/bin/env python3
"""Knuth (1975) random-probe estimator of the size of the bnb.py search tree (same tree: same box test, same split
rule), so that the cost for N = 5, 6, 7 can be estimated without running the tree. Each probe walks from the root,
evaluates both children of the current box, multiplies its weight by the number of children that stay open
(neither pruned nor a U-leaf nor stuck), and descends into a uniformly random open child. The mean over probes of
sum_k W_k (W_k = product of open-child counts down to depth k) is an unbiased estimate of the number of open
(internal) nodes; evaluated boxes = 1 + 2 * internal nodes. Usage: knuth_estimate.py N delta frontier_target [seed] [reps]  (negative target = plain probes from root)"""
import sys, json, time, math
import numpy as np
import bnb

def status(N, L, H, copies, rho, delta, hmin):
    """0 = closed (pruned / U-leaf / ordering), 1 = open, 2 = stuck leaf (counts as closed but recorded)."""
    st = np.zeros(L.shape[0], int)
    ok = bnb.ordering_ok(N, L, H)
    lb, Ec = bnb.lower_bound(N, L, H)
    open_ = ok & (lb <= bnb.EMIN[N] + delta)
    open_ &= ~bnb.inside_U(L, H, copies, rho)
    w = bnb.metric_halfwidth(N, L, H)
    stuck = open_ & (w.max(1) < hmin)
    st[open_ & ~stuck] = 1
    st[stuck] = 2
    return st

def split(N, L, H):
    w = bnb.metric_halfwidth(N, L, H)
    k = w.argmax(1); idx = np.arange(L.shape[0])
    mid = (L[idx, k] + H[idx, k]) / 2
    H1 = H.copy(); H1[idx, k] = mid
    L2 = L.copy(); L2[idx, k] = mid
    return (L, H1), (L2, H)

def bfs_prefix(N, delta, target, hmin=1e-9, time_limit=600):
    """exact BFS until the open frontier has >= target boxes; returns (internal nodes so far, frontier lo, hi)."""
    d = 2 * N - 3
    lo = np.zeros((1, d)); hi = np.zeros((1, d)); hi[0, 0] = math.pi
    for i in range(2, N):
        hi[0, 1 + 2 * (i - 2)] = math.pi; hi[0, 2 + 2 * (i - 2)] = 2 * math.pi
    copies = bnb.minimiser_copies(N); rho = math.sqrt(4 * delta / bnb.LAMBDA[N])
    internal = 0; t0 = time.time(); levels = 0
    while 0 < lo.shape[0] < target and time.time() - t0 < time_limit:
        internal += lo.shape[0]
        (L1, H1), (L2, H2) = split(N, lo, hi)
        L = np.concatenate([L1, L2]); H = np.concatenate([H1, H2])
        st = status(N, L, H, copies, rho, delta, hmin)
        lo, hi = L[st == 1], H[st == 1]; levels += 1
    return internal, lo, hi, levels

def estimate(N, delta, probes, seed=1, hmin=1e-9, maxdepth=400, start=None):
    rng = np.random.default_rng(seed)
    d = 2 * N - 3
    if start is None:
        lo = np.zeros((probes, d)); hi = np.zeros((probes, d)); hi[:, 0] = math.pi
        for i in range(2, N):
            hi[:, 1 + 2 * (i - 2)] = math.pi; hi[:, 2 + 2 * (i - 2)] = 2 * math.pi
    else:
        lo, hi = start[0].copy(), start[1].copy(); probes = lo.shape[0]
    copies = bnb.minimiser_copies(N); rho = math.sqrt(4 * delta / bnb.LAMBDA[N])
    W = np.ones(probes); total = np.ones(probes)   # the start box is open
    alive = np.ones(probes, bool); depth_profile = []; stuck = np.zeros(probes)
    for depth in range(maxdepth):
        idx = np.where(alive)[0]
        if idx.size == 0:
            break
        (L1, H1), (L2, H2) = split(N, lo[idx], hi[idx])
        s1 = status(N, L1, H1, copies, rho, delta, hmin); s2 = status(N, L2, H2, copies, rho, delta, hmin)
        stuck[idx] += W[idx] * ((s1 == 2).astype(float) + (s2 == 2))
        o1, o2 = s1 == 1, s2 == 1
        c = o1.astype(int) + o2
        W[idx] = W[idx] * c
        total[idx] += W[idx]
        pick2 = np.where(o1 & o2, rng.random(idx.size) < 0.5, o2)
        lo[idx] = np.where(pick2[:, None], L2, L1); hi[idx] = np.where(pick2[:, None], H2, H1)
        alive[idx] = c > 0
        depth_profile.append(float(W.mean()))
    internal = total.mean()
    se = total.std(ddof=1) / math.sqrt(probes)
    return dict(N=N, d=d, delta=delta, probes=probes, seed=seed, est_internal_nodes=internal, se=se,
                est_evaluated_boxes=1 + 2 * internal, est_stuck_weight=float(stuck.mean()),
                max_depth=len(depth_profile), unfinished_probes=int(alive.sum()),
                depth_profile_every5=depth_profile[::5])

def stratified(N, delta, target, reps=1, seed=1):
    """exact BFS prefix to a frontier of >= target open boxes, then one Knuth probe per frontier box, reps times."""
    internal, lo, hi, levels = bfs_prefix(N, delta, target)
    ests = []; diag = []
    for r in range(reps):
        e = estimate(N, delta, 0, seed + r, start=(lo, hi))
        ests.append(e['est_internal_nodes'] * lo.shape[0])
        diag.append(dict(max_depth=e['max_depth'], unfinished=e['unfinished_probes'],
                         stuck_weight=e['est_stuck_weight'] * lo.shape[0]))
    est = internal + float(np.mean(ests))
    return dict(N=N, d=2 * N - 3, delta=delta, mode='stratified', prefix_levels=levels, prefix_internal=internal,
                frontier=int(lo.shape[0]), reps=reps, est_internal_nodes=est, est_evaluated_boxes=1 + 2 * est,
                rep_estimates=[internal + x for x in ests], diagnostics=diag)

if __name__ == '__main__':
    N = int(sys.argv[1]); delta = float(sys.argv[2]); P = int(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    reps = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    t0 = time.time()
    r = stratified(N, delta, P, reps, seed) if P > 0 else estimate(N, delta, -P, seed)
    r['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in r.items() if k != 'depth_profile_every5'}))
    with open('knuth_estimates.jsonl', 'a') as f:
        f.write(json.dumps(r) + '\n')

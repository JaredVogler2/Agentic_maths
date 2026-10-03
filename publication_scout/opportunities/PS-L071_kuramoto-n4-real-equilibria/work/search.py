#!/usr/bin/env python3
"""Screening search for parameters maximising the number of real equilibria (numerical; records are re-certified
exactly with verification/exact_count.py).

usage: search.py MODE SEED SECONDS OUTFILE
MODE: signedP0  (signed b, P = 0), signedP (signed b, free P), posP (b > 0, free P), posP0 (b > 0, P = 0)
Objective (lexicographic): maximise #real, then minimise the smallest |Im| over non-real solutions
(a conjugate pair must collide on the real axis to become real).
GAPMODE=angle uses max |Im theta|; INIT=json seeds the first restart.
Restarts: random start, hill-climb with adaptive step, restart after stagnation.
"""
import sys, os, time, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import homotopy as h

mode, seed, secs, outf = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
rng = np.random.default_rng(seed)
start = h.load_start()


def project(p):
    p = p.copy()
    if mode.startswith('pos'):
        p[:6] = np.abs(p[:6]) + 1e-3
    if mode.endswith('P0'):
        p[6:] = 0
    # scale normalisation: ||b|| = 10 (counts are invariant under joint scaling of b and P)
    s = 10.0 / np.linalg.norm(p[:6])
    return p * s


GAPMODE = os.environ.get('GAPMODE', 'xy')
INIT = os.environ.get('INIT')  # optional JSON list of 9 floats: first restart starts here


def score(Z):
    if GAPMODE == 'angle':
        # |Im theta_i| = |log|x_i + i y_i|| ; zero iff the solution is real
        w = np.stack([Z[:, 0] + 1j * Z[:, 1], Z[:, 2] + 1j * Z[:, 3], Z[:, 4] + 1j * Z[:, 5]], axis=1)
        im = np.abs(np.log(np.abs(w))).max(axis=1)
        im = np.where(np.abs(Z.imag).max(axis=1) < 1e-7, 0.0, np.maximum(im, 1e-6))
    else:
        im = np.abs(Z.imag).max(axis=1)
    nr = int(np.sum(im < 1e-7))
    nonreal = im[im >= 1e-7]
    gap = float(nonreal.min()) if len(nonreal) else 0.0
    return nr, gap


def evaluate(p, Zprev=None, pprev=None):
    if Zprev is not None:
        Z = h.track(Zprev, np.asarray(pprev, complex), np.asarray(p, complex), rng, nsteps_min=8)
        if Z is not None:
            F, _, _ = h.F_and_J(Z, np.asarray(p, complex))
            Dm = np.abs(Z[:, None, :] - Z[None, :, :]).max(axis=2) + np.eye(20)
            if np.max(np.abs(F)) < 1e-9 and Dm.min() > 1e-6:
                return Z
    return h.solve_all(p, rng, start=start)


t0 = time.time()
best_global = (-1, 0)
nevals = 0
hist = {}
with open(outf, 'a') as fo:
    while time.time() - t0 < secs:
        p = rng.normal(size=9) * np.r_[np.ones(6) * 8, np.ones(3) * 2 * rng.random()]
        if INIT and nevals == 0:
            p = np.array(json.loads(INIT), float)
        p = project(p)
        Z = evaluate(p); nevals += 1
        if Z is None:
            continue
        cur = score(Z)
        hist[cur[0]] = hist.get(cur[0], 0) + 1
        sigma = 0.5; stall = 0
        while stall < 60 and time.time() - t0 < secs:
            q = project(p + sigma * rng.normal(size=9))
            Zq = evaluate(q, Z, p); nevals += 1
            if Zq is None:
                stall += 1; sigma *= 0.7; continue
            sc = score(Zq)
            if (sc[0] > cur[0]) or (sc[0] == cur[0] and sc[1] < cur[1]):
                p, Z, cur = q, Zq, sc
                stall = 0; sigma = min(sigma * 1.3, 2.0)
            else:
                stall += 1; sigma = max(sigma * 0.85, 1e-4)
        rec = dict(mode=mode, seed=seed, nreal=cur[0], gap=cur[1], p=list(map(float, p)),
                   t=round(time.time() - t0, 1), nevals=nevals)
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        if cur[0] > best_global[0]:
            best_global = cur
print(json.dumps(dict(mode=mode, seed=seed, best=best_global, nevals=nevals, restart_start_hist=hist)))

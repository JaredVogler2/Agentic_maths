#!/usr/bin/env python3
"""A3 screening driver (numerical; any record is re-certified exactly).
usage: a3.py STRATEGY SPACE SEED SECONDS OUTPREFIX [INIT_JSON]
STRATEGY: sobol  - scrambled Sobol points, full parameter homotopy from the stored start system
          walk   - broad random-walk sampling (heavy steps, retracked solution sets)
          cma    - CMA-ES on the discriminant-aware objective J = sum over non-real solutions of max_i |Im theta_i|
                   (J = 0 iff all 20 solutions real; a conjugate pair reaches the real torus exactly at a fold of the
                   real discriminant), lexicographically preceded by -#real
SPACE: signedP, posP, signedP0, posP0 (pos: b = |u| + 1e-3; P0: P = 0); normalisation ||b|| = 10.
Writes OUTPREFIX.jsonl (records with nreal >= REC) and OUTPREFIX.summary.json (exact evaluation counts, histogram).
"""
import sys, os, time, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kt

strat, space, seed, secs, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
INIT = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else None
rng = np.random.default_rng(seed)
REC = 18  # store every screened point with >= 18 real (any space)
OBJ = os.environ.get('OBJ', 'lex')  # 'lex': (-#real, J); 'J': pure J (continuous across folds)
DIM = 6 if space.endswith('P0') else 9


def to_p(u):
    u = np.asarray(u, float)
    b = u[:6].copy()
    if space.startswith('pos'):
        b = np.abs(b) + 1e-3
    P = np.zeros(3) if DIM == 6 else u[6:9]
    s = 10.0 / np.linalg.norm(b)
    return np.r_[b * s, P * s]


def J_of(Z):
    nr, nonreal = kt.score(Z)
    return nr, float(nonreal.sum()) / 2.0, (float(nonreal[0]) if len(nonreal) else 0.0)

hist = {}; n_screen = 0; n_attempt = 0; n_fail = 0
best = (-1, 1e9); best_rec = None
fo = open(outp + '.jsonl', 'a')
t0 = time.time()


def log(p, Z, tag):
    global best, best_rec, n_screen
    n_screen += 1
    nr, J, gap = J_of(Z)
    hist[nr] = hist.get(nr, 0) + 1
    if (nr, -J) > (best[0], -best[1]):
        best = (nr, J); best_rec = dict(nreal=nr, J=J, gap=gap, p=list(map(float, p)), tag=tag)
    if nr >= REC:
        fo.write(json.dumps(dict(strategy=strat, space=space, seed=seed, nreal=nr, J=J, gap=gap,
                                 p=list(map(float, p)), tag=tag, t=round(time.time() - t0, 1))) + '\n'); fo.flush()
    return nr, J


def full(p):
    global n_attempt, n_fail
    n_attempt += 1
    Z = kt.solve_all(p, rng)
    if Z is None:
        n_fail += 1
    return Z


def near(Z, pa, pb):
    global n_attempt, n_fail
    n_attempt += 1
    Zb = kt.retrack(Z, pa, pb, rng)
    if Zb is None:
        Zb = kt.solve_all(pb, rng, tries=2)
        if Zb is None:
            n_fail += 1
    return Zb


def dump_summary():
    json.dump(dict(strategy=strat, obj=OBJ, space=space, seed=seed, seconds=round(time.time() - t0, 1),
                   screened_evaluations=n_screen, attempted=n_attempt, failed=n_fail,
                   hist={str(k): v for k, v in sorted(hist.items())}, best=best_rec),
              open(outp + '.summary.json', 'w'), indent=1)

last_dump = time.time()
if strat == 'sobol':
    from scipy.stats import qmc
    sob = qmc.Sobol(d=DIM, scramble=True, seed=seed)
    while time.time() - t0 < secs:
        U = sob.random(256)
        for u in U:
            # b in [-1,1]^6 (signed) ; P in [-1,1]^3 * 0.6 * ||b|| scale (after normalisation P range +-6)
            v = 2 * u - 1
            if DIM == 9:
                v = np.r_[v[:6], v[6:] * 0.6 * np.linalg.norm(v[:6] if space.startswith('signed') else np.abs(v[:6]) + 1e-3)]
            p = to_p(v)
            Z = full(p)
            if Z is not None:
                log(p, Z, 'sobol')
        if time.time() - last_dump > 30:
            dump_summary(); last_dump = time.time()
elif strat == 'walk':
    while time.time() - t0 < secs:
        u = rng.normal(size=DIM) * np.r_[np.ones(6), np.ones(DIM - 6) * 0.5 * rng.random()]
        p = to_p(u); Z = full(p)
        if Z is None:
            continue
        log(p, Z, 'walk')
        for step in range(2000):
            sig = rng.choice([0.03, 0.1, 0.3])
            u2 = u + sig * np.linalg.norm(u[:6]) * rng.normal(size=DIM) / np.sqrt(DIM)
            q = to_p(u2)
            Zq = near(Z, p, q)
            if Zq is None:
                break
            u, p, Z = u2, q, Zq
            log(p, Z, 'walk')
            if time.time() - t0 > secs:
                break
        if time.time() - last_dump > 30:
            dump_summary(); last_dump = time.time()
elif strat == 'cma':
    while time.time() - t0 < secs:
        if INIT is not None and n_screen == 0:
            m = np.array(INIT[:DIM], float)
            if DIM == 9 and len(INIT) == 9 and np.allclose(m[6:], 0):
                m[6:] = 0.05 * rng.normal(size=3)
            sigma = 0.15
        else:
            m = rng.normal(size=DIM) * np.r_[np.ones(6) * 3, np.ones(DIM - 6) * rng.random()]
            m = to_p(m); sigma = 0.6
        m = to_p(m)[:DIM] if DIM == 9 else to_p(m)[:6]
        pm = to_p(m); Zm = full(pm)
        if Zm is None:
            continue
        fm = log(pm, Zm, 'cma-mean')
        lam = 10; mu = 5
        w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / np.sum(w ** 2)
        C = np.eye(DIM); pc = np.zeros(DIM); ps = np.zeros(DIM)
        cc = 4 / (DIM + 4); cs = (mueff + 2) / (DIM + mueff + 5); c1 = 2 / ((DIM + 1.3) ** 2 + mueff)
        cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((DIM + 2) ** 2 + mueff)); damps = 1 + cs
        chiN = np.sqrt(DIM) * (1 - 1 / (4 * DIM) + 1 / (21 * DIM ** 2))
        bestf = (-fm[0], fm[1]) if OBJ == 'lex' else (0, fm[1]); stall = 0; gen = 0
        while stall < 40 and time.time() - t0 < secs:
            gen += 1
            Dg, Bm = np.linalg.eigh(C); Dg = np.sqrt(np.maximum(Dg, 1e-20))
            ys = []; fs = []; sols = []
            for k in range(lam):
                y = Bm @ (Dg * rng.normal(size=DIM))
                q = to_p(m + sigma * y)
                Zq = near(Zm, pm, q)
                if Zq is None:
                    continue
                nr, J = log(q, Zq, 'cma')
                ys.append(y); fs.append((-nr, J) if OBJ == 'lex' else (0, J)); sols.append((q, Zq))
            if len(ys) < mu:
                sigma *= 0.5; stall += 1; continue
            order = sorted(range(len(ys)), key=lambda i: fs[i])
            Y = np.array([ys[i] for i in order[:mu]])
            yw = w @ Y
            m_new = m + sigma * yw
            # move mean, retrack mean solution set
            pm2 = to_p(m_new)
            Zm2 = near(Zm, pm, pm2)
            if Zm2 is None:
                q, Zq = sols[order[0]]; Zm2 = Zq; pm2 = q
                m_new = m + sigma * ys[order[0]]
            else:
                log(pm2, Zm2, 'cma-mean')
            m, pm, Zm = m_new, pm2, Zm2
            Cinvsqrt = Bm @ np.diag(1 / Dg) @ Bm.T
            ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * Cinvsqrt @ yw
            hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * gen)) < (1.4 + 2 / (DIM + 1)) * chiN
            pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * mueff) * yw
            C = (1 - c1 - cmu) * C + c1 * np.outer(pc, pc) + cmu * (Y.T * w) @ Y
            sigma *= np.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1))
            sigma = float(np.clip(sigma, 1e-6, 2.0))
            f0 = fs[order[0]]
            if f0 < bestf and (f0[0] < bestf[0] or f0[1] < bestf[1] * (1 - 1e-4)):
                bestf = f0; stall = 0
            else:
                stall += 1
            if time.time() - last_dump > 30:
                dump_summary(); last_dump = time.time()
        fo.write(json.dumps(dict(strategy=strat, space=space, seed=seed, restart_end=True, bestf=list(bestf),
                                 p=list(map(float, pm)), t=round(time.time() - t0, 1))) + '\n'); fo.flush()
dump_summary()
print(json.dumps(dict(strategy=strat, space=space, screened=n_screen, attempted=n_attempt, failed=n_fail,
                      hist=hist, best=best_rec)))

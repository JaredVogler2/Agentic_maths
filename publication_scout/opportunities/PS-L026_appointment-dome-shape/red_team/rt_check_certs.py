"""Re-verify every stored certified optimum with the red-team evaluator (rt_eval.F_mp2).
For each row: high-precision gradient (dps 80, central FD h=1e-25), FD Hessian (dps 30), Newton step size,
positive-definiteness, F value agreement, x > 0, own dome test on the midpoint with margin vs the Newton step.
Usage: python3 rt_check_certs.py OUT.jsonl file1.jsonl [file2 ...]
"""
import sys, os, json, time
import mpmath as mp
from multiprocessing import Pool
from rt_eval import F_mp2, is_dome

def check(row):
    t0 = time.time()
    args = (row['wW'], row['wI'], row['wO'] or 0, row['T'])
    mp.mp.dps = 80
    x = [mp.mpf(v) for v in row['x']]
    m = len(x)
    h = mp.mpf('1e-25')
    g = []
    for i in range(m):
        xp = list(x); xm = list(x); xp[i] += h; xm[i] -= h
        g.append((F_mp2(xp, *args) - F_mp2(xm, *args)) / (2 * h))
    Fv = F_mp2(x, *args)
    Fdiff = abs(Fv - mp.mpf(row['F']))
    if os.environ.get('HESS') == 'float':
        # float64 FD Hessian (independent fast evaluator rt_hunt.F_fast); adequate for lmin / Newton-step size
        import numpy as np
        from rt_hunt import F_fast
        xf = np.array([float(v) for v in x]); hf = 1e-4
        fa = lambda z: F_fast(z, args[0], args[1], args[2], args[3])
        Hf = np.zeros((m, m))
        for i in range(m):
            for j in range(i, m):
                acc = 0.0
                for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    z = xf.copy(); z[i] += si * hf; z[j] += sj * hf
                    acc += si * sj * fa(z)
                Hf[i, j] = Hf[j, i] = acc / (4 * hf * hf)
        mp.mp.dps = 30
        H = mp.matrix(Hf.tolist())
    else:
        mp.mp.dps = 30
        hh = mp.mpf('1e-7')
        f0 = F_mp2(x, *args)
        H = mp.matrix(m, m)
        for i in range(m):
            xp = list(x); xm = list(x); xp[i] += hh; xm[i] -= hh
            H[i, i] = (F_mp2(xp, *args) - 2 * f0 + F_mp2(xm, *args)) / hh ** 2
            for j in range(i + 1, m):
                v = []
                for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    xx = list(x); xx[i] += si * hh; xx[j] += sj * hh
                    v.append(F_mp2(xx, *args))
                H[i, j] = H[j, i] = (v[0] - v[1] - v[2] + v[3]) / (4 * hh * hh)
    ev = mp.eigsy(H)[0]
    lmin = min(ev[i] for i in range(m))
    mp.mp.dps = 80
    gv = mp.matrix([mp.mpf(gi) for gi in g])
    delta = mp.lu_solve(H, gv)
    dmax = max(abs(delta[i]) for i in range(m))
    gmax = max(abs(gi) for gi in g)
    diffs = [x[i + 1] - x[i] for i in range(m - 1)]
    mind = min([abs(d) for d in diffs]) if diffs else None
    dome = is_dome(diffs)
    # robust: all signs stable under perturbations of size 1e6*dmax + 1e-35
    pert = dmax * 10 ** 6 + mp.mpf('1e-35')
    sign_robust = all(abs(d) > 2 * pert for d in diffs)
    tn = mp.fsum(x)
    out = dict(n=row['n'], wW=row['wW'], wI=row['wI'], wO=row['wO'], T=row['T'],
               gmax=float(gmax), newton_step=float(dmax), lmin=float(lmin),
               Fdiff=float(Fdiff), xmin=float(min(x)), min_abs_diff=float(mind) if mind is not None else None,
               dome=dome, sign_robust=sign_robust, their_verdict=row['verdict'],
               tn_minus_T=(float(tn - mp.mpf(row['T'])) if row['T'] is not None else None),
               their_tnltT=row.get('t_n_lt_T'), sec=round(time.time() - t0, 1))
    if 'signs' in row:
        mine = ''.join('+' if d > 0 else '-' for d in diffs)
        out['signs_match'] = (mine == row['signs'])
    return out

if __name__ == '__main__':
    outp = sys.argv[1]
    rows = []
    for f in sys.argv[2:]:
        rows += [json.loads(l) for l in open(f)]
    rows.sort(key=lambda r: -r['n'])
    with Pool(2) as pool, open(outp, 'w') as fo:
        for r in pool.imap_unordered(check, rows):
            fo.write(json.dumps(r) + '\n'); fo.flush()
    print('checked', len(rows))

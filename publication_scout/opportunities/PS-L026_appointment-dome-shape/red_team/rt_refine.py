"""High-precision Newton refinement (mpmath, rt_eval.F_mp2) of float hunt optima showing a float-level valley.
Gradient: central FD dps 80, h=1e-25; Hessian: central FD dps 40, h=1e-10. Iterate until Newton step < 1e-35,
then report the sign pattern of the differences and whether any valley is certified-robust (|d| >> step)."""
import json, sys
import mpmath as mp
from multiprocessing import Pool
from rt_eval import F_mp2, is_dome

def refine(r):
    args = (r['wW'], r['wI'], r['wO'] or 0, r['T'])
    mp.mp.dps = 80
    x = [mp.mpf(v) for v in r['x']]; m = len(x)
    for it in range(8):
        mp.mp.dps = 80; h = mp.mpf('1e-25')
        g = []
        for i in range(m):
            xp = list(x); xm = list(x); xp[i] += h; xm[i] -= h
            g.append((F_mp2(xp, *args) - F_mp2(xm, *args)) / (2 * h))
        mp.mp.dps = 40; hh = mp.mpf('1e-10'); f0 = F_mp2(x, *args)
        H = mp.matrix(m, m)
        for i in range(m):
            xp = list(x); xm = list(x); xp[i] += hh; xm[i] -= hh
            H[i, i] = (F_mp2(xp, *args) - 2 * f0 + F_mp2(xm, *args)) / hh ** 2
            for j in range(i + 1, m):
                v = []
                for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    xx = list(x); xx[i] += si * hh; xx[j] += sj * hh; v.append(F_mp2(xx, *args))
                H[i, j] = H[j, i] = (v[0] - v[1] - v[2] + v[3]) / (4 * hh * hh)
        mp.mp.dps = 80
        d = mp.lu_solve(H, mp.matrix(g))
        x = [x[i] - d[i] for i in range(m)]
        step = max(abs(d[i]) for i in range(m))
        if step < mp.mpf('1e-35') and it >= 2:
            break
    lmin = min(mp.eigsy(H)[0])
    diffs = [x[i + 1] - x[i] for i in range(m - 1)]
    return dict(tag=r['tag'], n=r['n'], wW=r['wW'], wI=r['wI'], last_step=float(step), lmin=float(lmin),
                float_valley_depth=r['valley_depth'], dome=is_dome(diffs),
                min_abs_diff=float(min(abs(t) for t in diffs)),
                signs=''.join('+' if t > 0 else ('-' if t < 0 else '0') for t in diffs),
                x=[mp.nstr(v, 35) for v in x])

if __name__ == '__main__':
    R = [json.loads(l) for l in open('rt_hunt.jsonl')]
    sel = [r for r in R if r['valley_depth'] > 0]
    sel += sorted([r for r in R if r['tag'] == 'V1_extreme_omega' and r['valley_depth'] == 0 and r['n'] == 15], key=lambda r: r['wI'])[:2]
    with Pool(2) as p, open('rt_refine.jsonl', 'w') as fo:
        for o in p.imap_unordered(refine, sel):
            fo.write(json.dumps(o) + '\n'); fo.flush()
            print(o['n'], o['wI'], o['dome'], o['signs'], 'min|d|=%.3g step=%.1e lmin=%.3g' % (o['min_abs_diff'], o['last_step'], o['lmin']), flush=True)
    print('refined', len(sel))

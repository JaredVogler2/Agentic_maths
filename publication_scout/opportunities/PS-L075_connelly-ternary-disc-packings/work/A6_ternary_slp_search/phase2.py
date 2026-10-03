"""A6 phase 2: ternary flip-and-flow from optimised cells (supercell + jitter + size flips), and N=6 ternary random starts.
usage: phase2.py SHARD NSHARDS OUTFILE. Deterministic seeds recorded per run. Reads sweep_*.jsonl."""
import json, sys, time, itertools, glob
import numpy as np
from slp import optimise
shard, nsh, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
TARGETS = [67, 87, 90, 82, 127, 148, 157, 114, 85, 102, 134, 57]
sw = {}
for fn in glob.glob('sweep_*.jsonl'):
    for l in open(fn):
        d = json.loads(l); sw[d['case']] = d
def supercell(B, F, comp_radii, m1, m2):
    B = np.array(B); F = np.array(F); Bs = B @ np.diag([m1, m2]); Fs = []; Rs = []
    for a in range(m1):
        for b in range(m2):
            for f, r in zip(F, comp_radii):
                Fs.append([(f[0] + a) / m1, (f[1] + b) / m2]); Rs.append(r)
    return Bs, np.array(Fs), Rs
for idx, case in enumerate(TARGETS):
    if idx % nsh != shard or case not in sw: continue
    d = sw[case]; r, s, dT = d['r'], d['s'], d['deltaT']; sizes = [1.0, r, s]
    t0 = time.time(); best = (0, None); nr = 0
    # seeds: best overall + best ternary + δ_T-like configs from sweep top list (we stored cfg only for best/best_ternary)
    seeds = [d['best'], d['best_ternary']]
    rng = np.random.default_rng(case)
    for sd in seeds:
        c = sd['comp']; R0 = [1.0] * c[0] + [r] * c[1] + [s] * c[2]
        for (m1, m2) in [(2, 1), (1, 2), (2, 2)]:
            Bs, Fs, Rs = supercell(sd['cfg']['B'], sd['cfg']['F'], R0, m1, m2)
            if len(Rs) > 14: continue
            for trial in range(6):
                Rt = list(Rs); 
                k = rng.integers(len(Rt)); Rt[k] = sizes[rng.integers(3)]          # size flip of one disc
                if trial % 2: k2 = rng.integers(len(Rt)); Rt[k2] = sizes[rng.integers(3)]
                if len(set(Rt)) < 3 and trial < 4:                                    # force all three sizes
                    Rt[rng.integers(len(Rt))] = [x for x in sizes if x not in Rt][0]
                F2 = Fs + rng.normal(0, 0.03, Fs.shape); B2 = Bs * 1.08
                seed = int(case * 10000 + nr)
                dd, B, F, it = optimise(Rt, seed, init=(B2, F2)); nr += 1
                if dd > best[0]: best = (dd, dict(kind='flip', R=Rt, B=B.tolist(), F=F.tolist(), seed=seed))
    # N=6 ternary random starts
    for c in [c for c in itertools.product(range(1, 5), repeat=3) if sum(c) == 6]:
        R0 = [1.0] * c[0] + [r] * c[1] + [s] * c[2]
        for st in range(8):
            dd, B, F, it = optimise(R0, 6000 + st); nr += 1
            if dd > best[0]: best = (dd, dict(kind='rand6', R=R0, B=B.tolist(), F=F.tolist(), seed=6000 + st))
    rec = dict(case=case, deltaT=dT, sweep_best=d['best']['dens'], phase2_best=best[0], margin=best[0] - dT,
               flag=bool(best[0] > dT + 1e-7), runs=nr, cfg=best[1], sec=round(time.time() - t0, 1))
    with open(out, 'a') as f: f.write(json.dumps(rec) + '\n')
    print(case, 'phase2 margin %.3e (sweep %.3e) kind %s runs %d %.0fs' % (rec['margin'], d['margin'], best[1]['kind'], nr, rec['sec']), flush=True)

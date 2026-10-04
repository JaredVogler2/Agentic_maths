#!/usr/bin/env python3
"""Red-team soundness test: random small PESP instances (4-5 events, parallel arcs allowed),
brute-force optimum over all potentials (numpy), random simple closed walks with random flips
and random nonnegative multipliers, LB from rt_verify.certcheck must be <= OPT.
Also tries a 'max over many random y' to push the bound to the edge."""
import os, sys, json, random, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import rt_verify as V

T = 60
rng = random.Random(20261003)

def brute(n, arcs):
    grids = np.meshgrid(*([np.arange(T)] * (n - 1)), indexing='ij')
    pot = [np.zeros_like(grids[0])] + list(grids)
    tot = np.zeros_like(grids[0], dtype=np.int64)
    feas = np.ones_like(grids[0], dtype=bool)
    for (O, H, l, u, w) in arcs:
        s = (pot[H - 1] - pot[O - 1] - l) % T
        feas &= s <= (u - l)
        tot += w * s
    if not feas.any():
        return None
    return int(tot[feas].min())

def random_cycle(n, arcs):
    # random closed walk without repeated arcs, built by DFS from a random start
    m = len(arcs)
    for _ in range(200):
        start = rng.randint(1, n)
        cur = start; used = set(); walk = []
        for step in range(rng.randint(1, 6)):
            opts = []
            for i, (O, H, *_r) in enumerate(arcs):
                if i in used: continue
                if O == cur: opts.append((i, 1, H))
                if H == cur: opts.append((i, -1, O))
            if not opts: break
            i, sg, nxt = rng.choice(opts)
            used.add(i); walk.append((i + 1, sg)); cur = nxt
            if cur == start and rng.random() < 0.6:
                return walk
        if walk and cur == start:
            return walk
    return None

def main(ntrials=150):
    worst = 0; checked = 0; viol = 0; tight = 0
    with tempfile.TemporaryDirectory() as d:
        for t in range(ntrials):
            n = rng.choice([3, 4, 4, 5]) if t % 3 else 4
            if n == 5 and t % 6: n = 4
            m = rng.randint(n, n + 4)
            arcs = []
            for _ in range(m):
                O, H = rng.sample(range(1, n + 1), 2)
                l = rng.randint(0, 70)
                span = rng.choice([0, 1, 3, 10, 30, 58, 59, 70])
                arcs.append((O, H, l, l + span, rng.randint(0, 9)))
            opt = brute(n, arcs)
            if opt is None: continue
            inst = os.path.join(d, 'i.txt')
            with open(inst, 'w') as f:
                for i, a in enumerate(arcs):
                    f.write('%d; %d; %d; %d; %d; %d\n' % ((i + 1,) + a))
            best = -1
            for rep in range(30):
                cuts = []
                for _ in range(rng.randint(1, 5)):
                    c = random_cycle(n, arcs)
                    if c is None: continue
                    cyc = [[a, sg, rng.randint(0, 1) if rep % 2 else 0] for a, sg in c]
                    # r != 0 required: compute and skip zero residues
                    P = sum((arcs[a-1][2] if fl == 0 else -arcs[a-1][3]) * (sg if fl == 0 else -sg) for a, sg, fl in cyc)
                    if (-P) % T == 0: continue
                    cuts.append({'cycle': cyc, 'y': rng.choice([0.0, 0.01, 0.1, 0.5, 1.0, 3.7]) * rng.random()})
                if not cuts: continue
                cf = os.path.join(d, 'c.json')
                json.dump({'cuts': cuts}, open(cf, 'w'))
                import io, contextlib
                with contextlib.redirect_stdout(io.StringIO()):
                    lb = V.certcheck(inst, cf)
                checked += 1
                best = max(best, lb)
                if lb > opt:
                    viol += 1
                    print('VIOLATION', arcs, cuts, lb, opt)
            if best == opt and opt > 0: tight += 1
    print('certificates checked', checked, 'violations', viol, 'instances where some cert hit OPT>0', tight)

if __name__ == '__main__':
    main()

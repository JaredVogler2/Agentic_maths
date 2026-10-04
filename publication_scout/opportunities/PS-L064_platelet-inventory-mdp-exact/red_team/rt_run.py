"""Red-team driver: m=3 and m=5 settings, own simulator replica of S2 ExpCost (seeds 5/6), negative controls.
Writes rt_results_m{m}.jsonl. Does not import research code; only reads published data from the S2 repo ($REPO)."""
import sys, json, time
import numpy as np
import rt_solver as R

if __name__ == '__main__':
    REPO = sys.argv[1]; m = int(sys.argv[2])
else:
    m = 3
C = [[10, 1, 20, 5], [10, 1, 20, 20], [10, 1, 20, 80], [100, 1, 20, 5], [100, 1, 20, 20], [100, 1, 20, 80]]
if m == 3:
    L = [[1, 0.5, -0.4, -0.8], [1, 0.5, -0.2, -0.1], [1, 0.5, -0.1, -0.05], [1, 0.5, 0.0, 0.0], [1, 0.5, 0.2, 0.4], [1, 0.5, 0.4, 0.8]]
else:
    L = [[1.9, 3.1, 3.1, 2.5, -0.1, -0.2, -0.3, -0.4], [1.9, 3.1, 3.1, 2.5, -0.05, -0.1, -0.15, -0.2],
         [1.9, 3.1, 3.1, 2.5, -0.03, -0.06, -0.08, -0.09], [1.9, 3.1, 3.1, 2.5, -0.03, -0.06, -0.03, -0.09],
         [1.9, 3.1, 3.1, 2.5, 0.0, 0.0, 0.0, 0.0], [1.6, 2.6, 2.8, 1.6, 0.0, 0.0, 0.0, 0.0]]


def rv_mult(n, p, U):  # same inverse-cdf scheme as S2 RV_Multinomial (own code)
    X = np.zeros(len(p), dtype=int); cp = np.cumsum(p)
    for i in range(n):
        j = int(np.searchsorted(cp, U[i], side='left'))
        if j < len(p):
            X[j] += 1
    return X


def simulate(M, pols, plogit, cs, reps=1000, T=100):
    """S2 ExpCost protocol: rng seed 5 demand (NB, cap 20) then seed 6 U(reps,100,20)."""
    m = M['m']; c0 = np.array(plogit[:m - 1]); c1 = np.array(plogit[m - 1:])
    rng6 = np.random.RandomState(seed=5); rng7 = np.random.RandomState(seed=6)
    U = rng7.random((reps, 100, 20)); out = []
    for rep in range(reps):
        dem = [min(rng6.negative_binomial(R.SIZE[t % 7], R.SIZE[t % 7] / (R.SIZE[t % 7] + R.MEANS[t % 7])), 20) for t in range(T)]
        x = [0] * (m - 1); cost = 0.0
        for t in range(T):
            d = t % 7; z = int(pols[d][M['xidx'][tuple(x)]])
            e = np.exp(c0 + c1 * z); P = list(e / (1 + e.sum())); P.insert(0, 1 - sum(P))
            y = rv_mult(z, P, U[rep][t])
            s = [x[m - 2 - k] + y[k] for k in range(m - 1)] + [y[m - 1]]   # life 1..m
            D = dem[t]; tot = sum(s)
            cost += 0.95 ** t * (cs[0] * (z > 0) + cs[1] * max(tot - D, 0) + cs[2] * max(D - tot, 0) + cs[3] * max(s[0] - D, 0))
            rem = list(s); need = D
            for k in range(m):
                tk = min(rem[k], need); rem[k] -= tk; need -= tk
            x = [rem[k] for k in range(m - 1, 0, -1)]
        out.append(cost)
    return float(np.mean(out)), float(1.96 * np.std(out, ddof=1) / np.sqrt(reps))


def myopic_policy(M):
    Vz = np.zeros((7, M['nX']))
    pols = []
    for d in range(7):
        W = (M['pmf'][d][None, :] * M['cst']).sum(1)
        q = R.Q_all(M, W); v, pol, pid = R.greedy(M, q); pols.append(pol)
    return pols


def jacobi_replica(M, tol=0.1):
    V = np.zeros((7, M['nX']))
    while True:
        newV, _, _ = R.bellman(M, V)
        if np.abs(newV - V).max() < tol:
            return newV
        V = newV


if __name__ == '__main__':
    out = open(f'rt_results_m{m}.jsonl', 'a')
    SAMPLE = [(0, 0), (2, 0), (2, 5), (1, 4), (3, 1), (5, 0), (4, 5), (5, 4)] if m == 5 else [(i, j) for i in range(6) for j in range(6)]
    for ci, li in SAMPLE:
            cs, pl = C[ci], L[li]
            t0 = time.time()
            r, M, V, pols = R.solve(m, cs[0], cs[3], pl)
            rec = dict(cost=cs, logit=pl, V00=r['V00'], cert=r['cert_halfwidth'], pi_hist=r['pi_hist'], nstates=r['nstates'])
            x0 = M['xidx'][tuple([0] * (m - 1))]
            if m == 3:
                rec['jacobi_tol01'] = float(jacobi_replica(M)[0, x0])
            mp = myopic_policy(M)
            rec['myopic_sim'] = simulate(M, mp, pl, cs)
            rec['opt_sim'] = simulate(M, pols, pl, cs)
            rec['secs'] = time.time() - t0
            out.write(json.dumps(rec) + '\n'); out.flush()
            print(json.dumps({k: rec[k] for k in ['cost', 'logit', 'V00', 'cert', 'myopic_sim', 'secs']}), flush=True)

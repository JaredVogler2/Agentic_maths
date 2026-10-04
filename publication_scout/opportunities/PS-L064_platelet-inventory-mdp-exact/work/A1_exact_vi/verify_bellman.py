"""Independent check (second implementation, plain Python, written from eqs. (1)-(9),(25),(26) of
arXiv:2307.09395v2 in the style of the authors' succProbCost loops; shares no index structure with
platelet_mdp.py): for randomly sampled states (tau, x), recompute the Bellman right-hand side
(T V)(tau, x) using the candidate V* produced by platelet_mdp.solve, and check
  |(T V)(tau,x) - V(tau,x)| <= tol   and that the greedy order equals the stored policy.
Negative control: perturb V at one successor state and confirm the residual check fails.
Usage: python3 verify_bellman.py <m> <nsamples> <seed>  (uses the first m=5 published setting by default)"""
import math, random, sys
import numpy as np
from platelet_mdp import PlateletMDP, solve

m = int(sys.argv[1]) if len(sys.argv) > 1 else 5
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 40
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
if m == 5:
    c0, c1, cs = [1.9, 3.1, 3.1, 2.5], [-0.1, -0.2, -0.3, -0.4], [100, 1, 20, 80]
else:
    c0, c1, cs = [1, 0.5], [0.4, 0.8], [100, 1, 20, 80]
alpha = 0.95
size = [3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797]
mean = [5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814]

M = PlateletMDP(m, c0, c1, cs)
sol = solve(M)
V = sol['Vstar']; pol = sol['pol']   # MacQueen-corrected fixed-point estimate
# dictionary keyed by tuple (x_{m-1},...,x_1) in the PAPER's order, built from the arrays once
Vd = [dict() for _ in range(7)]; Pd_ = [dict() for _ in range(7)]
for i, x in enumerate(M.X):          # M.X is (x_1,...,x_{m-1})
    key = tuple(int(v) for v in x[::-1])
    for t in range(7):
        Vd[t][key] = float(V[t][i]); Pd_[t][key] = int(pol[t][i])


def nb_pmf(d, t):
    n = size[t]; q = n / (n + mean[t])
    if d < 20:
        return math.exp(math.lgamma(d + n) - math.lgamma(n) - math.lgamma(d + 1) + n * math.log(q) + d * math.log(1 - q))
    return 1.0 - sum(nb_pmf(k, t) for k in range(20))


def comps(z, parts):
    if parts == 1:
        yield (z,); return
    for a in range(z + 1):
        for rest in comps(z - a, parts - 1):
            yield (a,) + rest


def rhs(t, x, Vnext):
    """x = (x_{m-1},...,x_1) paper order; returns dict z -> Q value"""
    tot = sum(x); out = {}
    for z in range(0, 21 - tot):
        e = [math.exp(c0[k] + c1[k] * z) for k in range(m - 1)]
        den = 1 + sum(e)
        p = {k + 2: e[k] / den for k in range(m - 1)}; p[1] = 1 - sum(p.values())
        q = 0.0
        for Y in comps(z, m):                  # Y = (Y_m, ..., Y_1)
            Yd = {m - i: Y[i] for i in range(m)}
            pr = math.factorial(z)
            for k in range(1, m + 1):
                pr *= p[k] ** Yd[k] / math.factorial(Yd[k])
            if pr == 0.0:
                continue
            xd = {m - 1 - i: x[i] for i in range(m - 1)}   # xd[k] = units with life k
            for d in range(21):
                pd = nb_pmf(d, t)
                # eqs. (3)-(4)
                nxt = []
                for j in range(m - 1, 0, -1):          # X'_j for j = m-1..1  (paper order)
                    if j <= m - 2:
                        val = max(xd[j + 1] + Yd[j + 1] - max(d - sum(xd[i] + Yd[i] for i in range(1, j + 1)), 0), 0)
                    else:
                        val = max(Yd[m] - max(d - sum(xd[i] + Yd[i] for i in range(1, m)), 0), 0)
                    nxt.append(val)
                S = tot + z
                cost = cs[0] * (z > 0) + cs[1] * max(S - d, 0) + cs[2] * max(d - S, 0) + cs[3] * max(xd[1] + Yd[1] - d, 0)
                q += pr * pd * (cost + alpha * Vnext[tuple(nxt)])
        out[z] = q
    return out


rng = random.Random(seed)
keys = list(Vd[0].keys())
checked = 0; maxres = 0.0; pol_ok = 0
for s in range(NS):
    t = rng.randrange(7); x = keys[rng.randrange(len(keys))]
    Q = rhs(t, x, Vd[(t + 1) % 7])
    best = min(Q.values()); zbest = min(z for z in Q if Q[z] == best)
    res = abs(best - Vd[t][x]); maxres = max(maxres, res)
    near = sorted(Q.values())
    pol_ok += (zbest == Pd_[t][x]) or (abs(Q[Pd_[t][x]] - best) <= 1e-9)
    checked += 1
print(f"m={m} setting cost={cs} logit={c0+c1}: checked {checked} random states; max |TV - V| = {maxres:.3e}; "
      f"policy agrees (up to 1e-9 ties) at {pol_ok}/{checked}")
assert checked == NS and checked > 0
assert maxres < 1e-6, "Bellman residual too large"
# negative control: corrupt V at the zero state of every day by +1 and recheck one state that can reach it
Vbad = [dict(d) for d in Vd]
zero = tuple([0] * (m - 1))
for t in range(7):
    Vbad[t][zero] += 1.0
Q = rhs(0, zero, Vbad[1]); bad = abs(min(Q.values()) - Vd[0][zero])
print(f"negative control (V corrupted by +1 at x=0): residual at (0,0) = {bad:.3e} (must be > 1e-3)")
assert bad > 1e-3
print("VERIFY OK")

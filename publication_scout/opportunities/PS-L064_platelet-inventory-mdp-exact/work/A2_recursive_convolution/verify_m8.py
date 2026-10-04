"""Independent Bellman-residual spot check of the A2 m = 8 solution (exogenous setting [10,1,20,5]) with the plain-Python
right-hand side of ../A1_exact_vi/verify_bellman.py logic (re-coded here for m = 8), at random states with total stock
>= 14 (so that z <= 6 and the multinomial enumeration stays small). Prints how many states were checked."""
import math, random, sys
import numpy as np
from platelet_rec import PlateletRec, solve, ALPHA
m = 8; c0 = [0.8, 1.4, 1.9, 2.3, 1.7, 1.2, 0.8]; c1 = [0.0] * 7; cs = [10, 1, 20, 5]
size = [3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797]
mean = [5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814]
M = PlateletRec(m, c0, c1, cs); s = solve(M, tol=1e-8)
beta = ALPHA ** 7; diff = s['diff']; shift = 0.5 * (diff.min() + diff.max()) / (1 - beta)
Vst = [s['Vs'][t] + ALPHA ** (7 - t) * shift for t in range(7)]
idx = {tuple(int(v) for v in x): i for i, x in enumerate(M.X)}       # x oldest first (x_1..x_7)
def nb(d, t):
    n = size[t]; q = n / (n + mean[t])
    if d < 20: return math.exp(math.lgamma(d + n) - math.lgamma(n) - math.lgamma(d + 1) + n * math.log(q) + d * math.log(1 - q))
    return 1.0 - sum(nb(k, t) for k in range(20))
def comps(z, parts):
    if parts == 1: yield (z,); return
    for a in range(z + 1):
        for r in comps(z - a, parts - 1): yield (a,) + r
def rhs(t, x):                       # x oldest first
    tot = sum(x); out = {}
    for z in range(0, 21 - tot):
        e = [math.exp(c0[k] + c1[k] * z) for k in range(m - 1)]; den = 1 + sum(e)
        p = [1 - sum(v / den for v in e)] + [v / den for v in e]       # p[k] = P(life k+1)
        q = 0.0
        for Y in comps(z, m):        # Y[k] = units with life k+1
            pr = math.factorial(z)
            for k in range(m): pr *= p[k] ** Y[k] / math.factorial(Y[k])
            u = [x[k] + Y[k] for k in range(m - 1)] + [Y[m - 1]]
            for d in range(21):
                rem = list(u); dd = d
                for k in range(m):
                    tk = min(rem[k], dd); rem[k] -= tk; dd -= tk
                S = sum(u)
                c = cs[0] * (z > 0) + cs[1] * max(S - d, 0) + cs[2] * max(d - S, 0) + cs[3] * rem[0]
                q += pr * nb(d, t) * (c + ALPHA * Vst[(t + 1) % 7][idx[tuple(rem[1:])]])
        out[z] = q
    return out
rng = random.Random(3); cand = [x for x in idx if sum(x) >= 14]
n = 0; mx = 0.0; agree = 0
for _ in range(15):
    t = rng.randrange(7); x = cand[rng.randrange(len(cand))]
    Q = rhs(t, x); best = min(Q.values()); i = idx[x]
    mx = max(mx, abs(best - Vst[t][i])); agree += abs(Q[int(s['pol'][t][i])] - best) <= 1e-9; n += 1
print(f'm=8 exogenous [10,1,20,5]: checked {n} random states (total stock >= 14): max |TV - V| = {mx:.3e}; greedy agrees {agree}/{n}; V*(0,0) in [{s["lo0"][0]:.9f}, {s["hi0"][0]:.9f}]')
assert n == 15 and mx < 1e-6
print('VERIFY OK')

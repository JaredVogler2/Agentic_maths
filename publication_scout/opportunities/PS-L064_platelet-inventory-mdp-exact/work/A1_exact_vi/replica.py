"""Replicas of the authors' numerical procedures (github.com/INFORMSJoC/2023.0245, commit b9c4b01),
used to explain discrepancies between exact values and published numbers.

jacobi_vi_authors: the authors' 'Value Iteration.py' loop (Jacobi sweep over the week, zero start,
  stop when max |V - newV| < 0.1, return the *previous* iterate V and the policy greedy w.r.t. it).
sim_authors: the authors' ExpCost(): 1000 replications x 100 periods, RandomState(5) demand
  (negative_binomial, capped at 20), RandomState(6) uniforms (1000,100,20), inversion multinomial
  RV_Multinomial, start (tau=0, x=0), discounted by alpha^t.
"""
import numpy as np
from platelet_mdp import ALPHA, NB_SIZE, NB_MEAN, shelf_probs


def jacobi_vi_authors(mdp, tol=0.1):
    V = [np.zeros(mdp.nx) for _ in range(7)]
    while True:
        newV = [mdp.bellman(tau, V[(tau + 1) % 7])[0] for tau in range(7)]
        if max(np.abs(V[t] - newV[t]).max() for t in range(7)) < tol:
            break
        V = newV
    pols = [mdp.bellman(tau, V[(tau + 1) % 7])[1] for tau in range(7)]
    return V, pols


def rv_multinomial(n, p, U):
    X = np.zeros(len(p), dtype=int)
    cp = np.cumsum(p)
    for i in range(n):
        for j in range(len(p)):
            if U[i] <= sum(p[k] for k in range(j + 1)):   # same summation order as the authors
                X[j] += 1
                break
    return X


def sim_authors(mdp, pols, replication=1000, T=100):
    m = mdp.m
    size = NB_SIZE
    prob = [NB_SIZE[i] / (NB_SIZE[i] + NB_MEAN[i]) for i in range(7)]
    rng6 = np.random.RandomState(seed=5)
    rng7 = np.random.RandomState(seed=6)
    U = rng7.random((replication, T, 20))
    B = 21
    lookup = {int(c): i for i, c in enumerate(mdp.xcode)}
    kappa, h, l, theta = mdp.kappa, mdp.h, mdp.l, mdp.theta
    res = []
    for rep in range(replication):
        demand = []
        for t in range(T):
            dem = rng6.negative_binomial(size[t % 7], prob[t % 7])
            demand.append(min(dem, 20))
        x = [0] * (m - 1)          # (x_1,...,x_{m-1}) oldest first
        cost = 0.0
        for t in range(T):
            day = t % 7
            code = sum(x[k] * B ** k for k in range(m - 1))
            z = int(pols[day][lookup[code]])
            # authors' P: [p1, p2, ..., pm] computed as in their code
            P = []
            for i in range(m):
                if i < m - 1:
                    P.append(np.exp(mdp.c0[i] + mdp.c1[i] * z) / (1 + sum(np.exp(mdp.c0[j] + mdp.c1[j] * z) for j in range(m - 1))))
                else:
                    P.insert(0, 1 - sum(P))
            y = rv_multinomial(z, P, U[rep][t])      # y[k] = units with life k+1
            u = [x[k] + y[k] for k in range(m - 1)] + [y[m - 1]]
            S = sum(u); d = demand[t]
            c = kappa * (z > 0) + h * max(S - d, 0) + l * max(d - S, 0) + theta * max(u[0] - d, 0)
            cost += ALPHA ** t * c
            rem = d
            for k in range(m):
                tk = min(u[k], rem); u[k] -= tk; rem -= tk
            x = u[1:]
        res.append(cost)
    res = np.array(res)
    return res.mean(), 1.96 * res.std(ddof=1) / np.sqrt(len(res))

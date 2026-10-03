#!/usr/bin/env python3
"""A2: floating-point search for violations of the Kim-Kim conjecture in its local form.

KK holds iff dE[N]/dx_m >= 0 for every m on the box x <= 0 (x_m = log(g_{m+1}/g_m)), for every lam > 0 and
mu_1 >= ... >= mu_M with rho < 1 (see ../A0_reformulation.md).  We sample (lam, mu, g) from several samplers,
compute the gradient with the adjoint formula (../A1_exact_fmi/fmi.py, validated against exact finite differences),
and record the most negative normalised partial derivative  q = min_m dE[N]/dx_m / E[N].

A float hint (q < -1e-9) is NOT a result; it is handed to refine_exact.py for mpmath refinement and exact
certification.

Variant V2 (unordered weights) is searched with --unordered: then g is unconstrained but the KK order is unchanged.

Usage: python3 search_float.py M seconds seed [--unordered]       (checkpoints to search_M<M>_<seed>[_u].json)
"""
import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "A1_exact_fmi"))
from fmi import EN_and_grad_float  # noqa: E402


def sample(rng, M, mode, unordered):
    # service rates (mu_1 = 1 normalisation, non-increasing)
    if mode == "near_equal":
        eps = 10 ** rng.uniform(-4, -0.5)
        mu = np.sort(1 - eps * rng.random(M))[::-1]
    elif mode == "two_clusters":
        cut = rng.integers(1, M)
        gap = 10 ** rng.uniform(-3, 0)
        mu = np.r_[1 - 1e-3 * rng.random(cut), (1 - gap) * (1 - 1e-3 * rng.random(M - cut))]
        mu = np.sort(np.maximum(mu, 1e-4))[::-1]
    else:
        mu = np.sort(10 ** rng.uniform(-3, 0, M))[::-1]
        mu = mu / mu[0]
    # loads: Dirichlet split times total rho
    rho = 1 - 10 ** rng.uniform(-4, 0) if rng.random() < 0.6 else rng.uniform(0.01, 0.99)
    shares = rng.dirichlet(np.full(M, rng.choice([0.2, 1.0, 5.0])))
    lam = np.maximum(shares * rho * mu, 1e-12)
    # weights
    if unordered:
        g = 10 ** rng.uniform(-4, 4, M)
    else:
        r = np.where(rng.random(M - 1) < 0.3, 1.0, 10 ** rng.uniform(-5, 0, M - 1))
        g = np.r_[1.0, np.cumprod(r)]
    return lam, mu, g


def evaluate(lam, mu, g):
    EN, T, grad = EN_and_grad_float(lam, mu, g)
    q = grad / EN
    return EN, grad, q


def main():
    M = int(sys.argv[1]); seconds = float(sys.argv[2]); seed = int(sys.argv[3])
    unordered = "--unordered" in sys.argv
    rng = np.random.default_rng(seed)
    out = os.path.join(HERE, f"search_M{M}_{seed}{'_u' if unordered else ''}.json")
    modes = ["generic", "near_equal", "two_clusters"]
    best = {m: None for m in modes}
    counts = {m: 0 for m in modes}
    hints = []
    t0 = time.time(); last = t0
    while time.time() - t0 < seconds:
        mode = modes[counts["generic"] % 3 if False else int(rng.integers(0, 3))]
        lam, mu, g = sample(rng, M, mode, unordered)
        try:
            EN, grad, q = evaluate(lam, mu, g)
        except np.linalg.LinAlgError:
            continue
        counts[mode] += 1
        qmin = float(q.min())
        if best[mode] is None or qmin < best[mode]["qmin"]:
            best[mode] = dict(qmin=qmin, argm=int(q.argmin()) + 1, lam=lam.tolist(), mu=mu.tolist(), g=g.tolist(),
                              EN=EN, grad=grad.tolist())
        if qmin < -1e-9 and len(hints) < 2000:
            hints.append(dict(qmin=qmin, argm=int(q.argmin()) + 1, mode=mode, lam=lam.tolist(), mu=mu.tolist(),
                              g=g.tolist()))
        if time.time() - last > 60:
            last = time.time()
            json.dump(dict(M=M, seed=seed, unordered=unordered, counts=counts, best=best, n_hints=len(hints),
                           hints=sorted(hints, key=lambda h: h["qmin"])[:200]), open(out, "w"), indent=1)
    json.dump(dict(M=M, seed=seed, unordered=unordered, counts=counts, best=best, n_hints=len(hints),
                   hints=sorted(hints, key=lambda h: h["qmin"])[:200]), open(out, "w"), indent=1)
    total = sum(counts.values())
    print(f"M={M} seed={seed} unordered={unordered}: {total} samples evaluated "
          f"({', '.join(f'{k}={v}' for k, v in counts.items())}); float hints q<-1e-9: {len(hints)}")
    for mname, b in best.items():
        if b:
            print(f"  {mname:13s} min q = {b['qmin']:.3e} (m={b['argm']})")
    assert total > 0


if __name__ == "__main__":
    main()

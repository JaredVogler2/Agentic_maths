#!/usr/bin/env python3
"""PS-L059: local identifiability of the ORIGINAL A. thaliana model (symbolic Hill exponent a) from the rational lift
(w = x6^a, G = g1^a) by the chain rule J_orig = J_lift * dPhi, Phi(theta, g1, x0) = (theta, G = g1^a, x0, w0 = x6(0)^a).
dPhi needs ln(g1) and ln(x6(0)); for a generic real point, (a, g1, x6(0), g1^a, x6(0)^a, ln g1, ln x6(0)) satisfy no
polynomial relation beyond those used, so the generic rank equals the rank with these quantities replaced by
independent random residues mod p (assumption stated in FINDING; exact modular arithmetic otherwise).
Also: rank(J_orig) <= rank(J_lift) always."""
import sys, random, numpy as np
sys.path.insert(0, '.')
from local_id_modp import run, rank_mod, PRIMES
for seed, P in zip([1, 2, 3], PRIMES):
    J, unk, env, X = run('../models/Arabidopsis_transformed.jl', 0, seed, P, return_J=True)
    rng = random.Random(1000 + seed)
    a = int(env['a'].v[0]); G = int(env['G'].v[0]); w0 = int(X['w'].v[0]); x60 = int(X['x6'].v[0])
    g1 = rng.randrange(1, P); lg1 = rng.randrange(1, P); lx6 = rng.randrange(1, P)
    idx = {u: i for i, u in enumerate(unk)}
    cols, names = [], []
    for u in unk:
        if u in ('w(0)',):
            continue
        c = J[:, idx[u]].copy()
        if u == 'G':
            c = J[:, idx['G']] * (a * G % P * pow(g1, P - 2, P) % P) % P; u = 'g1'
        elif u == 'a':
            c = (c + J[:, idx['G']] * (G * lg1 % P) + J[:, idx['w(0)']] * (w0 * lx6 % P)) % P
        elif u == 'x6(0)':
            c = (c + J[:, idx['w(0)']] * (a * w0 % P * pow(x60, P - 2, P) % P)) % P
        cols.append(c); names.append(u)
    Jo = np.stack(cols, axis=1) % P
    r = rank_mod(Jo, P)
    non = []
    for i, u in enumerate(names):
        e = np.zeros((1, Jo.shape[1]), dtype=np.int64); e[0, i] = 1
        if rank_mod(np.vstack([Jo, e]), P) != r:
            non.append(u)
    print('seed %d p %d: lifted rank %d/%d; original unknowns %d, rank %d; locally NON-identifiable: %s' % (
        seed, P, rank_mod(J, P), J.shape[1], Jo.shape[1], r, non))
print('objects checked: %d unknowns x 3 runs' % len(names))

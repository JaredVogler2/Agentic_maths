"""Floating check of the full matrix in TUBES.md, using NumPy 2.3.5.

From 11-crystal-grid, run OPENBLAS_NUM_THREADS=1 python3 scripts/ewald2.py
The optional first argument selects the JSON file (default results/tubes.json).
The only shared input is the candidate weight file. The check recomputes
the 33 corrections using direct Ewald derivatives. Sampling does not certify
the intervals between frequencies.
"""
from itertools import combinations_with_replacement, product
import json
from math import erfc, pi, sqrt
import sys

import numpy as np


def cube(m):
    return np.array(list(product(range(-m, m+1), repeat=3)))


def cosine(q, x, derivative):
    # Differentiate with respect to the third angle on the selected rows.
    phase = q @ x.T
    out = np.cos(phase)
    out[derivative] = -np.sin(phase[derivative]) * x[:, 2]
    return out


def symbol(q, derivative):
    h, K, beta = .975, 14.399645351950543, .73
    x = cube(10)
    x = x[np.any(x != 0, axis=1)]
    r = np.linalg.norm(x, axis=1)
    wave = cosine(q, x, derivative)
    C = wave @ np.array([erfc(beta*d)/d for d in r])
    C[~derivative] += (1.053-2*beta)/sqrt(pi)
    a = 4*beta**2
    for m in cube(3):
        k = q+2*pi*m
        u = np.sum(k*k, axis=1)
        term = 4*pi*np.exp(-u/a)/u
        term[derivative] *= -2*k[derivative, 2]*(1/a+1/u[derivative])
        C += term
    charge = np.array([-2, 2, 4])
    H = (K/h)*C[:, None, None]*np.outer(charge, charge)
    R = r*h
    for j, (A, rho, B) in enumerate(((1388.77, .36262, 175),
                                      (1952.39, .33685, 19.22),
                                      (4590.7279, .261, 0))):
        short = np.where(R <= 10, A*np.exp(-R/rho)-B/R**6, 0)
        H[:, 0, j] += wave @ short
        H[:, j, 0] = H[:, 0, j]
    return H


def orbit_means(q, derivative, radius=6):
    # Group all signed offsets, retaining every lift.
    x = cube(radius)
    _, group, size = np.unique(np.sort(abs(x), axis=1), axis=0,
                               return_inverse=True, return_counts=True)
    return np.array([np.bincount(group, weights=row) / size
                     for row in cosine(q, x, derivative)])


def symmetric(v):
    i, j = np.triu_indices(3)
    mat = np.empty((len(v), 3, 3))
    mat[:, i, j] = mat[:, j, i] = v
    return mat


def amplitudes(q):
    oxygen = np.array([[0, 2, 2], [2, 0, 2], [2, 2, 0]])
    return np.column_stack((np.cos(q @ oxygen.T).sum(1),
                            np.ones(len(q)), np.cos(q @ [2, 2, 2])))


def corrected_weights(data, radius=6):
    weights = np.array(data["weights"])
    site, entry = np.array(data["pivots"]).T
    values = list(combinations_with_replacement(range(3), 3))[1:]
    slopes = []
    for w in values:
        if 1 in w:
            a = list(w)
            a.remove(1)
            slopes.append(a+[1])
    q = np.array(values+slopes)*(pi/2)
    n = len(values)
    derivative = np.arange(len(q)) >= n
    F = orbit_means(q, derivative, radius)
    A = amplitudes(q)
    M = symbol(q, derivative)-symmetric(F @ weights)
    basis = symmetric(np.eye(6)[entry])
    lhs = np.einsum("mp,pij,mj->mip", F[:, site], basis, A)
    rhs = np.einsum("mij,mj->mi", M, A)
    # For the six slopes, d(cos theta)/d theta = -1, leaving a zero
    # derivative constraint unchanged. Hold the reference vector fixed.
    L = np.vstack((lhs[:n].reshape(3*n, -1),
                   np.einsum("mi,mip->mp", A[n:], lhs[n:])))
    b = np.r_[rhs[:n].ravel(), np.einsum("mi,mi->m", A[n:], rhs[n:])]
    delta = np.linalg.solve(L, b)
    if not np.max(np.abs(delta)) < 1e-5:
        raise ValueError("Unexpected correction")
    weights[site, entry] += delta
    return weights


def main(path):
    with open(path) as file:
        weights = corrected_weights(json.load(file))
    q = np.array([[i*pi/4, j*pi/4, k*pi/64]
                  for i, j in combinations_with_replacement(range(5), 2)
                  for k in range(65) if i+j+k])
    derivative = np.zeros(len(q), dtype=bool)
    M = symbol(q, derivative)-symmetric(orbit_means(q, derivative) @ weights)
    primitive = np.max(abs(np.sin(2*q)), axis=1) < 1e-10
    residual = np.einsum("mij,mj->mi", M[primitive], amplitudes(q[primitive]))
    eig = np.linalg.eigvalsh(M)
    if not (len(q) == 974 and primitive.sum() == 17
            and np.max(abs(residual)) < 1e-9
            and np.min(eig[primitive, 1:]) > .13
            and np.min(eig[~primitive]) > .00024):
        raise ValueError("Unexpected kernel residual or eigenvalue")
    print("PASS 17 primitive samples with max absolute kernel error < 1e-9 eV")
    print("PASS remaining primitive eigenvalues > 0.13 eV")
    print("PASS 957 nonprimitive samples with minimum eigenvalue > 0.00024 eV")

    # A frequency beyond the proved lines. The same weights fail here.
    q = np.array([[0., pi/3, 2*pi/3]])
    derivative = np.zeros(1, dtype=bool)
    M = symbol(q, derivative)-symmetric(orbit_means(q, derivative) @ weights)
    if M[0,2,2] >= -.21:
        raise ValueError("Expected off-line failure")
    print("Outside tested lines at (0, pi/3, 2*pi/3), Ti-Ti %.6f eV" % M[0,2,2])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/tubes.json")

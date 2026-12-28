"""Numerical cross-check of PLANES.md with the separate Ewald implementation."""
from itertools import combinations_with_replacement as cwr, product
import json
import sys
import numpy as np
import ewald2


def check(path):
    with open(path) as file:
        V = ewald2.corrected_weights(json.load(file))
    # Also test an entire rectangular frequency grid. Keep both signs,
    # all three axes and the primitive zeros, excluding only q = 0.
    axes = [np.fft.fftfreq(n) for n in (4, 20, 28)]
    grid = 2*np.pi*np.array(list(product(*axes)))[1:]
    values = []
    for block in np.array_split(grid, 27):
        flags = np.zeros(len(block), dtype=bool)
        H = ewald2.symbol(block, flags)
        W = ewald2.symmetric(ewald2.orbit_means(block, flags)@V)
        values.extend(np.linalg.eigvalsh(H-W))
    values = np.array(values)
    kernel = np.max(np.abs(np.sin(2*grid)), axis=1) < 1e-8
    if not (len(grid) == 2239 and kernel.sum() == 63
            and np.max(np.abs(values[kernel, 0])) < 1e-9
            and np.min(values[kernel, 1:]) > .079
            and np.min(values[~kernel]) > .003):
        raise ValueError("Unexpected spectrum for the rectangular cell")
    print("PASS 4 x 20 x 28 cell, 63 primitive and 2176 other nonzero frequencies")
    # Include points close to the pole, the primitive triples, and the
    # negative-diagonal example outside the planes.
    q = [(16*a, b, c) for a in range(3) for b, c in cwr(range(33), 2) if a+b+c]
    q = np.array(q+[(8, 8, 24)])*(np.pi/32)
    rows = []
    for x in np.array_split(q, 24):
        derivative = np.zeros(len(x), dtype=bool)
        H = ewald2.symbol(x, derivative)
        F = ewald2.orbit_means(x, derivative)
        rows.append(H-ewald2.symmetric(F@V))
    M = np.vstack(rows)
    if M[-1, 2, 2] >= -.153:
        raise ValueError("Expected the negative diagonal outside the planes")
    print("Outside planes at (pi/4, pi/4, 3pi/4), Ti-Ti %.6f eV" % M[-1, 2, 2])
    M, q = M[:-1], q[:-1]
    primitive = np.max(abs(np.sin(2*q)), axis=1) < 1e-10
    eig = np.linalg.eigvalsh(M)
    residual = np.einsum("mij,mj->mi", M[primitive], ewald2.amplitudes(q[primitive]))
    if not (len(q) == 1682 and primitive.sum() == 17
            and np.max(abs(residual)) < 1e-9
            and np.min(eig[primitive, 1:]) > .079
            and np.min(eig[~primitive]) > .0001):
        raise ValueError("Unexpected kernel residual or eigenvalue")
    print("PASS 17 primitive samples with max absolute kernel error < 1e-9 eV")
    print("PASS remaining primitive eigenvalues > 0.079 eV")
    print("PASS 1665 nonprimitive samples with minimum eigenvalue > 0.0001 eV")


if __name__ == "__main__":
    check(sys.argv[1])

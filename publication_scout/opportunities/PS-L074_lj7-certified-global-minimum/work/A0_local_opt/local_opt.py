#!/usr/bin/env python3
"""A0: reproduce putative LJ_N minima (N = 3..8) by seeded multistart L-BFGS, then give an exact upper bound.

Units: V(r) = r^-12 - 2 r^-6 (KS units, min -1 at r = 1); energies equal CCD energies.
For each N: 400 random starts (seed 20261004), uniform in a cube of side N^(1/3)*1.2, L-BFGS-B with analytic gradient.
The best configuration is rounded to rationals with denominator 2^40, and its energy is evaluated EXACTLY
(python-flint fmpq), giving a rigorous upper bound V*_N <= E(rational config).
Output: putative.json (coordinates as exact rational strings, exact energy as a fraction and 15-digit decimal).
"""
import json, sys
import numpy as np
from scipy.optimize import minimize
from flint import fmpq

CCD = {3: "-3.0", 4: "-6.0", 5: "-9.103852", 6: "-12.712062", 7: "-16.505384", 8: "-19.821489"}


def energy_grad(flat):
    x = flat.reshape(-1, 3)
    d = x[:, None, :] - x[None, :, :]
    r2 = (d ** 2).sum(-1)
    n = len(x)
    iu = np.triu_indices(n, 1)
    s = r2[iu]
    inv6 = s ** -3
    e = (inv6 * inv6 - 2 * inv6).sum()
    # dV/d(r2) = -6 s^-7 + 6 s^-4
    dv = (-6 * s ** -7 + 6 * s ** -4)
    g = np.zeros_like(x)
    coef = np.zeros((n, n))
    coef[iu] = dv
    coef = coef + coef.T
    g = 2 * (coef[:, :, None] * d).sum(1)
    return e, g.ravel()


def exact_energy(rows):
    E = fmpq(0)
    n = len(rows)
    for i in range(n):
        for j in range(i + 1, n):
            s = sum((rows[i][k] - rows[j][k]) ** 2 for k in range(3))
            inv3 = 1 / (s * s * s)
            E += inv3 * inv3 - 2 * inv3
    return E


def main():
    rng = np.random.default_rng(20261004)
    out = {}
    for N in range(3, 9):
        best = None
        L = 1.2 * N ** (1 / 3)
        for _ in range(400):
            x0 = rng.uniform(0, L, 3 * N)
            res = minimize(energy_grad, x0, jac=True, method="L-BFGS-B", options={"gtol": 1e-12, "ftol": 1e-15, "maxiter": 5000})
            if best is None or res.fun < best.fun:
                best = res
        x = best.x.reshape(-1, 3)
        x = x - x[0]
        den = 2 ** 40
        rows = [[fmpq(int(round(c * den)), den) for c in p] for p in x]
        E = exact_energy(rows)
        from fractions import Fraction
        Ef = float(Fraction(int(E.p), int(E.q)))
        hits = None
        out[N] = {"float_min": best.fun, "exact_upper_bound": f"{E.p}/{E.q}", "exact_upper_bound_dec": f"{Ef:.12f}",
                  "ccd_value": CCD[N], "coords_rational": [[f"{c.p}/{c.q}" for c in r] for r in rows],
                  "agrees_with_ccd_to_1e-6": abs(Ef - float(CCD[N])) < 1e-6}
        print(f"N={N}: best float {best.fun:.9f}  exact UB {Ef:.12f}  CCD {CCD[N]}  agree(1e-6)={abs(Ef-float(CCD[N]))<1e-6}")
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "putative.json", "w"), indent=1)
    print(f"checked {len(out)} cluster sizes")


if __name__ == "__main__":
    main()

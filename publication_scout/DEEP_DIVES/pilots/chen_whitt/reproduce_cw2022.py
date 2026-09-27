"""Reproduce published numerical findings of Chen & Whitt, "Applying optimization theory to study extremal GI/GI/1
transient mean waiting times", Queueing Systems (2022), DOI 10.1007/s11134-021-09725-8, and its supplement
(Nov 29 2021), with exact rational arithmetic (k = 1, the mean). Deterministic; no random numbers.

 R1 (paper Table 1 / Sect. 5.1; supplement Sect. 6.2.1): c_a^2 = c_s^2 = 1/2, rho = 1/2, n = 4, G = G0. The maximiser of
    E[W_4(F, G0)] over F is reported as the two-point law {0.1000: 0.3816, 1.5556: 0.6184}; the supplement explains that
    the lower atom 0.1 is a support-grid point (grid spacing 10/400 = 0.025) and b = 1.5556 is then solved from the
    closed form. We maximise over the one-parameter family of two-point laws (mean 1, variance 1/2) with the lower
    atom (a) free, (b) on the paper's grids of spacing 0.025 and 0.0125.
 R1-controls: the same computation with n = 3 and n = 5 (does the answer depend on the index convention?) and with the
    service mass point at 3/8 instead of 3/4 (the paper's text says "rho^2(1 + c_a^2) = 3/8").
 R2 (paper Example 1 / supplement Sect. 5.1): rho = 0.7, n = 4, G = G0. (a) The linear program of Corollary 1 at F = F0
    (maximise the gradient functional over F with the two moment constraints, support grid on [0, 10]) is solved exactly
    and certified by LP duality; the paper reports the (simulation-based) solution masses 0.3423, 0.3242, 0.3333 on
    0.020, 1.500, 1.520. (b) A two-point law with a strictly larger E[W_4] than F0 is exhibited.
Two-point laws with mean 1 and variance s2: atoms a < 1 < b = 1 + s2/(1 - a), P(a) = (b - 1)/(b - a)."""
from fractions import Fraction as Fr
from itertools import product
import numpy as np
from scipy.optimize import linprog
import sympy
from cw_lattice import F0, exact_moment


def two_point(a, s2):
    b = 1 + s2 / (1 - a); pa = (b - 1) / (b - a); return {a: pa, b: 1 - pa}


def best_two_point(G, n, s2, grid_step=None, amax=Fr(3, 10)):
    """Maximise E[W_n(two_point(a), G)] over a in [0, amax]: on the grid a = j*grid_step, or (grid_step None) on
    a = j/200 followed by 3 rounds of local refinement (step /10 each round)."""
    step = grid_step if grid_step is not None else Fr(1, 200)
    cands = [step * j for j in range(int(amax / step) + 1)]
    best = max((exact_moment(two_point(a, s2), G, n, 1), a) for a in cands)
    if grid_step is None:
        for _ in range(3):
            lo = max(Fr(0), best[1] - step); hi = best[1] + step; step /= 10
            cands = [lo + step * j for j in range(int((hi - lo) / step) + 1)]
            best = max([best] + [(exact_moment(two_point(a, s2), G, n, 1), a) for a in cands])
    return best[1], best[0]


def fmt(F):
    return "{" + ", ".join(f"{float(x):.4f}: {float(p):.4f}" for x, p in sorted(F.items())) + "}"


s2 = Fr(1, 2)
print("R1: rho = 1/2, n = 4, c_a^2 = c_s^2 = 1/2, G = G0 (mass 2/3 on 3/4)")
G0 = {Fr(1, 2) * x: p for x, p in F0(s2).items()}
base = exact_moment(F0(s2), G0, 4, 1)
print(f"  E[W_4(F0, G0)] = {base} = {float(base):.6f}")
a, v = best_two_point(G0, 4, s2)
print(f"  free lower atom: a* = {float(a):.4f}, law {fmt(two_point(a, s2))}, E[W_4] = {float(v):.6f}")
for step in (Fr(1, 40), Fr(1, 80)):
    a, v = best_two_point(G0, 4, s2, grid_step=step)
    print(f"  lower atom on grid step {float(step)}: a* = {float(a):.4f}, law {fmt(two_point(a, s2))}, "
          f"E[W_4] = {float(v):.6f}")
print("  published: {0.1000: 0.3816, 1.5556: 0.6184}")
print("R1-controls")
for n in (3, 5):
    a, v = best_two_point(G0, n, s2)
    ag, _ = best_two_point(G0, n, s2, grid_step=Fr(1, 40))
    print(f"  n = {n}: free a* = {float(a):.4f}; on the 0.025 grid a* = {float(ag):.4f}")
Gtypo = {Fr(0): Fr(1, 3), Fr(3, 8): Fr(2, 3)}
a, v = best_two_point(Gtypo, 4, s2)
ag, _ = best_two_point(Gtypo, 4, s2, grid_step=Fr(1, 40))
print(f"  service {{0: 1/3, 3/8: 2/3}} (mean 1/4, the text's literal mass point): free a* = {float(a):.4f}; "
      f"0.025 grid a* = {float(ag):.4f}")

print("R2: rho = 7/10, n = 4, c_a^2 = c_s^2 = 1/2, G = G0 (mass 2/3 on 21/20)")
rho = Fr(7, 10); n = 4
G0 = {rho * x: p for x, p in F0(s2).items()}
F = F0(s2)
base = exact_moment(F, G0, n, 1)


def wn(us, vs):
    w = Fr(0)
    for u, v in zip(us, vs):
        w = max(Fr(0), w + v - u)
    return w


def phi(u, n):
    """Gradient functional: sum over positions i of E[W_n | U_i = u] (other U_j ~ F, V_j ~ G), exact."""
    tot = Fr(0)
    Fi = list(F.items()); Gi = list(G0.items())
    for i in range(n):
        for others in product(Fi, repeat=n - 1):
            us = [x for x, _ in others]; pu = Fr(1)
            for _, p in others: pu *= p
            us.insert(i, u)
            for vv in product(Gi, repeat=n):
                pv = Fr(1)
                for _, p in vv: pv *= p
                tot += pu * pv * wn(us, [x for x, _ in vv])
    return tot


for n, step in ((4, Fr(1, 50)), (4, Fr(1, 40)), (3, Fr(1, 50)), (5, Fr(1, 50))):
    grid = [step * j for j in range(int(10 / step) + 1)]
    ph = [phi(u, n) for u in grid]
    A = np.array([[1.0] * len(grid), [float(u) for u in grid], [float(u * u) for u in grid]])
    b = np.array([1.0, 1.0, 1.5])
    res = linprog(-np.array([float(x) for x in ph]), A_eq=A, b_eq=b, bounds=(0, None), method="highs")
    sup = [j for j in range(len(grid)) if res.x[j] > 1e-9]
    # exact primal solution on the float support, and an exact dual certificate: a quadratic y(u) = y0 + y1 u + y2 u^2
    # with y = phi on the support and y >= phi on the whole grid (LP duality => the primal is optimal)
    M = sympy.Matrix([[Fr(1)] * len(sup), [grid[j] for j in sup], [grid[j] ** 2 for j in sup]])
    sol, params = M.gauss_jordan_solve(sympy.Matrix([Fr(1), Fr(1), Fr(3, 2)]))
    assert params.shape[0] == 0, "primal not unique on this support"
    p = [sympy.Rational(x) for x in sol]
    U = sympy.symbols("u")
    if len(sup) == 3:
        y = sympy.Matrix(M).T.LUsolve(sympy.Matrix([ph[j] for j in sup])); yq = lambda u: y[0] + y[1] * u + y[2] * u * u
        ok = all(ph[j] <= yq(grid[j]) for j in range(len(grid)))
    else:  # degenerate (2 support points s1 < s2): y = interpolating line + t (u - s1)(u - s2); find a feasible t
        s1, s2_ = grid[sup[0]], grid[sup[1]]
        line = lambda u: ph[sup[0]] + (ph[sup[1]] - ph[sup[0]]) * (u - s1) / (s2_ - s1)
        lo_t, hi_t = None, None
        for j, u in enumerate(grid):
            h = (u - s1) * (u - s2_)
            if h == 0: continue
            r = (ph[j] - line(u)) / h
            if h > 0: lo_t = r if lo_t is None or r > lo_t else lo_t
            else: hi_t = r if hi_t is None or r < hi_t else hi_t
        ok = lo_t is None or hi_t is None or lo_t <= hi_t
    lp_opt = sum(pi * ph[j] for pi, j in zip(p, sup))
    at_F0 = sum(pr * ph[grid.index(x)] for x, pr in F.items())
    ok = ok and all(pi > 0 for pi in p)
    print(f"  n = {n}{' (control)' if n != 4 else ''}: LP on grid step {float(step)} over [0, 10]: support {[float(grid[j]) for j in sup]}, masses "
          f"{[round(float(pi), 4) for pi in p]}; exact optimality certificate (primal > 0, all reduced costs <= 0): {ok}; "
          f"LP value {float(lp_opt):.6f} vs value at F0 {float(at_F0):.6f} -> F0 {'NOT ' if lp_opt > at_F0 else ''}stationary")
n = 4
print("  published (simulation, grid step apparently 0.02): masses 0.3423, 0.3242, 0.3333 on 0.020, 1.500, 1.520")
a, v = best_two_point(G0, n, s2)
print(f"  E[W_4(F0, G0)] = {float(base):.6f}; best two-point law {fmt(two_point(a, s2))} gives E[W_4] = {float(v):.6f} "
      f"-> F0 {'NOT ' if v > base else ''}optimal")

"""A3: first-order (Gateaux) stationarity test of F_0 for Phi(F) = E[W_2(F,G)^2] over P_2(1,c2,[0,M]) (instance C1).
Phi(F) = sum_{u0,u1} F(u0)F(u1) h(u0,u1),  h(u0,u1) = E_V[max(0, V1-u1, V1-u1+V0-u0)^2]   (W_2 = max(0,X1,X1+X0)).
Directional derivative at F towards F': 2 * sum (F'-F)(u) psi(u),  psi(u) = (E h(u,U) + E h(U,u))/2, U ~ F.
By LP duality, F_0 can be a local maximiser only if psi(u) <= q(u) on [0,M] for the quadratic q = a + b u + c u^2
interpolating psi at the two support points with q - psi having a double zero at the interior point 1+c2
(Chen-Whitt (2022) use the same LP stationarity idea for the mean).  We split psi into the 'last step' part
psi_L(u) = E h(U,u) (third derivative <= 0: T-system-friendly) and the 'first step' part psi_F(u) = E h(u,U)."""
from fractions import Fraction as Fr
G = {Fr(0): Fr(1, 5), Fr(9, 8): Fr(4, 5)}; c2 = Fr(1, 10); M = Fr(6, 5)
F0 = {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def h(u0, u1):
    return sum(p0 * p1 * max(Fr(0), v1 - u1, v1 - u1 + v0 - u0) ** 2 for v0, p0 in G.items() for v1, p1 in G.items())
def psiF(u): return sum(p * h(u, x) for x, p in F0.items())
def psiL(u): return sum(p * h(x, u) for x, p in F0.items())
def psi(u): return (psiF(u) + psiL(u)) / 2
# quadratic through (0, psi(0)) and (t, psi(t)) tangent at t = 1+c2 (one-sided derivative from the left, exact via
# small rational step is not exact; instead fit q on [0,t] using the exact left derivative of the piecewise quadratic)
t = 1 + c2
def dleft(f, x, e=Fr(1, 10 ** 9)):
    # psi is piecewise quadratic in u with breakpoints in a finite set; for e small enough the symmetric
    # quadratic-exact difference formula on one piece is exact: f'(x-) = (3f(x) - 4f(x-e) + f(x-2e)) / (2e)
    return (3 * f(x) - 4 * f(x - e) + f(x - 2 * e)) / (2 * e)
d = dleft(psi, t)
# q(u) = psi(t) + d (u - t) + c (u - t)^2 with q(0) = psi(0)
cq = (psi(Fr(0)) - psi(t) + d * t) / t ** 2
q = lambda u: psi(t) + d * (u - t) + cq * (u - t) ** 2
grid = [Fr(i, 400) * M for i in range(0, 401)]
viol = [(u, psi(u) - q(u)) for u in grid if psi(u) - q(u) > 0]
print("F0 support:", {str(a): str(b) for a, b in F0.items()}, " psi'(t-) =", d)
print("max_u (psi - q) on grid of [0,M]:", max((float(v), str(u)) for u, v in viol) if viol else "none positive")
print("# grid points with psi > q:", len(viol), "range:", (str(viol[0][0]), str(viol[-1][0])) if viol else None)
# second-order check of the same direction: the improving direction found numerically by F_A (exact values):
from fractions import Fraction
print("Phi(F_A) - Phi(F_0) =", Fr(50453, 264500) - Fr(22771, 121000))

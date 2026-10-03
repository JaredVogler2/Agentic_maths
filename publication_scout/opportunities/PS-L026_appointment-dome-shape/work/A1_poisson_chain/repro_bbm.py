"""Reproduce Bekker-Bharti-Mandjes (arXiv:2312.02723v1) Tables 1-3, scv = 1 (exponential) column:
n = 40, omega = 0.5, mean service 1. Published: L(xEq(1.2)) = 34.53, L(xEq(1.5)) = 23.40, L(xEq(1.8)) = 23.19,
L(xBW(1.2)) = 36.17, L(x*) = 22.45 (Table 3, exact phase-type objective at its optimum)."""
import math, numpy as np
from scipy.optimize import minimize
from chain import objective
import sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
om = 0.5
f = lambda x: objective(list(x), n, 1 - om, om, exp=math.exp, one=1.0)
for y in (1.2, 1.5, 1.8):
    print("equidistant y=%.1f  L=%.4f" % (y, f([y] * (n - 1))))
print("Bailey-Welch(1.2)  L=%.4f" % f([0.0] + [1.2] * (n - 2)))
def g(x):
    h = 1e-20; out = np.zeros(len(x))
    for i in range(len(x)):
        z = [complex(v) for v in x]; z[i] += 1j * h
        out[i] = objective(z, n, 1 - om, om, exp=lambda u: complex(math.e) ** u if False else __import__('cmath').exp(u), one=1.0 + 0j).imag / h
    return out
r = minimize(f, np.full(n - 1, 1.5), jac=g, method="L-BFGS-B", bounds=[(0, None)] * (n - 1), options=dict(ftol=1e-15, gtol=1e-11, maxiter=5000))
print("optimum L=%.6f  (published 22.45)" % r.fun, r.message)
print("x* =", np.round(r.x, 4).tolist())

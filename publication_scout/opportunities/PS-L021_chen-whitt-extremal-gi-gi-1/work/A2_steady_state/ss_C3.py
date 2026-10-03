"""Steady-state check (float lattice iteration) for certificate instances C1/C2 and C3."""
import sys; sys.path.insert(0, "../A1_exact_lindley")
from fractions import Fraction as Fr
from exact import F0, Fu
from ss_screen import ss_moments
from table import INST
for name, I in INST.items():
    c2, M, G = I["c2"], I["M"], I["G"]
    r0 = ss_moments(F0(c2), G, ks=(1, 2, 3, 4)); ru = ss_moments(Fu(c2, M), G, ks=(1, 2, 3, 4))
    print(name, "F0", r0, "\n   Fu", ru)
    for fn, F in I["Fs"].items():
        r = ss_moments(F, G, ks=(1, 2, 3, 4))
        print("  ", fn, r, "\n    rel vs F0:", {k: r[0][k] / r0[0][k] - 1 for k in r[0]}, "\n    rel vs Fu:", {k: r[0][k] / ru[0][k] - 1 for k in r[0]})

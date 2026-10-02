"""Reproduce the counterexample to Lemma 5 given in Chen & Whitt (2022), Correction, Sect. 2 (QUESTA 102:553-556):
m = 1, M = 5, c2 = 1: F_0 = {0: 1/2, 2: 1/2}, F_u = {3/4: 16/17, 5: 1/17};  Y = (X - 3/4)^+;
claimed: E[Y0] = 5/8 > 1/4 = E[Yu], and E[(Y0+t)^2] > E[(Yu+t)^2] for large t."""
from fractions import Fraction as Fr
c2, M = Fr(1), Fr(5)
F0 = {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
Fu = {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
print("F0 =", F0, " Fu =", Fu)
mom = lambda D, f: sum(p * f(x) for x, p in D.items())
assert mom(F0, lambda x: 1) == 1 == mom(Fu, lambda x: 1) and mom(F0, lambda x: x) == 1 == mom(Fu, lambda x: x)
assert mom(F0, lambda x: x * x) == 2 == mom(Fu, lambda x: x * x)
a = Fr(3, 4); y = lambda x: max(x - a, Fr(0))
EY0, EYu = mom(F0, y), mom(Fu, y); print("E[Y0] =", EY0, " E[Yu] =", EYu); assert (EY0, EYu) == (Fr(5, 8), Fr(1, 4))
for t in (0, 1, 10, 100):
    print("t =", t, " E[(Y0+t)^2] - E[(Yu+t)^2] =", mom(F0, lambda x: (y(x) + t) ** 2) - mom(Fu, lambda x: (y(x) + t) ** 2))
print("REPRODUCED")

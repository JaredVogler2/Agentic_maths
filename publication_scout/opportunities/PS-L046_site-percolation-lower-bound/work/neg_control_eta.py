"""Negative control: with a mutated adjacency (diagonal removed), the
brute-force Prop. 2.6 check must FAIL at p=0.444.  (A first attempt, reversing the diagonal, is the mirror image of L
and gives identical numbers by symmetry, so the control removes the diagonal instead.)"""
import common
from fractions import Fraction as F
orig = common.eta
def eta_mut(u, w):
    s0, s1 = common.s0, common.s1
    return int((s0(u) and s0(w)) or (s1(u) and s1(w)) or False)
import A0_reproduce_vdbe as A0
p = F(444, 1000)
for name, fn in [('original', orig), ('mutated', eta_mut)]:
    A0.eta = fn
    worst, n = A0.check_all(p)
    print(f'{name}: inequalities checked {n}, min slack at p=0.444: {float(worst[0]):.6e}')

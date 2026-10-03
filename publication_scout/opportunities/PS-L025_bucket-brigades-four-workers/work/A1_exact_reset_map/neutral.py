import random
from fractions import Fraction as Fr
from bb import reset_float, reset
from cyc import pattern_float, affine_of_pattern, compose
random.seed(9)
for v in [(1,2,4,3),(2,1,3,4),(1,3,4,2)]:
    r=[c/v[-1] for c in v]
    print('speeds',v)
    for _ in range(4):
        s=tuple(sorted(random.random() for _ in range(3)))
        for k in range(20000): s=reset_float(s,r)
        s2=reset_float(s,r)
        print('   limit 2-cycle', [round(c,9) for c in s],[round(c,9) for c in s2], pattern_float(s,r),pattern_float(s2,r))

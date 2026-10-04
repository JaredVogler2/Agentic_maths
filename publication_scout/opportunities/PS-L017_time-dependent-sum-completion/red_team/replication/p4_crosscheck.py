# Second-language cross-check of P4 counterexample A (Python Fractions, recurrence C_j = 1 + a C_{j-1},
# enumeration of V-shapes by choosing the LEFT set among non-minimal elements - different generator from core.mjs).
from fractions import Fraction as Fr
from itertools import combinations
a0 = Fr(5)
rest = [1 + Fr(j, 10000) for j in range(1, 9)] + [4 + Fr(j, 100) for j in range(1, 6)]
def F(seq):
    C = Fr(1); tot = C
    for x in seq: C = 1 + x * C; tot += C
    return tot
desc = sorted(rest, reverse=True); mn = desc[-1]; others = desc[:-1]
c1, c2 = desc[0], desc[1]; n = len(rest)
best = None; opts = []; comp = None; cnt = 0
for k in range(len(others) + 1):
    for L in combinations(others, k):
        Ls = set(L); left = [x for x in others if x in Ls]; right = [x for x in others if x not in Ls][::-1]
        s = left + [mn] + right; cnt += 1
        v = F(s)
        if best is None or v < best: best, opts = v, [s]
        elif v == best: opts.append(s)
        if {s[0], s[-1]} == {c1, c2} and (comp is None or v < comp): comp = v
print('V-shapes', cnt, 'opt', best, '~', float(best))
for s in opts: print(' optimal', [str(x) for x in s], 'P4-compliant:', {s[0], s[-1]} == {c1, c2})
print('best compliant', comp, '~', float(comp), ' opt < compliant:', best < comp, ' rel gap', float((best - comp) / comp))

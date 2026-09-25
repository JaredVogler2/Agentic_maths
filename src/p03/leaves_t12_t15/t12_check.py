"""t=12 leaf: arithmetic of the exact edge count and a brute-force check of the diamond list-colouring fact."""
import itertools
C2 = lambda n: n * (n - 1) // 2
f9 = lambda t: C2(t) - (t - 9) ** 2 - 1
t, s = 12, 4
assert f9(12) == 56 and 27 + f9(t) + 6 * s - C2(s) == 101 and 6 * 19 - 12 == 102
# e(G) = (27+a) + (56+c) + (24+b) - (6-d) = 101 + a + b + c + d
# every (a,b,c,d) >= 0 with sum <= 1 leaves >= 2 degree-9 vertices in I, >= 3 vertices w in W with d_{G-I}(w) = 6,
# and at most one missing edge in W; three vertices of W then span an edge.
for a, b, c, d in itertools.product(range(2), repeat=4):
    if a + b + c + d > 1: continue
    assert 3 - a >= 2 and 4 - b >= 3 and d <= 1 and 3 - d >= 1
# diamond: centres P, Q adjacent; tips R, S adjacent to both centres, R !~ S.  Lists |L(P)|=|L(Q)|=3, |L(R)|=|L(S)|=2
# from a palette of 9 colours; by symmetry L(P) = {0,1,2}.  Check that a proper list colouring always exists.
pal = range(9); bad = 0; n = 0
LP = (0, 1, 2)
for LQ in itertools.combinations(pal, 3):
    for LR in itertools.combinations(pal, 2):
        for LS in itertools.combinations(pal, 2):
            n += 1
            ok = any(cp != cq and cr not in (cp, cq) and cs not in (cp, cq)
                     for cp in LP for cq in LQ for cr in LR for cs in LS)
            bad += not ok
print(f'arithmetic OK; diamond list-colouring: {n} list assignments, {bad} uncolourable')

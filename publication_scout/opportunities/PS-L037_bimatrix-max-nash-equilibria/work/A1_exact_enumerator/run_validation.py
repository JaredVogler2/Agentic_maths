import sys, time
from fractions import Fraction as F
from nash import support_enum, vertex_enum, nondegenerate
from cyclic_games import cyclic_game
def I(k): return [[F(int(i == j)) for j in range(k)] for i in range(k)]
tests = []
tests.append(("3x3 coordination (identity)", I(3), I(3), 7))
tests.append(("4x4 coordination (identity)", I(4), I(4), 15))
A7 = [[1,0,0,1,0,0],[0,1,0,0,1,0],[0,0,1,0,0,1]]
B7 = [[9,0,0,2,4,4],[0,9,0,4,2,4],[0,0,9,4,4,2]]
tests.append(("3x6 game eq.(7) of arXiv:2609.24878", [[F(v) for v in r] for r in A7], [[F(v) for v in r] for r in B7], 13))
want = {(4,4):15, (4,5):17, (4,6):29, (6,6):75, (4,7):31, (4,8):47}
sizes = [tuple(map(int, s.split('x'))) for s in sys.argv[1:]] or [(4,4),(4,5),(4,6)]
for (d,n) in sizes:
    A,B = cyclic_game(d,n); tests.append((f"{d}x{n} dual-cyclic + swap labelling", A, B, want.get((d,n))))
tot = 0
for name, A, B, exp in tests:
    t = time.time()
    e1 = support_enum(A, B); e2, nvp, nvq = vertex_enum(A, B); nd, nchk = nondegenerate(A, B)
    s1 = set(e1); s2 = set(e2)
    tot += 1
    maxden = max(max(x.denominator for x in r) for r in A + B); maxnum = max(max(abs(x.numerator) for x in r) for r in A + B)
    print(f"{name}: support_enum={len(e1)} vertex_enum={len(e2)} same_set={s1==s2} |V(P)|={nvp} |V(Q)|={nvq} "
          f"nondegenerate={nd} (subsets checked {nchk}) expected={exp} match={len(e1)==exp} max|num|={maxnum} maxden={maxden} [{time.time()-t:.1f}s]", flush=True)
print("games checked:", tot)

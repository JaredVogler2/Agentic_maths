"""Read game_4x6_29eq.txt, enumerate all Nash equilibria exactly with two implementations (support enumeration and
best-response-polytope vertex enumeration) and check nondegeneracy exactly. Prints counts."""
import sys, os
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../../work/A1_exact_enumerator'))
from nash import support_enum, vertex_enum, nondegenerate
L = [l.split() for l in open(os.path.join(here, 'game_4x6_29eq.txt')) if l.strip() and not l.startswith('#')]
i = L.index(['A']); j = L.index(['B'])
A = [[F(v) for v in r] for r in L[i + 1:j]]; B = [[F(v) for v in r] for r in L[j + 1:]]
assert len(A) == len(B) == 4 and all(len(r) == 6 for r in A + B)
e1 = support_enum(A, B); e2, nvp, nvq = vertex_enum(A, B); nd, k = nondegenerate(A, B)
print(f"game 4x6 read; support_enum: {len(e1)} equilibria; vertex_enum: {len(e2)} equilibria; identical sets: {set(e1)==set(e2)}; "
      f"|V(P)|={nvp}, |V(Q)|={nvq}; nondegenerate: {nd} ({k} constraint subsets checked)")
assert len(e1) == len(e2) == 29 and set(e1) == set(e2) and nd is True
print("PASS: 29 Nash equilibria, nondegenerate")

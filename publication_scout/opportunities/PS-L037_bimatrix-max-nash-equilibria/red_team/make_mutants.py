# Polytope-level controls for rt_check.c: mutated realizations must be rejected (flags != 0); relabelled /
# affinely transformed realizations must give the same canonical form and the same pair-test results.
import sys, random
src, dst = sys.argv[1], sys.argv[2]
want = {'i190611', 'i202437', 'i242395'}
rows = {}
for line in open(src):
    t = line.split()
    if t[0] in want: rows[t[0]] = (int(t[1]), [int(v) for v in t[2:]])
def pts(tag): nv, v = rows[tag]; return [v[5*i:5*i+5] for i in range(nv)]
def fmt(tag, P): return f"{tag} {len(P)} " + " ".join(str(v) for p in P for v in p) + "\n"
out = []
random.seed(7)
for tag in sorted(want):
    P = pts(tag); out.append(fmt(tag, P))
    # M1 midpoint of points 1,2 replaces point 0. All three types are neighborly (35 facets), so 1-2 is an edge of
    # conv(P minus point 0); the new point is not a vertex and lies on supporting hyperplanes -> must be flagged.
    a, b = P[1], P[2]; mid = [2*a[0]*b[0]] + [a[k]*b[0] + b[k]*a[0] for k in range(1, 5)]
    out.append(fmt(tag + "_M1edgemidpoint", [mid] + P[1:]))
    # M2 centroid of all points replaces point 0 (interior point)
    from math import prod
    Lall = prod(p[0] for p in P)
    cen = [len(P) * Lall] + [sum(p[k] * (Lall // p[0]) for p in P) for k in range(1, 5)]
    out.append(fmt(tag + "_M2centroid", [cen] + P[1:]))
    # C1 random relabelling
    Q = P[:]; random.shuffle(Q); out.append(fmt(tag + "_C1shuffled", Q))
    # C2 integer affine map x -> Mx + t (det M = -7, orientation-reversing)
    M = [[2, 1, 0, 0], [1, -3, 0, 1], [0, 0, 1, 0], [0, 1, 0, 1]]; t = [3, -1, 2, 5]
    R = [[p[0]] + [sum(M[i][j] * p[j+1] for j in range(4)) + p[0] * t[i] for i in range(4)] for p in P]
    out.append(fmt(tag + "_C2affine", R))
out.append(fmt('i242395_C3duplicate', pts('i242395')))
open(dst, 'w').write(''.join(out)); print("control polytopes written:", len(out))

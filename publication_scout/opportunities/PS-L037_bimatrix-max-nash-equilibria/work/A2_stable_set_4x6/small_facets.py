# facets for ALL polytopes in a small file (no >=32 filter), same exact check as hulls.py
import sys
sys.argv_backup = sys.argv
from hulls import parse, det
import numpy as np
from scipy.spatial import ConvexHull
out = open(sys.argv[2], 'w'); n = 0; bad = 0
for ln, line in enumerate(open(sys.argv[1])):
    if not line.strip(): continue
    tag, P = parse(line)
    if tag == 'i?': tag = f'line{ln+1}'; X = np.array([[float(v) for v in p] for p in P])
    facets = sorted(set(tuple(sorted(s)) for s in ConvexHull(X).simplices))
    for f in facets:
        base = P[f[0]]; rows = [[a - b for a, b in zip(P[i], base)] for i in f[1:]]
        sg = {(lambda s: (s > 0) - (s < 0))(det(rows + [[a - b for a, b in zip(P[j], base)]])) for j in range(len(P)) if j not in f}
        if sg not in ({1}, {-1}): bad += 1
    n += 1; out.write(f"{tag} {len(facets)} 1 {facets}\n")
print("polytopes:", n, "facet exact-check failures:", bad)

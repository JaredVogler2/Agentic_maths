"""Completeness check for the facet counts of ALL 162,004 polytopes: for each polytope, every float-hull facet is
verified exactly (all other 6 vertices strictly on one side, Fraction determinants) and the facet set is verified to
be a closed pseudomanifold (every 3-subset of a facet lies in exactly 2 facets). A set of true facets forming a
closed pseudomanifold is the whole boundary, so the exact facet count is certified. Prints counts."""
import sys
from itertools import combinations
from multiprocessing import Pool
import numpy as np
from scipy.spatial import ConvexHull
from hulls import parse, det
def work(line):
    tag, P = parse(line)
    X = np.array([[float(v) for v in p] for p in P])
    facets = sorted(set(tuple(sorted(int(i) for i in s)) for s in ConvexHull(X).simplices))
    ok = True
    for f in facets:
        base = P[f[0]]; rows = [[a - b for a, b in zip(P[i], base)] for i in f[1:]]
        sg = {(lambda s: (s > 0) - (s < 0))(det(rows + [[a - b for a, b in zip(P[j], base)]])) for j in range(10) if j not in f}
        if sg not in ({1}, {-1}): ok = False
    rid = {}
    for f in facets:
        for r in combinations(f, 3): rid[r] = rid.get(r, 0) + 1
    closed = all(c == 2 for c in rid.values())
    return tag, len(facets), ok and closed
if __name__ == '__main__':
    lines = [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    hist = {}; bad = []; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as pool:
        for tag, nf, ok in pool.imap(work, lines, chunksize=200):
            n += 1; hist[nf] = hist.get(nf, 0) + 1
            if not ok: bad.append(tag)
    print("polytopes checked:", n); print("certified facet-count histogram:", dict(sorted(hist.items())))
    print("polytopes with >=32 facets:", sum(c for k, c in hist.items() if k >= 32)); print("failures:", len(bad), bad[:10])

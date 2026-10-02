"""Third independent literal check of Theorem M (run from results/P05/mps1_construction/)."""
import sys; sys.path.insert(0, ".")
from explicit_k45 import construct
def check(n, classes):
    # classes: lists of points; derive (a, m) and verify the IRDCS definition from scratch
    seen = [0] * (n + 2); mods = set()
    for pts in classes:
        pts = sorted(pts); a, m = pts[0], pts[1] - pts[0]
        full = list(range(((a - 1) % m) + 1, n + 1, m))   # full residue class of a mod m inside [1, n]
        if full != pts or len(full) < 2 or m < 2 or m in mods: return False
        mods.add(m)
        for p in full: seen[p] += 1
    return all(seen[p] == 1 for p in range(1, n + 1)), min(mods), max(mods)
bad = []; cnt = 0
for t in list(range(5, 400, 2)) + [1001, 2003]:
    if t % 3 == 0: continue
    cl = construct(t); cl = cl[0] if isinstance(cl, tuple) else cl
    r = check(45 * t, cl); h = (t - 1) // 2; cnt += 1
    if not (r and r[0] and r[1] == 12*t - h and r[2] == 31*t + h): bad.append((t, r))
print("checked", cnt, "values of t; failures:", bad)

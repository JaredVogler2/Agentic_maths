"""Check the folded pair penalties and enumerate compatible four-step blocks.
The Coulomb and short-range weights come from the main interval calculation.
We need no diagonal 004 charge here. Only absent, positive terms are grouped.
"""
from collections import Counter
from itertools import combinations_with_replacement as cwr, product
from pathlib import Path
import json
from flint import arb
import primitive
import verify_tubes as vt

if not __debug__:
    raise RuntimeError("Enable assertions")

data = json.loads(Path("results/global.json").read_text(), parse_float=arb)
rows = [[arb(v) for v in row] for row in data["weights"]]
p = data["pivots"]
delta = primitive.solve(rows, p)
for i, (d, j) in enumerate(p):
    rows[d][j] += delta[i,0]
P, C, L = (data[x] for x in ("packing","corner","cluster"))
# Columns OO OS OT SS ST TT. Coefficients below are contributions to the
# energy per whole orbit Y_ij, from the three unscaled inequalities.
ti = {(0,5):-6, (0,6):-6, (2,3):12, (2,4):6, (2,5):24, (5,2):-arb(15)/2, (5,6):-12}
ox = {(2,"002"):6, (2,"222"):1, (5,"004"):-3, (5,"022"):-15, (5,"224"):-3}
local = {"002":(0,-84,48), "004":(0,-36,0), "022":(0,48,48),
         "111":(0,-136,192), "113":(120,120,-96), "222":(0,0,-24)}
# Sum over all oriented vectors that land at the same residue. For a like
# pair in one block each oriented contact gets half the displayed penalty.
fold = Counter()
orbits = primitive.offsets(7)
for d, row in zip(sorted(orbits), rows, strict=True):
    s, tag = primitive.norm(d), "".join(map(str,d))
    for j, w in enumerate(row):
        mult = 1 if j in (0,3,5) else 2
        f = local.get(tag,(0,0,0))[(0,2,5).index(j)] if j in (0,2,5) else 0
        cost = w+(P*ti.get((j,s),0)+C*ox.get((j,tag),0)-L*f/12)/mult
        for x in orbits[d]:
            fold[j, tuple(u % 4 for u in x)] += cost/len(orbits[d])


def rep(x):
    return "".join(str(i) for i in sorted(min(t % 4, -t % 4) for t in x))


allowed = ({"022"}, {"022"}, {"002","222"}, {"222"}, {"222"}, {"222"})
LIM = arb(".01")
sites = list(product(range(4), repeat=3))
for j, good in enumerate(allowed):
    count = 0
    for x in sites:
        if rep(x) in good or sum(int(i)**2 for i in rep(x)) < [5,4,2,1,1,1][j]:
            continue
        assert fold[j,x] > LIM
        count += 1
    print(("OO","OS","OT","SS","ST","TT")[j], count, "residues above 0.01 eV")

# Translate a cation to 000. The only possible second one is then at 222.
origin, opposite = (0,0,0), (2,2,2)
def oxygen_options(cations):
    return [x for x in sites if all(rep(tuple(a-b for a,b in zip(x,y))) in allowed[j]
                                    for j,y in cations)]


def max_clique(pool):
    if not pool:
        return 0
    return 1+max(max_clique([y for y in pool[i+1:]
                             if rep(tuple(a-b for a,b in zip(x,y))) == "022"])
                 for i,x in enumerate(pool))


maxima = []
for names in ("", "S", "T", "SS", "ST", "TT"):
    pool = oxygen_options([(1 if x == "S" else 2, y)
                           for x,y in zip(names,(origin,opposite))])
    maxima.append(max_clique(pool))
    if names == "ST":
        assert len(pool) == 3 and all(rep(x) == "022" for x in pool)
assert maxima == [4, 3, 4, 0, 3, 0]
print("O maxima for empty, S, T, SS, ST, TT", *maxima)
# Bound bad blocks by the deficit of twice the cations plus the oxygens.
# Each undirected mismatch has at least one occupied tail in D.
# For the disturbance count only the positive-direction edge origins
# are needed. For perturbations of radius 16 we also test radius-four boxes.
assert (122*(125*arb(12)/arb(".00495")+100)+729*arb(12)/arb(".00495"))*64*arb("1e-10") < arb(".25")
print("Fraction of excess energy at risk < 0.25")

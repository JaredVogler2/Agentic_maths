"""T2-R02 audit: do the type-A/B mechanisms of P02_STRUCTURE.md (derived from 5 objects) cover all 37 public
almost-septuples?  Uses regular.triple_ext / quad_ext (d+-, e+-) only; read-only."""
import sys, json, collections
from fractions import Fraction as F
from itertools import combinations
sys.path.insert(0, "/home/user/Agentic_maths")
from src.p02 import regular as RG
def R4(Q, z):  # sub-triples T of Q with z in d+-(T)
    return [T for T in combinations(Q, 3) if z in RG.triple_ext(*T)]
def R5(Q, z):  # sub-quadruples of Q with z in e+-(Q')
    out = []
    for W in combinations(Q, 4):
        a, b, c, d = W
        if a * b * c * d == 1: continue
        if z in RG.quad_ext(*W): out.append(W)
    return out
rows = [json.loads(l) for l in open("/home/user/Agentic_maths/results/P02/public/almost_septuples_public.jsonl") if l.strip()]
tally = collections.Counter(); detail = []
for r in rows:
    Q = [F(v) for v in r["quintuple"]]; x, y = F(r["x"]), F(r["y"])
    d = {z: (R4(Q, z), R5(Q, z)) for z in (x, y)}
    irregular = [z for z in (x, y) if not d[z][0] and not d[z][1]]
    typeA = any(len(set(W1) & set(W2)) == 3 for W1 in d[x][1] for W2 in d[y][1] if set(W1) != set(W2))
    typeB = (bool(d[x][0]) and bool(d[y][1])) or (bool(d[y][0]) and bool(d[x][1]))
    same_quad = any(set(W1) == set(W2) for W1 in d[x][1] for W2 in d[y][1])
    tag = ("A" if typeA else "") + ("B" if typeB else "") + ("-irregular%d" % len(irregular) if irregular else "") + ("-sameQ" if same_quad else "")
    tag = tag or "neither"
    tally[tag] += 1
    detail.append({"id": r["id"], "tag": tag, "src": r.get("sources", r.get("source", ""))[:1] if isinstance(r.get("sources"), list) else str(r.get("source", ""))[:60],
                   "x_R4": len(d[x][0]), "x_R5": len(d[x][1]), "y_R4": len(d[y][0]), "y_R5": len(d[y][1])})
print(json.dumps(dict(tally), indent=0))
for t in detail:
    if t["tag"] not in ("A", "B", "AB"): print(t)
json.dump(detail, open(__file__.replace(".py", ".json"), "w"), indent=0)

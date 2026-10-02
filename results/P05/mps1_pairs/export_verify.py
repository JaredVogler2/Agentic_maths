"""Export every {2,3}-cover found by the scans to certs/n{n}.json ([residue, modulus] format), and check each one
against the literal definition, independently of pairs.py: exact cover of [1,n], distinct moduli, every class has
2 or 3 points, minimum modulus >= (n+1)/4."""
import json, glob, os
os.makedirs("certs", exist_ok=True)
best = {}
for f in sorted(glob.glob("scan23_*.jsonl")) + sorted(glob.glob("rerun_*.jsonl")):
    for l in open(f):
        d = json.loads(l)
        if d["status"] in ("OPTIMAL", "FEASIBLE") and d["classes"]:
            best[d["n"]] = d
ok = 0
for n, d in sorted(best.items()):
    classes = [[c[0], c[1] - c[0]] for c in d["classes"]]          # residue = first point, modulus = gap
    hits = [0] * (n + 1); mods = [m for _, m in classes]
    assert len(set(mods)) == len(mods), n
    for a, m in classes:
        pts = [x for x in range(1, n + 1) if (x - a) % m == 0]
        assert len(pts) in (2, 3), (n, a, m)
        for x in pts: hits[x] += 1
    assert all(hits[x] == 1 for x in range(1, n + 1)), n
    assert 4 * min(mods) >= n + 1, n
    json.dump({"n": n, "classes": sorted(classes, key=lambda c: c[1]), "min_modulus": min(mods),
               "max_hits": 3, "source": "CP-SAT, results/P05/mps1_pairs"}, open(f"certs/n{n:03d}.json", "w"))
    ok += 1
print("exported and checked", ok, "covers:", sorted(best))

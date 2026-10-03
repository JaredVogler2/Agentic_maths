#!/usr/bin/env python3
"""Pick spot-check certificates from the exact grid results for the independent verifier.

For each results file: the 8 (C)-true points with the smallest positive minimum Delta and 4 tie points (Delta = 0
somewhere) -> 'box_optimal' on an 8x8 box; 8 (C)-false points whose first violation has n1 + n2 <= 14 -> 'violation'
at that state. Points are chosen deterministically (sorted), so the file is reproducible.
Usage: python3 make_spot_certificates.py ../work/A1_exact_dp/results/G_N80_L800.jsonl [...] > grid_spot_certificates.json
"""
import json, sys

certs = []
for path in sys.argv[1:]:
    recs = [json.loads(l) for l in open(path)]
    case = recs[0]["case"]
    ct = [r for r in recs if r["C1"] and r["C2"]]
    pos = sorted((r for r in ct if r["min_delta"] > 0), key=lambda r: (r["min_delta"], r["key"]))[:8]
    ties = sorted((r for r in ct if r["n_zero"] > 0), key=lambda r: r["key"])[:4]
    for r in pos + ties:
        certs.append(dict(name="%s %s (C true, min Delta %.3e)" % (case, r["kind"], r["min_delta"]),
                          params=r["params"], kind="box_optimal", box=[8, 8], expect_C=[True, True]))
    cf = [r for r in recs if r["first_neg"] and sum(r["first_neg"]) <= 14 and not (r["C1"] and r["C2"])]
    cf = sorted(cf, key=lambda r: (-sum(r["first_neg"]), r["key"]))[:8]
    for r in cf:
        certs.append(dict(name="%s %s (C false: C1=%s C2=%s)" % (case, r["kind"], r["C1"], r["C2"]),
                          params=r["params"], kind="violation", state=r["first_neg"],
                          expect_C=[r["C1"], r["C2"]]))
json.dump(certs, sys.stdout, indent=1)

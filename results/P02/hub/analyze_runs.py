#!/usr/bin/env python3
"""Aggregate the per-hub records of hub-search driver runs (results/P02/hub/runs/<run>/hubs/*.json).

    python3 results/P02/hub/analyze_runs.py [RUN ...]        # default: every run
    -> results/P02/hub/summary_<runs>.json and a printed table

For every run: hubs done / timed out / failed, points, pairs sieved, edges (R-edges and other),
K3 / K4-minus-edge / K4 / quintuple_multi counts, and the objects that are new relative to known.py
and to the corpus stores (split into DKMS 3-cycles of an order-3 R and the rest).  Every "other"
(non-R) edge {u, v} is a quintuple T + {u, v}; the script reports how many of them lie inside a
sextuple found on the same hub (K3), inside a known.py object, or in neither ("isolated").
"""
import glob
import json
import os
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from src.p02 import corpus as C  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"


def main(argv):
    runs = argv or sorted(os.path.basename(p) for p in glob.glob(str(HUB / "runs" / "*")))
    K = C.known_index()
    known_sets = set()
    for key in list(K.sextuples) + list(K.almost):
        known_sets.add(frozenset(C.parse_key(key)))
    out = {"runs": {}}
    for run in runs:
        d = HUB / "runs" / run
        try:
            state = json.loads((d / "state.json").read_text())
        except OSError:
            continue
        st = Counter(v["status"] for v in state.get("status", {}).values())
        agg = Counter()
        ranks = Counter()
        radii = []
        new_objs = []
        other_edges = []
        rchecks = [0, 0]
        timing = Counter()
        for f in sorted(glob.glob(str(d / "hubs" / "*.json"))):
            r = json.loads(open(f).read())
            agg["hubs"] += 1
            agg["certified"] += bool(r["certified"])
            ranks[r["rank"]] += 1
            agg["points"] += r["n_points"]
            agg["pairs"] += r["sieve"].get("pairs_total", 0) or 0
            agg["survivors"] += r["sieve"].get("survivors", 0) or 0
            agg["edges"] += r["edges"]["n"]
            agg["R_edges"] += r["edges"]["R_edges"]
            agg["other_edges"] += r["edges"]["other"]
            agg["zero_square_edges"] += r["edges"]["zero_square"]
            for k, v in r["counts"].items():
                agg[k] += v
            rchecks[0] += r["checks"]["R_pairs"]["predicted"]
            rchecks[1] += r["checks"]["R_pairs"]["confirmed"]
            for k, v in r["timing"].items():
                if isinstance(v, (int, float)):
                    timing[k] += v
            if r["certified"] and isinstance(r["coverage_radius"], (int, float)):
                radii.append((r["coverage_radius"], r["rank"], r["hub"]))
            T = set(C.fracs(r["hub"]))
            sext_sets = [frozenset(C.fracs(o["elements"])) for o in r["objects"]["sextuples"]]
            for kind, lst in r["objects"].items():
                for o in lst:
                    if not o.get("verification", {}).get("ok"):
                        agg["objects_not_verified"] += 1
                    # new relative to the corpus, or (sextuples, almost-septuples, septuples) not in known.py
                    if (not o.get("in_corpus", True)) or (kind != "quintuples_multi" and o.get("known_as") is None):
                        new_objs.append({"run": run, "hub": r["hub"], "kind": kind,
                                         "in_corpus": o.get("in_corpus"), "known_as": o.get("known_as"),
                                         "order3_R_cycle": o.get("order3_R_cycle", False),
                                         "max_height": o.get("max_height"),
                                         "elements": o.get("elements") or [o.get("quintuple"), o.get("x"), o.get("y")],
                                         "verified": o.get("verification", {}).get("ok"),
                                         "corpus": o.get("corpus")})
            for e in r["edges"]["other_list"]:
                u, v = Fraction(e["u"]["x"]), Fraction(e["v"]["x"])
                q = frozenset(T | {u, v})
                in_hub = any(q <= s for s in sext_sets)
                in_known = any(q <= s for s in known_sets)
                other_edges.append({"hub": r["hub"], "u": e["u"]["x"], "v": e["v"]["x"],
                                    "heights": [e["u"]["height"], e["v"]["height"]],
                                    "in_hub_sextuple": in_hub, "in_known_object": in_known})
        iso = [e for e in other_edges if not e["in_hub_sextuple"] and not e["in_known_object"]]
        radii.sort()
        out["runs"][run] = {
            "status": dict(st), "hubs_with_record": agg["hubs"], "params": state.get("params"),
            "totals": dict(agg), "ranks": {str(k): v for k, v in sorted(ranks.items(), key=lambda t: str(t[0]))},
            "R_pairs_predicted_confirmed": rchecks,
            "coverage_radius_min_median_max": ([radii[0][0], radii[len(radii) // 2][0], radii[-1][0]]
                                               if radii else None),
            "timing_seconds": {k: round(v, 1) for k, v in timing.items()},
            "new_objects": new_objs,
            "new_objects_by_kind": {"%s | %s | %s" % k: v for k, v in Counter(
                (o["kind"], "in corpus before" if o["in_corpus"] else "NOT in corpus before",
                 "DKMS 3-cycle" if o["order3_R_cycle"] else "not a DKMS 3-cycle")
                for o in new_objs).most_common()},
            "other_edges": len(other_edges),
            "other_edges_in_hub_sextuple": sum(e["in_hub_sextuple"] for e in other_edges),
            "other_edges_in_known_object": sum(e["in_known_object"] for e in other_edges),
            "other_edges_isolated": iso,
        }
        t = out["runs"][run]
        print("run %s: status %s; %d records, %d certified; points %d; pairs %.3g; edges %d (%d R, %d other,"
              " %d isolated); K3 %d, K4-e %d, K4 %d, multi %d; R-pairs %d/%d; objects not in known.py or not in"
              " the corpus before: %s"
              % (run, t["status"], agg["hubs"], agg["certified"], agg["points"], agg["pairs"], agg["edges"],
                 agg["R_edges"], agg["other_edges"], len(iso), agg["K3"], agg["K4_minus_edge"], agg["K4"],
                 agg["quintuple_multi"], rchecks[1], rchecks[0], t["new_objects_by_kind"]))
    name = "summary_%s.json" % ("_".join(runs) if len(runs) <= 3 else "all")
    C.atomic_write(HUB / name, (json.dumps(out, indent=1, default=str) + "\n").encode())
    print("wrote", HUB / name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

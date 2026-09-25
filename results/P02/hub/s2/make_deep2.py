#!/usr/bin/env python3
"""Hub lists of the deepening step of campaign s2 ("the most productive hubs"), from the per-hub records.

    python3 results/P02/hub/s2/make_deep2.py [--top 4]   # -> results/P02/hub/s2/hubs_deep2_r4.jsonl, hubs_deep2_r5.jsonl

Productivity of a hub = its best record over both campaigns (every run except the order-4 runs, whose graphs
are unions of R-4-cycles): (number of K4-e, number of K3, number of non-R edges), compared in that order.
The `--top` most productive hubs of certified rank 4-6 are split by rank: rank 4 -> hubs_deep2_r4.jsonl
(run with N = 3e5), rank 5-6 -> hubs_deep2_r5.jsonl (N = 5e5).  Each line carries the productivity and the
largest radius reached before.
"""
import argparse
import glob
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from src.p02 import corpus as C  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"
S2 = HUB / "s2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=4)
    a = ap.parse_args()
    best = {}
    for f in sorted(glob.glob(str(HUB / "runs" / "*" / "hubs" / "*.json"))):
        run = Path(f).parent.parent.name
        if "o4" in run or run == "order4":
            continue
        r = json.loads(Path(f).read_text())
        if not r.get("certified"):
            continue
        score = (r["counts"]["K4_minus_edge"], r["counts"]["K3"], r["edges"]["other"])
        rad = r["coverage_radius"]
        b = best.get(r["hub_id"])
        if b is None:
            b = best[r["hub_id"]] = {"hub": r["hub"], "hub_id": r["hub_id"], "rank": r["rank"],
                                     "regulator": r["regulator"], "torsion": r["torsion_structure"],
                                     "score": score, "max_radius": rad, "runs": []}
        b["score"] = max(b["score"], score)
        if isinstance(rad, (int, float)) and math.isfinite(rad):
            b["max_radius"] = max(b["max_radius"], rad)
        b["runs"].append(run)
    cands = [b for b in best.values() if 4 <= b["rank"] <= 6]
    cands.sort(key=lambda b: (tuple(-x for x in b["score"]), b["max_radius"]))
    top = cands[:a.top]
    for name, sel in (("deep2_r4", [b for b in top if b["rank"] == 4]),
                      ("deep2_r5", [b for b in top if b["rank"] >= 5])):
        meta = {"type": "hub_list_meta", "created_utc": C.utc_now(), "campaign": "s2", "list": name,
                "description": "the most productive hubs (K4-e, K3, non-R edges) of certified rank %s"
                               % ("4" if name.endswith("r4") else "5-6"), "count": len(sel)}
        rows = [dict(b, score=list(b["score"]), tier=0) for b in sel]
        p = S2 / ("hubs_%s.jsonl" % name)
        C.atomic_write(p, ("\n".join(json.dumps(x, separators=(",", ":")) for x in [meta] + rows) + "\n").encode())
        print("wrote %s: %s" % (p.relative_to(REPO), [(b["hub_id"], b["rank"], b["score"], round(b["max_radius"], 1))
                                                     for b in sel]))
    print("next candidates:", [(b["hub_id"], b["rank"], b["score"], round(b["max_radius"], 1)) for b in cands[a.top:a.top + 8]])
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Marginal value of a larger radius (read-only; writes radius_gain.json).

The miner's triple choice is a deterministic function of the unit's tuple and the engine settings, and the
searches `main` (radii 150 / 120 at level 0) and `typeab` (600 / 480 at level 0, 1200 / 960 at level 1, ...)
use the same engine settings.  So a unit processed by both runs on the same curve, and the extension sets
nest: every extension with canonical height <= the smaller radius must appear in both.  For every unit key
processed by both searches (or by one search at two levels) this script compares the engine's extension
sets and lists the extensions found only at the larger radius, with their heights.
"""
import json
from collections import defaultdict
from pathlib import Path

GATE = Path(__file__).resolve().parent
R = GATE.parent


def main():
    by_key = defaultdict(list)
    with open(R / "ledger.jsonl") as fh:
        for line in fh:
            try:
                x = json.loads(line)
            except ValueError:
                continue
            if x.get("outcome") != "ok" or not x.get("certified") or x.get("radius") is None:
                continue
            by_key[(x["type"], x["key"])].append(x)
    out = {"pairs": 0, "by_type": {}, "gains": [], "inconsistent": []}
    for (t, key), xs in by_key.items():
        if len(xs) < 2:
            continue
        xs.sort(key=lambda x: x["radius"])
        lo, hi = xs[0], xs[-1]
        if hi["radius"] <= lo["radius"]:
            continue
        if lo.get("curve") != hi.get("curve"):
            out["inconsistent"].append({"key": key, "type": t, "why": "different curves", "lo": lo["uid"], "hi": hi["uid"]})
            continue
        e_lo = {e[0]: e[1] for e in lo.get("extensions") or []}
        e_hi = {e[0]: e[1] for e in hi.get("extensions") or []}
        # nesting: every low-radius extension must be in the high-radius set
        miss = [x for x in e_lo if x not in e_hi]
        if miss:
            out["inconsistent"].append({"key": key, "type": t, "why": "not nested", "missing": miss,
                                        "lo": lo["uid"], "hi": hi["uid"]})
        # extensions of the high-radius set with height <= low radius must be in the low set
        miss2 = [x for x, h in e_hi.items() if h <= lo["radius"] * (1 - 1e-9) and x not in e_lo]
        if miss2:
            out["inconsistent"].append({"key": key, "type": t, "why": "coverage", "missing": miss2,
                                        "lo": lo["uid"], "hi": hi["uid"]})
        gained = {x: h for x, h in e_hi.items() if x not in e_lo}
        d = out["by_type"].setdefault("%s %g->%g" % (t, lo["radius"], hi["radius"]),
                                      {"units": 0, "units_gaining": 0, "extensions_gained": 0,
                                       "points_lo": 0, "points_hi": 0, "seconds_lo": 0.0, "seconds_hi": 0.0,
                                       "edges_lo": 0, "edges_hi": 0})
        d["units"] += 1
        d["units_gaining"] += bool(gained)
        d["extensions_gained"] += len(gained)
        d["points_lo"] += lo.get("points") or 0
        d["points_hi"] += hi.get("points") or 0
        d["seconds_lo"] += lo.get("seconds") or 0.0
        d["seconds_hi"] += hi.get("seconds") or 0.0
        d["edges_lo"] += len(lo.get("edges") or [])
        d["edges_hi"] += len(hi.get("edges") or [])
        out["pairs"] += 1
        if gained:
            out["gains"].append({"type": t, "key": key, "lo": [lo["uid"], lo["radius"]], "hi": [hi["uid"], hi["radius"]],
                                 "rank": hi.get("rank"), "gained": gained, "edges_lo": lo.get("edges"),
                                 "edges_hi": hi.get("edges")})
    for d in out["by_type"].values():
        d["seconds_lo"] = round(d["seconds_lo"], 1)
        d["seconds_hi"] = round(d["seconds_hi"], 1)
    (GATE / "radius_gain.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"pairs": out["pairs"], "by_type": out["by_type"], "gains": len(out["gains"]),
                      "inconsistent": out["inconsistent"][:10]}, indent=1))


if __name__ == "__main__":
    main()

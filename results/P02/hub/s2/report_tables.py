#!/usr/bin/env python3
"""Markdown tables for research/P02_HUB_SEARCH.md from results/P02/hub/s2/{summary_s2.json, hub_table.tsv}.

    python3 results/P02/hub/s2/report_tables.py > /tmp/tables.md

Prints: the per-run table, the per-class edges-vs-height tables, and the per-hub appendix table.
"""
import csv
import json
import math
import sys
from pathlib import Path

S2 = Path(__file__).resolve().parent


def f(x, nd=1):
    if x is None or x == "":
        return "–"
    if isinstance(x, str):
        try:
            x = float(x)
        except ValueError:
            return x
    if isinstance(x, float) and not math.isfinite(x):
        return "∞"
    if isinstance(x, float):
        return ("%%.%df" % nd) % x
    return str(x)


def main():
    s = json.loads((S2 / "summary_s2.json").read_text())
    rows = list(csv.DictReader(open(S2 / "hub_table.tsv"), delimiter="\t"))
    print("### per run\n")
    print("| run | hubs | certified | ranks | points | pairs sieved | edges R / other | K3 | K4−e | K4 | multi | "
          "radius min / median / max | gain vs campaign 1 (min / median / max) | hub s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for run, v in s["runs"].items():
        t = v["totals"]
        rr = v["radius_min_median_max"]
        g = v["radius_gain_vs_first_campaign_min_median_max"]
        print("| `%s` | %d | %d | %s | %s | %.3g | %s / %s | %d | %d | %d | %d | %s | %s | %.0f |"
              % (run, t.get("hubs", 0), t.get("certified", 0),
                 ", ".join("%s: %s" % kv for kv in v["ranks"].items()), format(t.get("points", 0), ","),
                 t.get("pairs", 0), format(t.get("R_edges", 0), ","), t.get("other_edges", 0), t.get("K3", 0),
                 t.get("K4_minus_edge", 0), t.get("K4", 0), t.get("quintuple_multi", 0),
                 " / ".join(f(x) for x in rr) if rr else "–",
                 " / ".join(f(x, 2) for x in g) if g else "–", v["hub_seconds_sum"]))
    print("\n### edges vs height (absolute bins of the larger end's canonical height)\n")
    for cls, sh in s["edges_vs_height"]["absolute"].items():
        if not cls.startswith("rank") and cls != "all":
            continue
        print("\n%s\n" % cls)
        print("| ĥ bin | points | R-edges | non-R edges | pairs (larger end in bin) | non-R per 10⁹ pairs | R-edges per point |")
        print("|---|---|---|---|---|---|---|")
        for b in sh:
            print("| [%s, %s) | %s | %s | %d | %.3g | %s | %s |"
                  % (b["bin"][0], b["bin"][1], format(b["points"], ","), format(b["R_edges"], ","),
                     b["other_edges"], b["pairs"], f(b["other_per_1e9_pairs"], 3), f(b["R_per_point"], 3)))
    print("\n### per hub\n")
    print("| run | hub id | hub | r | Reg | tors | N | B (campaign 1 → s2) | R / other edges | K3 | K4−e | max deg | s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | `%s` | {%s} | %s | %s | %s | %s | %s → %s | %s / %s | %s | %s | %s | %s |"
              % (r["run"].replace("s2_", ""), r["hub_id"], r["hub"].replace(" ", ", "), r["rank"],
                 f(r["regulator"]), r["torsion"], r["N"], f(r["prev_radius"]), f(r["radius"]), r["R_edges"],
                 r["other_edges"], r["K3"], r["K4e"], r["max_degree"], f(r["seconds"], 0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

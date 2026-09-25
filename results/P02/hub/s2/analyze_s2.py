#!/usr/bin/env python3
"""Analysis of the second hub-search campaign (runs s2_*), with the first campaign for comparison.

    python3 results/P02/hub/s2/analyze_s2.py            # -> results/P02/hub/s2/{summary_s2.json, hub_table.tsv,
                                                         #    edges_vs_height.json, summary_combined.json}

Reads only the per-hub records results/P02/hub/runs/<run>/hubs/<hub_id>.json, their graph sidecars
(<hub_id>.graph.json.gz: every point as [v, t, hhat], every edge as [i, j, zero_square, R_edge]),
results/P02/hub/s2/cpu_log.jsonl and the corpus stores (through ../analyze_runs.py, which is reused for the
novelty, non-R edge and store bookkeeping).  Writes nothing outside results/P02/hub/s2/.

Sections of summary_s2.json:
  runs            per s2 run: hubs, certified, points, edges (R / other), K3, K4-e, K4, multi, radius range,
                  seconds, and the first campaign's radius for the same hubs (gain factor)
  objects         distinct sextuples / almost-septuples / septuples / quintuple_multi over the s2 runs with
                  their novelty (known.py, corpus before the hub ran) and the verifier verdicts recorded by
                  the hub runs; every almost-septuple with xy+1 and its local-square depth (the number of the
                  first 40 odd primes l, l not dividing num*den, at which xy+1 is a nonzero square mod l)
  closeness       per hub the largest number of edges among 4 vertices (6 = K4, 5 = K4-e), and the 4-sets
                  with 4 edges that are not "a triangle plus a pendant R-edge" (C4s and paws with a non-R
                  pendant), from the graph sidecars
  edges_vs_height edges by the larger canonical height of their two ends, in absolute bins and in bins
                  relative to the hub's radius (graph sidecars), with points per bin and non-R edge rates
  cpu             cpu_log.jsonl totals (driver + every hub process, hubsieve and verifier it waited for)
"""
import csv
import glob
import gzip
import json
import math
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "results" / "P02" / "hub"))
from src.p02 import corpus as C  # noqa: E402
import analyze_runs as AR  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"
S2 = HUB / "s2"
FIRST = ["tier01", "corpus", "deep", "tier01u", "order4"]
ABS_BINS = [0, 25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400]
REL_BINS = [i / 10 for i in range(11)]
ODD_PRIMES = [p for p in range(3, 400) if all(p % d for d in range(2, int(p ** 0.5) + 1))][:40]


def s2_runs():
    return sorted(os.path.basename(p) for p in glob.glob(str(HUB / "runs" / "s2_*")))


def records(run):
    for f in sorted(glob.glob(str(HUB / "runs" / run / "hubs" / "*.json"))):
        yield Path(f), json.loads(Path(f).read_text())


def first_campaign_records():
    """hub_id -> [(run, radius, n_points, R_edges, other_edges, K3, K4-e)] of the certified first-campaign records."""
    out = defaultdict(list)
    for run in FIRST:
        for _, r in records(run):
            rad = r.get("coverage_radius")
            if r.get("certified") and isinstance(rad, (int, float)) and math.isfinite(rad):
                out[r["hub_id"]].append((run, rad, r["n_points"], r["edges"]["R_edges"], r["edges"]["other"],
                                         r["counts"]["K3"], r["counts"]["K4_minus_edge"]))
    return out


def order4_search_records():
    """hub_id -> (radius, coset points visited, cycles tested, degenerate cycles) of results/P02/order4/search."""
    out = {}
    for f in glob.glob(str(REPO / "results" / "P02" / "order4" / "search" / "*.json")):
        s = json.loads(Path(f).read_text())
        rad = s.get("coverage_radius")
        if isinstance(rad, (int, float)) and math.isfinite(rad):
            en = s.get("enumeration") or {}
            vis = sum(a.get("visited", 0) for a in (en.get("attempts") or [])[-1:])
            st = s.get("stats") or {}
            out[s["id"]] = (rad, vis, st.get("tested"), st.get("degenerate"), st.get("cycles"))
    return out


def first_campaign_radius():
    """hub_id -> the largest certified coverage radius of the hub in the first campaign (+ run)."""
    out = {}
    for run in FIRST:
        for _, r in records(run):
            rad = r.get("coverage_radius")
            if r.get("certified") and isinstance(rad, (int, float)):
                if r["hub_id"] not in out or rad > out[r["hub_id"]][0]:
                    out[r["hub_id"]] = (rad, run, r["n_points"])
    return out


def local_square_depth(q: Fraction) -> int:
    """Number of the first 40 odd primes l (l not dividing num*den) at which q is a nonzero square mod l."""
    n, d = q.numerator, q.denominator
    k = 0
    for l in ODD_PRIMES:
        if (n * d) % l == 0:
            continue
        if pow((n * d) % l, (l - 1) // 2, l) == 1:
            k += 1
    return k


def bin_index(x, bins):
    for i in range(len(bins) - 1):
        if bins[i] <= x < bins[i + 1]:
            return i
    return len(bins) - 2 if x >= bins[-1] else 0


def graph_stats(gpath: Path, radius, check_radii=()):
    """Edges and points of one hub by height; the densest 4-sets; counts at the radii check_radii
    (points, R-edges and non-R edges with both ends <= r, 4-cycles with all four ends <= r)."""
    with gzip.open(gpath, "rt") as fh:
        g = json.load(fh)
    h = [p[-1] for p in g["points"]]
    n = len(h)
    ab = {"points": [0] * (len(ABS_BINS) - 1), "R": [0] * (len(ABS_BINS) - 1), "other": [0] * (len(ABS_BINS) - 1),
          "pairs": [0] * (len(ABS_BINS) - 1)}
    rb = {"points": [0] * 10, "R": [0] * 10, "other": [0] * 10, "pairs": [0] * 10}
    rad = radius if isinstance(radius, (int, float)) and radius > 0 and math.isfinite(radius) else max(h + [1.0])
    for x in h:
        ab["points"][bin_index(x, ABS_BINS)] += 1
        rb["points"][min(9, int(10 * x / rad))] += 1
    # pairs of this hub's points whose larger end lies in the bin
    for d in (ab, rb):
        cum = 0
        for i, npts in enumerate(d["points"]):
            d["pairs"][i] = (cum + npts) * (cum + npts - 1) // 2 - cum * (cum - 1) // 2
            cum += npts
    adj = defaultdict(set)
    adjR = defaultdict(set)
    other = []
    for i, j, zs, r in g["edges"]:
        m = max(h[i], h[j])
        key = "R" if r else "other"
        ab[key][bin_index(m, ABS_BINS)] += 1
        rb[key][min(9, int(10 * m / rad))] += 1
        adj[i].add(j)
        adj[j].add(i)
        if r:
            adjR[i].add(j)
            adjR[j].add(i)
        else:
            other.append((i, j))
    # The densest 4-sets.  A 4-set with >= 4 edges is a K4 (6), a K4-e (5), a C4 or a paw (triangle +
    # pendant edge).  Triangles: every edge's common neighbours.  C4 (induced or not): through a non-R
    # edge, by the 3-paths joining its ends; or of R-edges only (possible only when 4R = O or for special
    # points), by the common R-neighbours of the two R-neighbours of a vertex.
    tri = set()
    for a in adj:
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[a] & adj[b]:
                if c > b:
                    tri.add((a, b, c))
    c4s = set()
    for u, v in other:
        for w in adj[u] - {v}:
            for z in adj[w] - {u, v}:
                if v in adj[z]:
                    c4s.add(frozenset((u, v, w, z)))
    for a in adjR:
        nb = sorted(adjR[a])
        for b, d in combinations(nb, 2):
            for c in (adjR[b] & adjR[d]) - {a}:
                c4s.add(frozenset((a, b, c, d)))
    # a C4 is a 4-set whose 4 cycle edges exist; drop those with 5 or 6 edges (they are K4-e / K4)
    def nedges(s):
        s = sorted(s)
        return sum(1 for x, y in combinations(s, 2) if y in adj[x])
    k4e = k4 = 0
    c4_only = 0
    c4_max = []
    for s in c4s:
        k = nedges(s)
        if k == 4:
            c4_only += 1
            c4_max.append(max(h[v] for v in s))
    at = {}
    for r in check_radii:
        # no tolerance: the earlier record kept exactly the points of height <= its radius (hub.collect_points:
        # radius = min(B, h_(N+1) (1 - 1e-9)) and the kept points are those below h_(N+1)); the heights are
        # the same floats (same generators and height matrix)
        lim = r
        at[str(r)] = {"points": sum(1 for x in h if x <= lim),
                      "R_edges": sum(1 for i, j, zs, rr in g["edges"] if rr and max(h[i], h[j]) <= lim),
                      "other_edges": sum(1 for i, j, zs, rr in g["edges"] if not rr and max(h[i], h[j]) <= lim),
                      "C4": sum(1 for m in c4_max if m <= lim)}
    quads = set()
    for t in tri:
        for x in t:
            for y in adj[x] - set(t):
                quads.add(frozenset(t + (y,)))
    paw_R = paw_nonR = 0
    for s in quads:
        k = nedges(s)
        if k == 6:
            k4 += 1
        elif k == 5:
            k4e += 1
        elif k == 4:
            # the pendant edge joins the degree-1 vertex to the triangle
            leaf = [v for v in s if len(adj[v] & s) == 1][0]
            if (adjR[leaf] & s):
                paw_R += 1
            else:
                paw_nonR += 1
    best = 6 if k4 else 5 if k4e else 4 if (c4_only or paw_R or paw_nonR) else (3 if tri or len(adj) else 0)
    return {"n": n, "abs": ab, "rel": rb, "at_radius": at, "max_edges_in_4set": best, "triangles": len(tri), "K4e_4sets": k4e // 1,
            "K4_4sets": k4, "C4": c4_only, "paw_R_pendant": paw_R, "paw_nonR_pendant": paw_nonR}


def main():
    runs = s2_runs()
    prev = first_campaign_radius()
    prev_recs = first_campaign_records()
    o4rec = order4_search_records()
    nesting = []
    out = {"runs": {}, "objects": {}, "closeness": {}, "edges_vs_height": {}, "cpu": {}}
    rows = []
    sext, almost, sept, multi = {}, {}, {}, {}
    agg_abs = defaultdict(lambda: {"points": [0] * (len(ABS_BINS) - 1), "R": [0] * (len(ABS_BINS) - 1),
                                   "other": [0] * (len(ABS_BINS) - 1), "pairs": [0] * (len(ABS_BINS) - 1)})
    agg_rel = defaultdict(lambda: {"points": [0] * 10, "R": [0] * 10, "other": [0] * 10, "pairs": [0] * 10})
    close_rows = []
    for run in runs:
        tot = Counter()
        radii, gains, secs = [], [], []
        ranks = Counter()
        for path, r in records(run):
            hid = r["hub_id"]
            tot["hubs"] += 1
            tot["certified"] += bool(r["certified"])
            tot["points"] += r["n_points"]
            tot["edges"] += r["edges"]["n"]
            tot["R_edges"] += r["edges"]["R_edges"]
            tot["other_edges"] += r["edges"]["other"]
            tot["pairs"] += r["sieve"].get("pairs_total", 0) or 0
            tot["false_positives"] += r["sieve"].get("false_positives", 0) or 0
            tot["R_pred"] += r["checks"]["R_pairs"]["predicted"]
            tot["R_conf"] += r["checks"]["R_pairs"]["confirmed"]
            smp = r["checks"].get("random_sample") or {}
            tot["sample_pairs"] += smp.get("pairs", 0) or 0
            tot["sample_true"] += smp.get("true", 0) or 0
            tot["sample_dropped"] += smp.get("dropped_by_sieve", 0) or 0
            tot["a2_violation"] += bool(r.get("a2_violation"))
            for k, v in r["counts"].items():
                tot[k] += v
            ranks[r["rank"]] += 1
            ts = r["timing"].get("total_seconds") or 0
            secs.append(ts)
            rad = r["coverage_radius"]
            p = prev.get(hid)
            gain = (rad / p[0]) if (p and isinstance(rad, (int, float)) and p[0] and math.isfinite(p[0])
                                    and math.isfinite(rad)) else None
            if isinstance(rad, (int, float)):
                radii.append(rad)
            if gain:
                gains.append(gain)
            degs = [int(k) for k, v in (r.get("degree_histogram") or {}).items() if v]
            row = {"run": run, "hub_id": hid, "hub": " ".join(r["hub"]), "rank": r["rank"],
                   "regulator": round(r["regulator"], 3), "torsion": "x".join(map(str, r["torsion_structure"])),
                   "certified": r["certified"], "N": r["n_points"],
                   "radius": None if rad is None else (round(rad, 2) if math.isfinite(rad) else "inf"),
                   "max_point_height": round(r.get("max_point_height") or 0, 2),
                   "prev_radius": None if not p else (round(p[0], 2) if math.isfinite(p[0]) else "inf"),
                   "prev_run": None if not p else p[1],
                   "R_edges": r["edges"]["R_edges"], "other_edges": r["edges"]["other"],
                   "K3": r["counts"]["K3"], "K4e": r["counts"]["K4_minus_edge"], "K4": r["counts"]["K4"],
                   "multi": r["counts"]["quintuple_multi"], "max_degree": max(degs) if degs else 0,
                   "max_nonR_edge_height": round(max([max(e["u"]["height"], e["v"]["height"])
                                                      for e in r["edges"]["other_list"]] or [0.0]), 2),
                   "seconds": round(ts, 1), "mw_seconds": round(r["timing"].get("mw_seconds") or 0, 1)}
            gpath = path.with_suffix(".graph.json.gz")
            if gpath.exists():
                pr = prev_recs.get(hid, [])
                o4 = o4rec.get(hid)
                radii_chk = [x[1] for x in pr] + ([o4[0]] if o4 else [])
                gs = graph_stats(gpath, rad, radii_chk)
                for x in pr:
                    a = gs["at_radius"][str(x[1])]
                    # objects of the s2 record inside the smaller ball
                    k3 = sum(1 for o in r["objects"]["sextuples"] if o["max_height"] <= x[1])
                    k4e = sum(1 for o in r["objects"]["almost_septuples"] if o["max_height"] <= x[1])
                    ok = (a["points"] == x[2] and a["R_edges"] == x[3] and a["other_edges"] == x[4]
                          and k3 == x[5] and k4e == x[6])
                    nesting.append({"run": run, "hub_id": hid, "vs": x[0], "radius": x[1],
                                    "points": [x[2], a["points"]], "R_edges": [x[3], a["R_edges"]],
                                    "other_edges": [x[4], a["other_edges"]], "K3": [x[5], k3], "K4e": [x[6], k4e],
                                    "consistent": ok})
                if o4:
                    a = gs["at_radius"][str(o4[0])]
                    nesting.append({"run": run, "hub_id": hid, "vs": "order4 search", "radius": o4[0],
                                    "coset_points_visited_by_order4": o4[1], "points_s2": a["points"],
                                    "cycles_tested_by_order4": o4[2], "degenerate": o4[3], "C4_s2": a["C4"],
                                    "consistent": o4[2] == a["C4"]})
                cls = "rank%d" % r["rank"]
                for k in ("points", "R", "other", "pairs"):
                    for i, v in enumerate(gs["abs"][k]):
                        agg_abs[cls][k][i] += v
                        agg_abs["all"][k][i] += v
                        agg_abs[run][k][i] += v
                    for i, v in enumerate(gs["rel"][k]):
                        agg_rel[cls][k][i] += v
                        agg_rel["all"][k][i] += v
                        agg_rel[run][k][i] += v
                row.update({"max_edges_in_4set": gs["max_edges_in_4set"], "C4": gs["C4"],
                            "paw_nonR_pendant": gs["paw_nonR_pendant"]})
                close_rows.append({"run": run, "hub_id": hid, "hub": r["hub"], "rank": r["rank"],
                                   "max_edges_in_4set": gs["max_edges_in_4set"], "C4": gs["C4"],
                                   "paw_R_pendant": gs["paw_R_pendant"],
                                   "paw_nonR_pendant": gs["paw_nonR_pendant"]})
            rows.append(row)
            T = r["hub"]
            for o in r["objects"]["sextuples"]:
                e = sext.setdefault(o["key"], {"elements": o["elements"], "known_as": o.get("known_as"),
                                               "in_corpus_before": o.get("in_corpus"), "hubs": [],
                                               "verified_A_B": [], "order3_R_cycle": o.get("order3_R_cycle"),
                                               "max_height_min": o.get("max_height")})
                e["hubs"].append(hid)
                v = o.get("verification", {})
                e["verified_A_B"].append([v.get("A_ok"), v.get("B_ok"), v.get("ok")])
                e["in_corpus_before"] = e["in_corpus_before"] and o.get("in_corpus")
                e["max_height_min"] = min(e["max_height_min"], o.get("max_height"))
            for o in r["objects"]["almost_septuples"]:
                e = almost.setdefault(o["key"], {"quintuple": o["quintuple"], "x": o["x"], "y": o["y"],
                                                 "xy_plus_1": o["xy_plus_1"], "known_as": o.get("known_as"),
                                                 "in_corpus_before": o.get("in_corpus"), "hubs": [],
                                                 "verified_A_B": [], "max_height": []})
                e["hubs"].append(hid)
                e["max_height"].append(round(o.get("max_height"), 3))
                v = o.get("verification", {})
                e["verified_A_B"].append([v.get("A_ok"), v.get("B_ok"), v.get("ok")])
            for o in r["objects"]["septuples"]:
                sept.setdefault(o["key"], {"elements": o["elements"], "hubs": [], "verification": []})
                sept[o["key"]]["hubs"].append(hid)
                sept[o["key"]]["verification"].append(o.get("verification"))
            for o in r["objects"]["quintuples_multi"]:
                multi.setdefault(o["key"], {"quintuple": o["quintuple"], "extensions": o["extensions"],
                                            "hubs": []})["hubs"].append(hid)
        radii.sort()
        gains.sort()
        out["runs"][run] = {"totals": dict(tot), "ranks": dict(sorted(ranks.items())),
                            "radius_min_median_max": [radii[0], radii[len(radii) // 2], radii[-1]] if radii else None,
                            "radius_gain_vs_first_campaign_min_median_max":
                                [gains[0], gains[len(gains) // 2], gains[-1]] if gains else None,
                            "hub_seconds_sum": round(sum(secs), 1),
                            "hub_seconds_max": round(max(secs), 1) if secs else None}
    for e in almost.values():
        q = Fraction(e["xy_plus_1"])
        e["xy_plus_1_local_square_depth_40"] = local_square_depth(q)
    out["objects"] = {
        "sextuples_distinct": len(sext),
        "sextuples_known_py": sum(1 for e in sext.values() if e["known_as"]),
        "sextuples_in_corpus_not_known": sum(1 for e in sext.values() if not e["known_as"] and e["in_corpus_before"]),
        "sextuples_new_to_corpus": [dict(e, key=k) for k, e in sext.items() if not e["in_corpus_before"]],
        "sextuples_all": {k: {kk: e[kk] for kk in ("known_as", "in_corpus_before", "hubs", "order3_R_cycle",
                                                   "max_height_min")} for k, e in sext.items()},
        "sextuples_verification_all_ok": all(all(x[2] for x in e["verified_A_B"]) for e in sext.values()),
        "almost_septuples": {k: e for k, e in almost.items()},
        "almost_septuples_verification_all_ok": all(all(x[2] for x in e["verified_A_B"]) for e in almost.values()),
        "septuples": sept,
        "quintuples_multi": multi,
    }
    close_rows.sort(key=lambda c: (-c["max_edges_in_4set"], -c["C4"], -c["paw_nonR_pendant"]))
    out["closeness"] = {"hubs_by_max_edges_in_4set": dict(Counter(c["max_edges_in_4set"] for c in close_rows)),
                        "C4_total": sum(c["C4"] for c in close_rows),
                        "C4_hubs": [c for c in close_rows if c["C4"]][:100],
                        "paw_nonR_pendant_total": sum(c["paw_nonR_pendant"] for c in close_rows),
                        "top": close_rows[:40]}

    def shells(d, bins):
        res = []
        for i in range(len(bins) - 1):
            npts = d["points"][i]
            pairs = d["pairs"][i]     # summed over hubs: pairs of one hub's points, larger end in the shell
            res.append({"bin": [bins[i], bins[i + 1]], "points": npts, "R_edges": d["R"][i],
                        "other_edges": d["other"][i], "pairs": pairs,
                        "other_per_1e9_pairs": (1e9 * d["other"][i] / pairs) if pairs else None,
                        "R_per_point": (d["R"][i] / npts) if npts else None})
        return [s for s in res if s["points"] or s["R_edges"] or s["other_edges"]]

    out["edges_vs_height"] = {
        "note": "an edge is counted in the bin of the larger canonical height of its two ends; 'pairs' = point "
                "pairs whose larger end lies in the bin; relative bins are fractions of the hub's coverage radius",
        "absolute": {k: shells(v, ABS_BINS) for k, v in sorted(agg_abs.items())},
        "relative": {k: shells(v, REL_BINS) for k, v in sorted(agg_rel.items())},
    }
    # non-R edges by height from the records' other_list (both campaigns; no graph needed): the larger
    # canonical height of the two ends, split by whether the quintuple T + {u, v} lies in a K3 of the same hub
    def nonR_by_height(run_list):
        res = {"in_hub_K3": [0] * (len(ABS_BINS) - 1), "not_in_hub_K3": [0] * (len(ABS_BINS) - 1),
               "hubs": 0, "max_height_not_in_K3": 0.0}
        for run in run_list:
            for _, r in records(run):
                res["hubs"] += 1
                T = set(C.fracs(r["hub"]))
                ss = [frozenset(C.fracs(o["elements"])) for o in r["objects"]["sextuples"]]
                for e in r["edges"]["other_list"]:
                    m = max(e["u"]["height"], e["v"]["height"])
                    q = frozenset(T | {Fraction(e["u"]["x"]), Fraction(e["v"]["x"])})
                    k = "in_hub_K3" if any(q <= s for s in ss) else "not_in_hub_K3"
                    res[k][bin_index(m, ABS_BINS)] += 1
                    if k == "not_in_hub_K3":
                        res["max_height_not_in_K3"] = max(res["max_height_not_in_K3"], m)
        res["bins"] = ABS_BINS
        return res
    out["edges_vs_height"]["nonR_from_records_first_campaign"] = nonR_by_height(FIRST)
    out["edges_vs_height"]["nonR_from_records_s2"] = nonR_by_height(runs)
    cpu = [json.loads(l) for l in open(S2 / "cpu_log.jsonl")] if (S2 / "cpu_log.jsonl").exists() else []
    out["nesting_checks"] = {"note": "for every s2 hub with a certified record of the first campaign (or an order-4 "
                                     "search record): the s2 graph cut at the earlier radius must reproduce the earlier "
                                     "record's points, R-edges, non-R edges, K3 and K4-e exactly (for the order-4 search: "
                                     "its tested 4-cycles)",
                             "checked": len(nesting), "consistent": sum(1 for x in nesting if x["consistent"]),
                             "inconsistent": [x for x in nesting if not x["consistent"]], "rows": nesting}
    out["cpu"] = {"steps": cpu,
                  "cpu_seconds_total": round(sum(c["cpu_user_s"] + c["cpu_sys_s"] for c in cpu), 1),
                  "wall_seconds_by_lane": {ln: round(sum(c["wall_s"] for c in cpu if c["lane"] == ln), 1)
                                           for ln in sorted({c["lane"] for c in cpu})},
                  "hub_seconds_sum": round(sum(r["seconds"] for r in rows), 1)}
    # novelty / non-R edge / store bookkeeping of the first campaign's script, for the s2 runs and for all runs
    quiet = lambda s: None  # noqa: E731
    out["analyze_runs_s2"] = AR.analyze(HUB, runs, log=quiet)["all_runs"] if runs else None
    comb = AR.analyze(HUB, FIRST + runs, log=quiet)
    C.atomic_write(S2 / "summary_combined.json", (json.dumps(comb, indent=1, default=str) + "\n").encode())
    C.atomic_write(S2 / "summary_s2.json", (json.dumps(out, indent=1, default=str) + "\n").encode())
    C.atomic_write(S2 / "edges_vs_height.json", (json.dumps(out["edges_vs_height"], indent=1) + "\n").encode())
    keys = list(rows[0].keys()) if rows else []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(S2 / "hub_table.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, delimiter="\t")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    # printed digest
    for run, v in out["runs"].items():
        t = v["totals"]
        print("%-14s hubs %3d cert %3d pts %9d edges %9d (other %4d) K3 %3d K4e %2d K4 %d multi %d radius %s gain %s s %.0f"
              % (run, t.get("hubs", 0), t.get("certified", 0), t.get("points", 0), t.get("edges", 0),
                 t.get("other_edges", 0), t.get("K3", 0), t.get("K4_minus_edge", 0), t.get("K4", 0),
                 t.get("quintuple_multi", 0),
                 None if not v["radius_min_median_max"] else [round(x, 1) for x in v["radius_min_median_max"]],
                 None if not v["radius_gain_vs_first_campaign_min_median_max"] else
                 [round(x, 2) for x in v["radius_gain_vs_first_campaign_min_median_max"]], v["hub_seconds_sum"]))
    o = out["objects"]
    print("objects: %d distinct K3 (%d known.py, %d corpus, %d new to corpus); %d distinct K4-e; %d K4; %d multi"
          % (o["sextuples_distinct"], o["sextuples_known_py"], o["sextuples_in_corpus_not_known"],
             len(o["sextuples_new_to_corpus"]), len(o["almost_septuples"]), len(o["septuples"]),
             len(o["quintuples_multi"])))
    for k, e in o["almost_septuples"].items():
        print("  K4-e %s | known_as %s | hubs %d | depth %d" % (k[:60], e["known_as"], len(e["hubs"]),
                                                              e["xy_plus_1_local_square_depth_40"]))
    print("closeness:", out["closeness"]["hubs_by_max_edges_in_4set"], "C4", out["closeness"]["C4_total"],
          "paw(non-R pendant)", out["closeness"]["paw_nonR_pendant_total"])
    print("nesting checks: %d, consistent %d" % (out["nesting_checks"]["checked"], out["nesting_checks"]["consistent"]))
    for x in out["nesting_checks"]["inconsistent"][:10]:
        print("  INCONSISTENT", x)
    print("cpu:", out["cpu"]["cpu_seconds_total"], "s;", out["cpu"]["wall_seconds_by_lane"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Aggregate the per-hub records of hub-search driver runs (results/P02/hub/runs/<run>/hubs/*.json).

    python3 results/P02/hub/analyze_runs.py [RUN ...]        # default: every run
    -> results/P02/hub/summary_<runs>.json and a printed table

For every run: hubs done / timed out / failed, points, pairs sieved, edges (R-edges and other),
K3 / K4-minus-edge / K4 / quintuple_multi counts, and the objects that are new relative to known.py
and to the corpus stores (split into DKMS 3-cycles of an order-3 R and the rest).  Every "other"
(non-R) edge {u, v} is a quintuple T + {u, v}; the script reports how many of them lie inside a
sextuple found on the same hub (K3), inside a known.py object, or in neither ("isolated").

Edges and quintuples are counted separately.  One quintuple is seen as an edge from each of its
sub-triples that was run as a hub, so the edge counts are sums over hubs and the "distinct" counts
are numbers of different quintuples (canonical key, corpus.key_of of T + {u, v}).  The section
"all_runs" does this across runs: the distinct K3 / K4-minus-edge objects with their novelty, the
non-R edges and their distinct quintuples, and for the isolated ones the corpus stores holding them
(a 5-subset of a corpus sextuple, of Q + x or Q + y of an almost-septuple, of a quintuple_multi, or
Q4 + [x] of a quadruple graph) and their regularity (src/p02/regular.py).

A record lists at most params.max_other non-R edges (edges.other_list, hub.py); a record whose list
is truncated (edges.other_list_truncated) is reported under "other_list_truncated_hubs", a WARNING
is printed, and the non-R edge analysis of that run is marked incomplete.
"""
import glob
import json
import os
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from src.p02 import corpus as C  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"


def corpus_quintuple_index(corpus_root: Path = C.DEFAULT_ROOT) -> dict:
    """Canonical key of every quintuple held by a verified corpus store -> the store names:
    the 5-subsets of the sextuples, of Q + x and Q + y of the almost-septuples, of Q and Q + x of
    the quintuple_multi records, and Q4 + [x] of the quadruple graphs."""
    d = Path(corpus_root) / C.CORPUS_DIR
    out: dict = {}

    def add(q, name):
        out.setdefault(C.key_of(q), set()).add(name)

    for _, r in C.read_jsonl(d / C.STORE_FILES["sextuple"]):
        if C.verified_ok(r):
            for q in combinations(C.fracs(r["elements"]), 5):
                add(q, "sextuples")
    for _, r in C.read_jsonl(d / C.STORE_FILES["almost_septuple"]):
        if C.verified_ok(r):
            Q = C.fracs(r["quintuple"])
            for z in (C.to_fraction(r["x"]), C.to_fraction(r["y"])):
                for q in combinations(Q + [z], 5):
                    add(q, "almost_septuples")
    for _, r in C.read_jsonl(d / C.STORE_FILES["quintuple_multi"]):
        if C.verified_ok(r):
            Q = C.fracs(r["quintuple"])
            add(Q, "quintuples_multi")
            for z in C.fracs(r["extensions"]):
                for q in combinations(Q + [z], 5):
                    add(q, "quintuples_multi")
    for _, r in C.read_jsonl(d / C.STORE_FILES["quadruple_graph"]):
        if C.verified_ok(r):
            Q4 = C.fracs(r["quadruple"])
            for z in C.fracs(r["extensions"]):
                add(Q4 + [z], "quadruple_graphs")
    return out


def _irregular(q5) -> bool:
    try:
        from src.p02.regular import regular_substructure
    except ImportError:  # pragma: no cover
        return None
    return not regular_substructure(list(q5))["regular_quintuples"]


def analyze(hub_root: Path = HUB, runs=None, corpus_root: Path = C.DEFAULT_ROOT, log=print) -> dict:
    hub_root = Path(hub_root)
    runs = runs or sorted(os.path.basename(p) for p in glob.glob(str(hub_root / "runs" / "*")))
    K = C.known_index()
    known_sets = set()
    for key in list(K.sextuples) + list(K.almost):
        known_sets.add(frozenset(C.parse_key(key)))
    out = {"runs": {}}
    # cross-run accumulators
    all_other = []                      # (run, hub_id, quintuple key, frozenset, in_hub, in_known)
    sext = {}                           # key -> {"known_as", "in_corpus_before": bool, "dkms": bool, "hubs"}
    almost = {}
    k4 = []
    truncated_all = []
    deg_max, deg_hubs = -1, []
    rs_tot = Counter()
    for run in runs:
        d = hub_root / "runs" / run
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
        truncated = []
        rchecks = [0, 0]
        timing = Counter()
        for f in sorted(glob.glob(str(d / "hubs" / "*.json"))):
            r = json.loads(Path(f).read_text())
            hid = r.get("hub_id") or os.path.basename(f)[:-5]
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
            smp = r["checks"].get("random_sample") or {}
            rs_tot["pairs"] += smp.get("pairs", 0) or 0
            rs_tot["true"] += smp.get("true", 0) or 0
            rs_tot["dropped_by_sieve"] += smp.get("dropped_by_sieve", 0) or 0
            for k, v in r["timing"].items():
                if isinstance(v, (int, float)):
                    timing[k] += v
            if r["certified"] and isinstance(r["coverage_radius"], (int, float)):
                radii.append((r["coverage_radius"], r["rank"], r["hub"]))
            degs = [int(k) for k, v in (r.get("degree_histogram") or {}).items() if v]
            if degs:
                m = max(degs)
                if m > deg_max:
                    deg_max, deg_hubs = m, []
                if m == deg_max:
                    deg_hubs.append({"run": run, "hub_id": hid, "hub": r["hub"]})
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
                    if kind == "sextuples":
                        # "new": some hub found it while it was not in the corpus (the first
                        # finder appends it, and later hubs then see it as in the corpus)
                        e = sext.setdefault(o["key"], {"known_as": o.get("known_as"), "new": False,
                                                       "dkms": False, "hubs": 0})
                        e["new"] |= not o.get("in_corpus", True)
                        e["dkms"] |= bool(o.get("order3_R_cycle"))
                        e["hubs"] += 1
                    elif kind == "almost_septuples":
                        e = almost.setdefault(o["key"], {"known_as": o.get("known_as"), "hubs": 0})
                        e["hubs"] += 1
                    elif kind == "septuples":
                        k4.append({"run": run, "hub": r["hub"], "elements": o.get("elements"),
                                   "verified": o.get("verification", {}).get("ok")})
            if r["edges"].get("other_list_truncated"):
                truncated.append(hid)
                truncated_all.append({"run": run, "hub_id": hid, "other": r["edges"]["other"],
                                      "listed": len(r["edges"]["other_list"])})
            for e in r["edges"]["other_list"]:
                u, v = Fraction(e["u"]["x"]), Fraction(e["v"]["x"])
                q = frozenset(T | {u, v})
                in_hub = any(q <= s for s in sext_sets)
                in_known = any(q <= s for s in known_sets)
                qkey = C.key_of(q)
                other_edges.append({"hub": r["hub"], "u": e["u"]["x"], "v": e["v"]["x"],
                                    "heights": [e["u"]["height"], e["v"]["height"]],
                                    "quintuple_key": qkey,
                                    "in_hub_sextuple": in_hub, "in_known_object": in_known})
                all_other.append((run, hid, qkey, q, in_hub, in_known))
        iso = [e for e in other_edges if not e["in_hub_sextuple"] and not e["in_known_object"]]
        radii.sort()
        if truncated:
            log("WARNING: run %s: %d hub record(s) list only part of their non-R edges "
                "(other_list_truncated): %s; the non-R edge analysis of this run is incomplete"
                % (run, len(truncated), truncated[:10]))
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
            "other_edges_distinct_quintuples": len({e["quintuple_key"] for e in other_edges}),
            "other_edges_in_hub_sextuple": sum(e["in_hub_sextuple"] for e in other_edges),
            "other_edges_in_known_object": sum(e["in_known_object"] for e in other_edges),
            "other_edges_isolated_distinct_quintuples": len({e["quintuple_key"] for e in iso}),
            "other_list_truncated_hubs": truncated,
            "other_edges_analysis_complete": not truncated,
            "other_edges_isolated": iso,
        }
        t = out["runs"][run]
        log("run %s: status %s; %d records, %d certified; points %d; pairs %.3g; edges %d (%d R, %d other,"
            " %d isolated = %d distinct quintuples); K3 %d, K4-e %d, K4 %d, multi %d; R-pairs %d/%d; objects not"
            " in known.py or not in the corpus before: %s"
            % (run, t["status"], agg["hubs"], agg["certified"], agg["points"], agg["pairs"], agg["edges"],
               agg["R_edges"], agg["other_edges"], len(iso), t["other_edges_isolated_distinct_quintuples"],
               agg["K3"], agg["K4_minus_edge"], agg["K4"], agg["quintuple_multi"], rchecks[1], rchecks[0],
               t["new_objects_by_kind"]))

    # ---------------------------------------------------------------- across runs
    def split(rows):
        return {"edges": len(rows), "distinct_quintuples": len({r[2] for r in rows})}

    iso_rows = [r for r in all_other if not r[4] and not r[5]]
    stores = corpus_quintuple_index(corpus_root)
    iso_q = {r[2]: r[3] for r in iso_rows}
    where = {k: sorted(stores.get(k, ())) for k in iso_q}
    in_store = [r for r in iso_rows if where[r[2]]]
    nowhere = [r for r in iso_rows if not where[r[2]]]
    by_store = Counter()
    for k, names in where.items():
        for n in names:
            by_store[n] += 1
    irregular = [_irregular(q) for q in iso_q.values()]
    out["all_runs"] = {
        "sextuples_distinct": len(sext),
        "sextuples_in_known_py": sum(1 for e in sext.values() if e["known_as"] is not None),
        "sextuples_in_corpus_before_not_known": sum(1 for e in sext.values()
                                                    if e["known_as"] is None and not e["new"]),
        "sextuples_new_to_corpus": sum(1 for e in sext.values() if e["new"] and e["known_as"] is None),
        "sextuples_new_to_corpus_dkms_3_cycles": sum(1 for e in sext.values()
                                                     if e["new"] and e["known_as"] is None and e["dkms"]),
        "almost_septuples_distinct": len(almost),
        "almost_septuples_known": sorted({e["known_as"] or "NOT IN known.py" for e in almost.values()}),
        "K4": k4,
        "max_vertex_degree": deg_max, "hubs_with_max_degree": deg_hubs,
        "random_sample": dict(rs_tot),
        "other_edges": split(all_other),
        "other_edges_in_hub_sextuple": split([r for r in all_other if r[4]]),
        "other_edges_in_known_object": split([r for r in all_other if r[5]]),
        "other_edges_in_hub_sextuple_or_known_object": split([r for r in all_other if r[4] or r[5]]),
        "other_edges_isolated": split(iso_rows),
        "isolated_in_a_corpus_store": split(in_store),
        "isolated_distinct_quintuples_by_store": dict(by_store),
        "isolated_stored_nowhere_else": split(nowhere),
        "isolated_stored_nowhere_else_keys": sorted({r[2] for r in nowhere}),
        "isolated_distinct_quintuples_irregular": sum(1 for x in irregular if x),
        "other_list_truncated_hubs": truncated_all,
        "other_edges_analysis_complete": not truncated_all,
    }
    a = out["all_runs"]
    log("all runs: %d non-R edges = %d distinct quintuples; isolated %d edges = %d distinct quintuples "
        "(%d irregular): in a corpus store %d edges / %d distinct %s, stored nowhere else %d edges / %d distinct; "
        "K3 %d distinct (%d in known.py, %d in the corpus before, %d new to the corpus, of which %d DKMS 3-cycles); "
        "K4-e %d distinct; K4 %d; max degree %d on %d hubs"
        % (a["other_edges"]["edges"], a["other_edges"]["distinct_quintuples"], a["other_edges_isolated"]["edges"],
           a["other_edges_isolated"]["distinct_quintuples"], a["isolated_distinct_quintuples_irregular"],
           a["isolated_in_a_corpus_store"]["edges"], a["isolated_in_a_corpus_store"]["distinct_quintuples"],
           dict(by_store), a["isolated_stored_nowhere_else"]["edges"],
           a["isolated_stored_nowhere_else"]["distinct_quintuples"], a["sextuples_distinct"],
           a["sextuples_in_known_py"], a["sextuples_in_corpus_before_not_known"], a["sextuples_new_to_corpus"],
           a["sextuples_new_to_corpus_dkms_3_cycles"], a["almost_septuples_distinct"], len(k4), deg_max,
           len(deg_hubs)))
    if truncated_all:
        log("WARNING: %d hub record(s) with a truncated non-R edge list: the edge and quintuple counts above "
            "are lower bounds" % len(truncated_all))
    return out


def main(argv):
    runs = argv or sorted(os.path.basename(p) for p in glob.glob(str(HUB / "runs" / "*")))
    out = analyze(HUB, runs)
    name = "summary_%s.json" % ("_".join(runs) if len(runs) <= 3 else "all")
    C.atomic_write(HUB / name, (json.dumps(out, indent=1, default=str) + "\n").encode())
    print("wrote", HUB / name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

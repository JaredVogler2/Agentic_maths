#!/usr/bin/env python3
"""Validation and discovery analysis of the pub_* hub runs (results/P02/public/VALIDATION.md).

Reads (read only):
  * every per-hub record results/P02/hub/runs/<run>/hubs/<hub_id>.json (all runs: the pub_* runs of
    this validation, and the earlier runs for the sub-triples of the five known.py almost-septuples);
  * the public lists results/P02/public/*.jsonl (third-party data: Dujella's ratio.html and
    Rathbun's Zenodo table; see results/P02/public/sources/SOURCES.md), checked against MANIFEST.json;
  * known.py and the corpus stores results/P02/corpus/*.jsonl.  "corpus before" = the corpus
    records NOT appended by a pub_* run (provenance.search_id), so novelty is judged against the
    corpus as it was before this validation.

Writes results/P02/public/validation/:
  * reproduction.json: per public almost-septuple, per sub-triple (role Q / Q+x / Q+y), per record:
    certified, rank, coverage radius, the canonical heights of the non-hub elements on E_T
    (computed here independently with PARI ellheight on the hub's integral model), whether the
    object is expected (certified and every height <= radius) and whether it was found;
  * sextuple_coverage.json: the same check for every sextuple of (Rathbun, ratio.html, known.py,
    corpus before) that contains a processed pub_* hub T up to sign: expected as a K3 iff certified
    and heights <= radius;
  * discovery.json: K4, K4 - e, quintuple_multi and K3 of the pub_* runs, classified against the
    public lists, known.py and the corpus before;
  * coverage.json: per run and overall: records, certified, ranks, radius, points, edges, objects,
    seconds;
  * verification/: both verifiers (A python, B C+GMP; default and --strict) on every distinct K4 - e,
    K4, quintuple_multi and K3 of the pub_* runs (certificates + outputs, gzip).

    python3 results/P02/public/validation/analyze_pub.py [--runs pub_almost pub_rathbun]
"""
import argparse
import gzip
import json
import statistics
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))

from src.p02 import corpus as C  # noqa: E402
from src.p02 import hub as HB  # noqa: E402
from src.p02 import known as K  # noqa: E402
from src.p02 import public_known as PK  # noqa: E402
from src.p02.mw import HEIGHT_BITS, default_pari, fraction_to_gen, triple_model  # noqa: E402

RUNS = REPO / "results/P02/hub/runs"
PUB = REPO / "results/P02/public"
OUT = PUB / "validation"
EPS = 1e-9


def F(s):
    return Fraction(s)


def neg(xs):
    return tuple(-x for x in xs)


def orient(T, S):
    """The sign s with set(T) <= s*S, and s*S; None if T is inside neither S nor -S."""
    sT, sS = set(T), set(S)
    if sT <= sS:
        return 1, tuple(S)
    if sT <= set(neg(S)):
        return -1, neg(S)
    return None


class Heights:
    """Canonical heights on E_T (the hub's integral model, mw.triple_model), independent of the
    hub search: point (k x, D k y) with y^2 = (ax+1)(bx+1)(cx+1), PARI ellheight at 256 bits."""

    def __init__(self):
        self.pari = default_pari()
        self.E = {}

    def height(self, T, x):
        T = tuple(T)
        if T not in self.E:
            ainvs, D, k = triple_model(*T)
            self.E[T] = (self.pari.ellinit(ainvs), D, k)
        E, D, k = self.E[T]
        a, b, c = T
        f = (a * x + 1) * (b * x + 1) * (c * x + 1)
        if f < 0 or not (C.is_square_q(f)):
            return None
        import gmpy2
        y = Fraction(int(gmpy2.isqrt(f.numerator)), int(gmpy2.isqrt(f.denominator)))
        X, Y = k * x, D * k * y
        P = self.pari([fraction_to_gen(self.pari, X), fraction_to_gen(self.pari, Y)])
        if not self.pari.ellisoncurve(E, P):
            raise AssertionError("point not on curve")
        return float(self.pari.ellheight(E, P, precision=HEIGHT_BITS))


def load_records():
    """{run: [record]} for every per-hub JSON (the graph sidecars are skipped)."""
    out = defaultdict(list)
    for d in sorted(RUNS.iterdir()):
        hd = d / "hubs"
        if not hd.is_dir():
            continue
        for p in sorted(hd.glob("*.json")):
            with open(p) as fh:
                rec = json.load(fh)
            if rec.get("type") != "hub_result":
                continue
            rec["_run"] = d.name
            rec["_path"] = str(p.relative_to(REPO))
            out[d.name].append(rec)
    return out


def run_states(runs):
    st = {}
    for r in runs:
        p = RUNS / r / "state.json"
        if p.exists():
            st[r] = json.loads(p.read_text())
    return st


def corpus_before(type_):
    """(keys before the pub_* runs, keys appended by pub_* runs) of a corpus store."""
    before, pub = {}, {}
    for _, rec in C.read_jsonl(REPO / "results/P02/corpus" / C.STORE_FILES[type_]):
        sid = str(rec.get("provenance", {}).get("search_id") or "")
        (pub if sid.startswith("pub_") else before)[rec["key"]] = rec
    return before, pub


def rec_summary(rec):
    return {"run": rec["_run"], "hub_id": rec["hub_id"], "rank": rec.get("rank"),
            "rank_certified": rec.get("rank_certified"), "certified": bool(rec.get("certified")),
            "coverage_radius": rec.get("coverage_radius"), "n_points": rec.get("n_points")}


def q(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"n": len(vals), "min": round(min(vals), 3), "median": round(statistics.median(vals), 3),
            "max": round(max(vals), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=None, help="the validation runs (default: every pub_* run)")
    ap.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------------- data
    pidx = PK.PublicIndex()  # refuses files that do not match MANIFEST.json
    almost = [r for _, r in C.read_jsonl(PUB / "almost_septuples_public.jsonl") if r.get("type") == "public_almost_septuple"]
    rath = [r for _, r in C.read_jsonl(PUB / "sextuples_rathbun.jsonl") if r.get("type") == "public_sextuple"]
    ratio = [r for _, r in C.read_jsonl(PUB / "sextuples_ratio.jsonl") if r.get("type") == "public_sextuple"]
    known_sext = {C.key_of(s.elements): s.source for s in K.known_sextuples()}
    known_alm = {C.canonical_almost(a_.quintuple, a_.x, a_.y)[3]: a_.source for a_ in K.known_almost_septuples()}
    corp_s_before, corp_s_pub = corpus_before("sextuple")
    corp_a_before, corp_a_pub = corpus_before("almost_septuple")
    rath_keys = {r["key"]: r for r in rath}
    ratio_keys = {r["key"]: r for r in ratio}
    alm_keys = {r["key"]: r for r in almost}
    print("public: %d almost, %d Rathbun, %d ratio sextuples; known.py %d sextuples %d almost; corpus before: %d "
          "sextuples %d almost (pub_* appended %d / %d)" % (len(almost), len(rath), len(ratio), len(known_sext),
                                                            len(known_alm), len(corp_s_before), len(corp_a_before),
                                                            len(corp_s_pub), len(corp_a_pub)), flush=True)

    allrecs = load_records()
    runs = a.runs or sorted(r for r in allrecs if r.startswith("pub_"))
    states = run_states(runs)
    by_hub = defaultdict(list)
    for run, recs in allrecs.items():
        for rec in recs:
            by_hub[rec["hub_id"]].append(rec)
    H = Heights()

    # ---------------------------------------------------------------- 1. reproduction of the public almost-septuples
    repro = []
    table = []
    for A in sorted(almost, key=lambda r: r["id"]):
        Qe = tuple(F(z) for z in A["quintuple"])
        x, y = F(A["x"]), F(A["y"])
        seven = Qe + (x, y)
        Qx, Qy = Qe + (x,), Qe + (y,)
        key_x, key_y = C.key_of(Qx), C.key_of(Qy)
        entry = {"id": A["id"], "key": A["key"], "labels": A["labels"], "in_known_py": A["in_known_py"],
                 "known_as": A.get("known_as"), "sub_triples": []}
        for T in combinations(seven, 3):
            if x in T and y in T:
                continue
            role = "Q" if (x not in T and y not in T) else ("Q+x" if x in T else "Q+y")
            hkey = HB.hub_key(T)
            hid = C.short_id(hkey)
            recs = by_hub.get(hid, [])
            st = {"hub": [HB.fmt(z) for z in C.canonical(T)], "hub_id": hid, "role": role, "records": []}
            for rec in recs:
                Th = tuple(F(z) for z in rec["hub"])
                s7 = orient(Th, seven)
                assert s7 is not None, (A["id"], hid)
                sgn, S7 = s7
                others = [z for z in S7 if z not in Th]
                hs = {HB.fmt(z): H.height(Th, z) for z in others}
                r = rec_summary(rec)
                rad = rec.get("coverage_radius")
                xs_, ys_ = sgn * x, sgn * y
                found_almost = {o["key"] for o in rec["objects"]["almost_septuples"]}
                found_sext = {o["key"] for o in rec["objects"]["sextuples"]}
                omitted = rec.get("checks", {}).get("objects_omitted", {})
                # recorded heights of the vertices (consistency with the independent heights)
                vh = {}
                for o in rec["objects"]["almost_septuples"] + rec["objects"]["sextuples"]:
                    for v in o.get("vertices", []):
                        vh[v["x"]] = v["height"]
                dev = [abs(vh[k] - h) / max(1.0, h) for k, h in hs.items() if k in vh and h is not None]
                r["height_check_max_rel_dev"] = max(dev) if dev else None
                if role == "Q":
                    targets = [("almost_septuple", A["key"], list(hs)),
                               ("sextuple Q+x", key_x, [HB.fmt(z) for z in others if z != ys_]),
                               ("sextuple Q+y", key_y, [HB.fmt(z) for z in others if z != xs_])]
                else:
                    kk = key_x if role == "Q+x" else key_y
                    missing_one = ys_ if role == "Q+x" else xs_
                    targets = [("sextuple %s" % role, kk, [HB.fmt(z) for z in others if z != missing_one])]
                r["heights"] = {k: (round(v, 6) if v is not None else None) for k, v in hs.items()}
                r["targets"] = []
                for kind, key, elems in targets:
                    hmax = max(hs[e] for e in elems)
                    expected = bool(rec.get("certified")) and rad is not None and hmax <= rad * (1 + EPS)
                    found = key in (found_almost if kind == "almost_septuple" else found_sext)
                    if found:
                        status = "reproduced"
                    elif expected:
                        om = omitted.get("almost_septuples" if kind == "almost_septuple" else "sextuples", 0)
                        status = "MISSING (objects omitted by max_objects)" if om else "MISSING"
                    elif not rec.get("certified"):
                        status = "not expected: no coverage claim"
                    else:
                        status = "not expected: max height %.3f > radius %.3f" % (hmax, rad)
                    r["targets"].append({"kind": kind, "key": key, "non_hub_elements": elems,
                                         "max_height": round(hmax, 6), "expected": expected, "found": found,
                                         "status": status})
                st["records"].append(r)
            entry["sub_triples"].append(st)
        # summary per object
        Qsubs = [s for s in entry["sub_triples"] if s["role"] == "Q"]
        xy = [s for s in entry["sub_triples"] if s["role"] != "Q"]

        def summ(subs, kind_prefix):
            proc = [s for s in subs if s["records"]]
            recs_ = [r for s in subs for r in s["records"]]
            tg = [t for r in recs_ for t in r["targets"] if t["kind"].startswith(kind_prefix)]
            return {"sub_triples": len(subs), "processed": len(proc),
                    "certified": sum(1 for s in proc if any(r["certified"] for r in s["records"])),
                    "records": len(recs_),
                    "targets": len(tg), "expected": sum(t["expected"] for t in tg),
                    "reproduced": sum(t["found"] for t in tg),
                    "missing": sum(t["status"].startswith("MISSING") for t in tg),
                    "not_expected_found": sum(t["found"] and not t["expected"] for t in tg),
                    "hubs_reproduced": sorted({s["hub_id"] for s in subs for r in s["records"] for t in r["targets"]
                                               if t["kind"].startswith(kind_prefix) and t["found"]}),
                    "hubs_not_reproduced": sorted({(s["hub_id"], r["run"], t["status"]) for s in subs
                                                   for r in s["records"] for t in r["targets"]
                                                   if t["kind"].startswith(kind_prefix) and not t["found"]}),
                    "max_height_of_non_hub_elements": q([t["max_height"] for t in tg]),
                    "radius": q([r["coverage_radius"] for r in recs_ if r["certified"]]),
                    "runs": sorted({r["run"] for r in recs_})}
        entry["summary"] = {"almost_on_Q_hubs": summ(Qsubs, "almost"),
                            "sextuples_on_Q_hubs": summ(Qsubs, "sextuple"),
                            "sextuples_on_xy_hubs": summ(xy, "sextuple")}
        repro.append(entry)
        s = entry["summary"]["almost_on_Q_hubs"]
        table.append({"id": A["id"], "label": A["labels"][0], "known_py": A["in_known_py"],
                      "Q_hubs_processed": s["processed"], "certified": s["certified"], "records": s["records"],
                      "expected": s["expected"], "reproduced": s["reproduced"], "missing": s["missing"],
                      "not_reproduced": [list(t) for t in s["hubs_not_reproduced"]],
                      "height_max": s["max_height_of_non_hub_elements"], "radius": s["radius"],
                      "sext_Q": [entry["summary"]["sextuples_on_Q_hubs"][k] for k in ("expected", "reproduced", "missing")],
                      "sext_xy": [entry["summary"]["sextuples_on_xy_hubs"][k] for k in ("processed", "expected", "reproduced", "missing")]})
    print("reproduction: %.1fs" % (time.time() - t0), flush=True)

    # ---------------------------------------------------------------- 2. sextuple coverage on the pub_* hubs
    sext_all = {}
    for k, r in rath_keys.items():
        sext_all.setdefault(k, {"elements": r["elements"], "in": []})["in"].append("rathbun")
    for k, r in ratio_keys.items():
        sext_all.setdefault(k, {"elements": r["elements"], "in": []})["in"].append("ratio")
    for s in K.known_sextuples():
        k = C.key_of(s.elements)
        sext_all.setdefault(k, {"elements": [HB.fmt(z) for z in s.elements], "in": []})["in"].append("known.py")
    for k, r in corp_s_before.items():
        sext_all.setdefault(k, {"elements": r["elements"], "in": []})["in"].append("corpus_before")
    sub_index = defaultdict(list)
    for k, s in sext_all.items():
        xs = tuple(F(z) for z in s["elements"])
        for T in combinations(xs, 3):
            sub_index[HB.hub_key(T)].append(k)
    alm_sub_index = defaultdict(list)
    for A in almost:
        for T in combinations([F(z) for z in A["quintuple"]], 3):
            alm_sub_index[HB.hub_key(T)].append(A["key"])
    cov_rows = []
    cstat = Counter()
    for run in runs:
        for rec in allrecs.get(run, []):
            Th = tuple(F(z) for z in rec["hub"])
            hkey = HB.hub_key(Th)
            found_sext = {o["key"] for o in rec["objects"]["sextuples"]}
            found_alm = {o["key"] for o in rec["objects"]["almost_septuples"]}
            rad = rec.get("coverage_radius")
            for kind, keys, found in (("sextuple", sub_index.get(hkey, []), found_sext),
                                      ("almost_septuple", alm_sub_index.get(hkey, []), found_alm)):
                for k in sorted(set(keys)):
                    elems = (sext_all[k]["elements"] if kind == "sextuple" else alm_keys[k]["elements"])
                    o = orient(Th, [F(z) for z in elems])
                    sgn, S = o
                    others = [z for z in S if z not in Th]
                    hs = [H.height(Th, z) for z in others]
                    hmax = max(hs)
                    expected = bool(rec.get("certified")) and rad is not None and hmax <= rad * (1 + EPS)
                    fnd = k in found
                    status = ("reproduced" if fnd else ("MISSING" if expected else
                              ("not expected: no coverage claim" if not rec.get("certified") else "not expected: outside radius")))
                    cstat[(kind, status)] += 1
                    cov_rows.append({"run": run, "hub_id": rec["hub_id"], "kind": kind, "key": k,
                                     "in": sext_all[k]["in"] if kind == "sextuple" else ["public_almost"],
                                     "max_height": round(hmax, 6), "radius": rad, "expected": expected,
                                     "found": fnd, "status": status})
    print("sextuple coverage: %s (%.1fs)" % (dict(cstat), time.time() - t0), flush=True)

    # ---------------------------------------------------------------- 3. discovery on the pub_* runs
    disc = {"K4": [], "almost_new": [], "almost_seen": Counter(), "multi": [], "sextuples": {},
            "omitted": [], "records_with_zero_square_objects": 0}
    for run in runs:
        for rec in allrecs.get(run, []):
            ob = rec["objects"]
            if rec["counts"].get("K4") or ob.get("septuples"):
                disc["K4"].append({"run": run, "hub_id": rec["hub_id"], "septuples": ob.get("septuples"),
                                   "candidates": rec["corpus"].get("septuple_candidates")})
            om = rec.get("checks", {}).get("objects_omitted", {})
            if any(om.values()):
                disc["omitted"].append({"run": run, "hub_id": rec["hub_id"], "omitted": om})
            for o in ob["almost_septuples"]:
                k = o["key"]
                disc["almost_seen"][k] += 1
                if k not in alm_keys and k not in known_alm and k not in corp_a_before:
                    disc["almost_new"].append({"run": run, "hub_id": rec["hub_id"], "object": o})
            for o in ob.get("quintuples_multi", []):
                disc["multi"].append({"run": run, "hub_id": rec["hub_id"], "object": o})
            for o in ob["sextuples"]:
                k = o["key"]
                d = disc["sextuples"].setdefault(k, {"elements": o["elements"], "hubs": [], "order3_R_cycle": False,
                                                     "max_height": o.get("max_height")})
                d["hubs"].append("%s:%s" % (run, rec["hub_id"]))
                d["order3_R_cycle"] |= bool(o.get("order3_R_cycle"))
    sx = disc["sextuples"]
    cls = Counter()
    new_sext = []
    for k, d in sx.items():
        tags = []
        if k in rath_keys:
            tags.append("rathbun")
        if k in ratio_keys:
            tags.append("ratio")
        if k in known_sext:
            tags.append("known.py")
        if k in corp_s_before:
            tags.append("corpus_before")
        d["in"] = tags
        cls["+".join(tags) or "NEW"] += 1
        if not tags:
            new_sext.append(dict(d, key=k))
    alm_found = set(disc["almost_seen"])
    print("discovery: K4 %d, K4-e distinct %d (new %d), multi %d, K3 distinct %d, new %d (%.1fs)"
          % (len(disc["K4"]), len(alm_found), len(disc["almost_new"]), len(disc["multi"]), len(sx), len(new_sext),
             time.time() - t0), flush=True)
    cand_dir = REPO / "results/P02/candidates"
    cand_files = sorted(p.name for p in cand_dir.glob("*")) if cand_dir.exists() else []

    # ---------------------------------------------------------------- 4. verification (both verifiers, default + strict)
    ver = {}
    if not a.no_verify:
        vdir = OUT / "verification"
        vdir.mkdir(exist_ok=True)
        groups = []
        certs_a, exp_a = [], []
        for k in sorted(alm_found):
            obj = None
            for run in runs:
                for rec in allrecs.get(run, []):
                    for o in rec["objects"]["almost_septuples"]:
                        if o["key"] == k:
                            obj = o
                            break
                    if obj:
                        break
                if obj:
                    break
            certs_a.append([F(z) for z in obj["quintuple"]] + [F(obj["x"]), F(obj["y"])])
            exp_a.append({"kind": "reject_pairs", "m": 7, "pairs": [[6, 7]]})
        groups.append(("pub_runs_almost_septuples", certs_a, exp_a, "7"))
        certs_s = [[F(z) for z in sx[k]["elements"]] for k in sorted(sx)]
        groups.append(("pub_runs_sextuples", certs_s, [{"kind": "accept", "m": 6}] * len(certs_s), "6"))
        certs_k4 = [[F(z) for z in s["elements"]] for d in disc["K4"] for s in (d["septuples"] or [])]
        if certs_k4:
            groups.append(("pub_runs_septuples", certs_k4, [{"kind": "accept", "m": 7}] * len(certs_k4), "7"))
        for name, certs, exps, size in groups:
            res = {"certificates": len(certs)}
            if not certs:
                ver[name] = res
                continue
            with gzip.open(vdir / ("%s.certs.jsonl.gz" % name), "wb") as fh:
                for c in certs:
                    fh.write(C.cert_bytes(c) + b"\n")
            for which in ("A", "B"):
                for strict in (False, True):
                    raw, summ = PK.run_stream(which, certs, size, strict)
                    tag = "%s.%s" % (which, "strict" if strict else "default")
                    with gzip.open(vdir / ("%s.%s.out.gz" % (name, tag)), "wb") as fh:
                        fh.write(raw)
                    ok = [PK.expectation_met(s, e, strict) for s, e in zip(summ, exps)]
                    res[tag] = {"as_expected": sum(ok), "not_as_expected": len(ok) - sum(ok),
                                "verdicts": dict(Counter(s.get("verdict") for s in summ)),
                                "zero_squares": sum(1 for s in summ if s.get("zero_square_list"))}
            ver[name] = res
        print("verification: %s (%.1fs)" % (json.dumps(ver), time.time() - t0), flush=True)

    # ---------------------------------------------------------------- 5. coverage per run
    cov = {}
    for run in runs:
        recs = allrecs.get(run, [])
        st = states.get(run, {})
        stat = Counter(v.get("status") for v in st.get("status", {}).values())
        cert = [r for r in recs if r.get("certified")]
        cov[run] = {
            "hub_list": st.get("hub_list"), "hub_list_sha256": st.get("hub_list_sha256"),
            "params": st.get("params"), "hubs_in_list": len(st.get("hubs", [])),
            "status": dict(stat), "pending": len(st.get("hubs", [])) - sum(stat.values()),
            "records": len(recs), "certified": len(cert),
            "ranks": dict(sorted(Counter(r.get("rank") for r in recs).items(), key=lambda kv: str(kv[0]))),
            "ranks_certified": dict(sorted(Counter(r.get("rank") for r in cert).items(), key=lambda kv: str(kv[0]))),
            "radius": q([r["coverage_radius"] for r in cert]),
            "points": sum(r.get("n_points") or 0 for r in recs),
            "pairs_sieved": sum((r.get("sieve") or {}).get("pairs_total", 0) for r in recs),
            "edges_R": sum(r["edges"]["R_edges"] for r in recs),
            "edges_other": sum(r["edges"]["other"] for r in recs),
            "K3": sum(r["counts"]["K3"] for r in recs), "K4_minus_edge": sum(r["counts"]["K4_minus_edge"] for r in recs),
            "K4": sum(r["counts"]["K4"] for r in recs), "quintuple_multi": sum(r["counts"]["quintuple_multi"] for r in recs),
            "hub_seconds_records": round(sum(r["timing"]["total_seconds"] for r in recs), 1),
            "hub_seconds_driver": round(sum(v.get("seconds", 0) or 0 for v in st.get("status", {}).values()), 1),
            "R_pairs_missing": sum(len(r["checks"]["R_pairs"].get("missing", [])) for r in recs),
            "random_sample_dropped": sum(r["checks"]["random_sample"].get("dropped_by_sieve", 0) for r in recs),
            "a2_violations": sum(1 for r in recs if r.get("a2_violation")),
            "uncertified": [{"hub_id": r["hub_id"], "hub": r["hub"], "rank": r.get("rank"),
                             "rank_bounds": r.get("rank_bounds"), "statement": (r.get("coverage_statement") or "")[:160]}
                            for r in recs if not r.get("certified")],
            "not_done": {h: v for h, v in st.get("status", {}).items() if v.get("status") != "done"},
            "sessions": [{k: s.get(k) for k in ("started_utc", "ended_utc", "seconds", "hubs_done", "budget_seconds")}
                         for s in st.get("sessions", [])],
        }

    # ---------------------------------------------------------------- write
    missing = [t for e in repro for s in e["sub_triples"] for r in s["records"] for t in r["targets"]
               if t["status"].startswith("MISSING")]
    summary = {
        "created_utc": HB.utc_now(), "runs": runs,
        "public_manifest_sha256": HB.sha256_file(PUB / "MANIFEST.json"),
        "reproduction_table": table,
        "reproduction_totals": {
            "objects": len(repro),
            "objects_with_a_processed_Q_hub": sum(1 for t in table if t["Q_hubs_processed"]),
            "objects_reproduced_on_every_expected_Q_record": sum(1 for t in table if t["expected"] and t["reproduced"] >= t["expected"] and not t["missing"]),
            "almost_targets_expected": sum(t["expected"] for t in table),
            "almost_targets_reproduced": sum(t["reproduced"] for t in table),
            "almost_targets_missing": sum(t["missing"] for t in table),
            "all_targets_missing": len(missing),
        },
        "sextuple_coverage_totals": {"%s: %s" % k: v for k, v in sorted(cstat.items())},
        "discovery": {
            "K4": disc["K4"], "septuple_candidate_files": cand_files,
            "almost_septuples_distinct": len(alm_found),
            "almost_septuples_public": sum(1 for k in alm_found if k in alm_keys),
            "almost_septuples_known_py": sum(1 for k in alm_found if k in known_alm),
            "almost_septuples_new": disc["almost_new"],
            "public_almost_not_seen_in_these_runs": sorted(set(alm_keys) - alm_found),
            "quintuples_multi": disc["multi"],
            "sextuples_distinct": len(sx), "sextuple_classes": dict(cls),
            "sextuples_new": new_sext,
            "sextuples_order3_R_cycle": sum(1 for d in sx.values() if d["order3_R_cycle"]),
            "objects_omitted": disc["omitted"],
        },
        "verification": ver,
        "coverage": cov,
        "seconds": round(time.time() - t0, 1),
    }
    HB.atomic_write_json(OUT / "summary_validation.json", summary)
    with gzip.open(OUT / "reproduction.json.gz", "wt") as fh:
        json.dump(repro, fh, separators=(",", ":"))
    with gzip.open(OUT / "sextuple_coverage.jsonl.gz", "wt") as fh:
        for r in cov_rows:
            fh.write(json.dumps(r, separators=(",", ":")) + "\n")
    with gzip.open(OUT / "sextuples_found.jsonl.gz", "wt") as fh:
        for k in sorted(sx):
            fh.write(json.dumps(dict(sx[k], key=k), separators=(",", ":")) + "\n")
    print(json.dumps(summary["reproduction_totals"]), json.dumps(summary["sextuple_coverage_totals"]))
    print("done (%.1fs)" % (time.time() - t0))


if __name__ == "__main__":
    main()

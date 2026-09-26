#!/usr/bin/env python3
"""Hub list for the optional lane `pub_rathbun` (VALIDATION.md, section 4).

Candidates: the sub-triples of Rathbun's 2001 sextuples (results/P02/public/sextuples_rathbun.jsonl,
third-party data: R. Rathbun, "2001 Diophantine Sextuples of Low Height", Zenodo 2024,
doi:10.5281/zenodo.13362704), deduplicated up to global sign (hub.hub_key = corpus.key_of).

Excluded, each counted in the meta line:
  * sub-triples (up to sign) of a verified corpus sextuple (results/P02/corpus/sextuples.jsonl)
    or of a known.py sextuple;
  * hubs already run in any driver run under results/P02/hub/runs/ (a per-hub JSON exists);
  * hubs of the public almost-septuple list (results/P02/public/hubs_public_almost.jsonl, run as
    pub_almost) and the 130 sub-triples of the 5 known.py almost-septuples.

Rank data, exactly as hub.select_hubs: the miner cache (results/P02/miner_state/curves.jsonl), else
a TripleMW at ellrank effort 0 without the isogeny search, at most --per-curve-seconds per curve,
elements of at most 40 digits, candidates in order of (max naive height, key) until
--compute-budget seconds are spent.  Score B_ref = hub.radius_for_count(r, Reg, |C|, 1e4).

Selection: certified rank in [4, 7], smallest B_ref first, the first --n hubs.  Written as a hub
list (meta line + one hub per line) readable by `python3 -m src.p02.hub run`.

    nice -n 5 python3 results/P02/public/validation/select_rathbun.py \
        --out results/P02/public/validation/hubs_pub_rathbun.jsonl --n 300 --compute-budget 900
"""
import argparse
import json
import sys
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))

from src.p02 import corpus as C  # noqa: E402
from src.p02 import hub as HB  # noqa: E402
from src.p02 import known as K  # noqa: E402
from src.p02.mw import TripleMW, default_pari  # noqa: E402

INF = float("inf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--rank-min", type=int, default=4)
    ap.add_argument("--rank-max", type=int, default=7)
    ap.add_argument("--n-ref", type=float, default=1e4)
    ap.add_argument("--compute-budget", type=float, default=900.0)
    ap.add_argument("--per-curve-seconds", type=float, default=20.0)
    ap.add_argument("--max-digits", type=int, default=40)
    ap.add_argument("--computed-cache", default=str(Path(__file__).with_name("rathbun_ranks.jsonl")),
                    help="append-only cache of the TripleMW data computed here (resumable)")
    a = ap.parse_args()
    t0 = time.time()

    rath = [r for _, r in C.read_jsonl(REPO / "results/P02/public/sextuples_rathbun.jsonl")
            if r.get("type") == "public_sextuple" and r.get("verification", {}).get("ok")]
    cands = {}
    for r in rath:
        xs = C.fracs(r["elements"])
        for T in combinations(xs, 3):
            k = HB.hub_key(T)
            c = cands.get(k)
            if c is None:
                c = cands[k] = {"hub": [HB.fmt(z) for z in C.canonical(T)], "key": k, "hub_id": C.short_id(k),
                                "tier": 2, "sources": [], "rathbun_rows": []}
            tag = "rathbun_sextuple:%s" % r["id"]
            if len(c["sources"]) < 12 and tag not in c["sources"]:
                c["sources"].append(tag)
            for s in r["sources"]:
                if s.get("source") == "rathbun" and len(c["rathbun_rows"]) < 12:
                    c["rathbun_rows"].append(s["row"])
    n_all = len(cands)

    # exclusions
    excl = {"corpus_or_known_sextuple": 0, "already_run": 0, "public_almost_hub_list": 0, "known_almost": 0}
    ours = set()
    for _, rec in C.read_jsonl(REPO / "results/P02/corpus/sextuples.jsonl"):
        # records appended by the pub_* hub runs themselves do not count (reproducibility: the
        # pub_* runs append public sextuples to the corpus while they run)
        if str(rec.get("provenance", {}).get("search_id") or "").startswith("pub_"):
            continue
        if C.verified_ok(rec):
            for T in combinations(C.fracs(rec["elements"]), 3):
                ours.add(HB.hub_key(T))
    for s in K.known_sextuples():
        for T in combinations(s.elements, 3):
            ours.add(HB.hub_key(T))
    run_hubs = set()
    for p in (REPO / "results/P02/hub/runs").glob("*/hubs/*.json"):
        if p.name.endswith(".graph.json"):
            continue
        run_hubs.add(p.stem)
    pub_list = set()
    for _, rec in C.read_jsonl(REPO / "results/P02/public/hubs_public_almost.jsonl"):
        if "hub" in rec:
            pub_list.add(rec["key"])
    known_almost = set(HB.hub_key(T) for T, _ in HB._almost_hubs())
    keep = {}
    for k, c in cands.items():
        if k in ours:
            excl["corpus_or_known_sextuple"] += 1
        elif k in known_almost:
            excl["known_almost"] += 1
        elif k in pub_list:
            excl["public_almost_hub_list"] += 1
        elif c["hub_id"] in run_hubs:
            excl["already_run"] += 1
        else:
            keep[k] = c
    print("candidates %d, excluded %s, kept %d (%.1fs)" % (n_all, excl, len(keep), time.time() - t0), flush=True)

    # rank data
    cache_path = Path(a.computed_cache)
    computed_before = {}
    for _, rec in C.read_jsonl(cache_path):
        computed_before[rec["key"]] = rec
    curves, _ = HB._miner_caches()
    pari = default_pari()
    deadline = time.time() + a.compute_budget
    order = sorted(keep.values(), key=lambda c: (C.max_naive_height(C.fracs(c["hub"])), c["key"]))
    n_cache = n_prev = n_comp = n_pending = 0
    for c in order:
        rec = curves.get(c["key"])
        if rec is not None:
            c.update({"rank": rec["r"], "rank_bounds": rec["rank_bounds"], "rank_certified": rec["rank_certified"],
                      "regulator": rec["regulator"], "torsion": rec["torsion"], "rank_source": "miner_curves_cache"})
            n_cache += 1
        elif c["key"] in computed_before:
            c.update({k: v for k, v in computed_before[c["key"]].items() if k != "key"})
            n_prev += 1
        elif max(max(len(str(abs(z.numerator))), len(str(z.denominator))) for z in C.fracs(c["hub"])) > a.max_digits:
            c.update({"rank": None, "rank_source": "skipped: more than %d digits" % a.max_digits})
        elif time.time() < deadline:
            t1 = time.time()
            try:
                mw = HB._timed_call(a.per_curve_seconds, TripleMW, *C.fracs(c["hub"]), pari=pari,
                                    max_effort=0, isogeny_search=False)
                upd = {"rank": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper],
                       "rank_certified": mw.rank_certified, "regulator": mw.regulator,
                       "torsion": mw.torsion_structure, "rank_source": "TripleMW effort 0"}
            except TimeoutError:
                upd = {"rank": None, "rank_source": "timeout (%s s)" % a.per_curve_seconds}
            except Exception as ex:  # pragma: no cover
                upd = {"rank": None, "rank_source": "error: %s" % str(ex)[:200]}
            upd["rank_seconds"] = round(time.time() - t1, 3)
            c.update(upd)
            C.append_lines_locked(cache_path, [json.dumps(dict(upd, key=c["key"]), default=str).encode()], fsync=False)
            n_comp += 1
        else:
            c.update({"rank": None, "rank_source": "pending"})
            n_pending += 1
        if c.get("rank") and c.get("regulator"):
            tors = c["torsion"]
            n_tr = max(1, (tors[0] * (tors[1] if len(tors) > 1 else 1)) // 4)
            c["torsion_translates"] = n_tr
            c["B_ref"] = HB.radius_for_count(c["rank"], c["regulator"], n_tr, a.n_ref)
    print("rank data: %d miner cache, %d earlier computation, %d computed now, %d pending (%.1fs)"
          % (n_cache, n_prev, n_comp, n_pending, time.time() - t0), flush=True)

    def ok(c):
        return c.get("rank") is not None and c.get("rank_certified") and a.rank_min <= c["rank"] <= a.rank_max

    win = sorted((c for c in keep.values() if ok(c)), key=lambda c: (c["B_ref"], c["key"]))
    rows = win[:a.n]
    from collections import Counter
    rank_hist = Counter(c.get("rank") if c.get("rank_certified") else "uncertified"
                        for c in keep.values() if c.get("rank_source") not in ("pending",))
    meta = {"type": "hub_list_meta", "created_utc": HB.utc_now(), "sources": ["rathbun_sextuple"],
            "rule": __doc__.strip().split("\n\n")[1:4], "rank_min": a.rank_min, "rank_max": a.rank_max,
            "n_ref": a.n_ref, "candidates_up_to_sign": n_all, "excluded": excl, "kept": len(keep),
            "rank_data": {"miner_cache": n_cache, "earlier": n_prev, "computed": n_comp, "pending": n_pending},
            "rank_histogram_of_evaluated": {str(k): v for k, v in rank_hist.items()},
            "in_window": len(win), "written": len(rows), "compute_budget": a.compute_budget,
            "public_manifest_sha256": HB.sha256_file(REPO / "results/P02/public/MANIFEST.json"),
            "rathbun_list_sha256": HB.sha256_file(REPO / "results/P02/public/sextuples_rathbun.jsonl")}
    lines = [json.dumps(meta, separators=(",", ":"), default=str)] + \
        [json.dumps(dict(c, rank_window=True), separators=(",", ":"), default=str) for c in rows]
    C.atomic_write(Path(a.out), ("\n".join(lines) + "\n").encode())
    print("wrote %d hubs (%d in window) to %s (%.1fs)" % (len(rows), len(win), a.out, time.time() - t0))


if __name__ == "__main__":
    main()

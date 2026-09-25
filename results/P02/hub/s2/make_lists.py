#!/usr/bin/env python3
"""Hub lists of the second hub-search campaign ("s2"), 2026-09-25.  Run from the repository root:

    python3 results/P02/hub/s2/make_lists.py          # writes results/P02/hub/s2/hubs_*.jsonl + plan.json

Deterministic: it reads only committed/stored data (the tier-0/1 hub list, the corpus hub list, the
per-hub records of the first campaign, the corpus sextuple store, the order-4 hub list).

Lists (each in the format of src/p02/hub.py read_hub_list: a meta line, then one hub per line):
  * t0_*   : the 130 tier-0 hubs (sub-triples of the 5 known almost-septuples) minus the 11 already run
             at N = 2e5 / height 6000 in the first campaign's `deep` run (they go to the deepening
             step).  Per hub, the point budget N is the largest of 75k/100k/125k/150k/200k whose
             predicted cost is <= TARGET seconds; the model is fitted to the hub's own first-campaign
             record (N0 = 5e4):  t(N) = t_mw + a N B(N) + N^2 / 5.6e9,  B(N) = B0 (N/N0)^(2/r)
             (per-point cost ~ proportional to the height = number of digits; the pair sieve ~ N^2).
             Rank-3 hubs were capped at height 3000 in the first campaign; they get a height cap of 7000.
  * miner_r4 / miner_r3 : the 15 sub-triples of the miner-found sextuple
             {-33215/6624, -322/65, -339416/121095, -43173/25760, 17152/94185, 46805/235872}
             (the only corpus sextuple found by a search rather than a generator) not run before.
  * p4r3   : the 97 rank-3 (certified) sub-triples of the 24 P4-census (type A/B) corpus sextuples
             (seeds_typeab.jsonl), never hub-searched (the first campaign's window was rank 4-7).
  * corpus2: the next corpus-sextuple hubs in the first campaign's B_ref order (certified rank 4-7,
             not run before), skipping hubs whose R has order 3 (DKMS 3-cycle hubs: every coset point
             is on a K3 of R-edges, the self-limiting family).
  * o4k    : the 10 order-4 triples (R of order 4, torsion Z/2 x Z/8) of certified rank 2 with
             generators found (results/P02/order4/hubs_order4k.jsonl).
"""
import gzip
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from src.p02 import corpus as C  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"
OUT = HUB / "s2"
TARGET = 35.0
SIEVE = 5.6e9
GRID = [75000, 100000, 125000, 150000, 200000]
MINER = ["-33215/6624", "-322/65", "-339416/121095", "-43173/25760", "17152/94185", "46805/235872"]


def load_jsonl(p):
    op = gzip.open if str(p).endswith(".gz") else open
    with op(p, "rt") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    return [r for r in rows if r.get("type") != "hub_list_meta"]


def prev_records():
    out = defaultdict(dict)
    for run in ("tier01", "corpus", "deep", "tier01u", "order4"):
        for f in sorted((HUB / "runs" / run / "hubs").glob("*.json")):
            if f.name.endswith(".graph.json.gz"):
                continue
            d = json.load(open(f))
            out[d["hub_id"]][run] = d
    return out


def r_order3(T):
    a, b, c = (Fraction(x) for x in T)
    A, B, Cc = a * b * c, a * b + a * c + b * c, a + b + c
    return (Cc + 3 * A) ** 2 == (A * A + 1) * (Cc * Cc - 4 * B - 3)


def write(name, rows, desc, extra=None):
    meta = {"type": "hub_list_meta", "created_utc": C.utc_now() if hasattr(C, "utc_now") else None,
            "campaign": "s2", "list": name, "description": desc, "count": len(rows)}
    if extra:
        meta.update(extra)
    p = OUT / ("hubs_%s.jsonl" % name)
    lines = [json.dumps(meta)] + [json.dumps(r, separators=(",", ":"), default=str) for r in rows]
    C.atomic_write(p, ("\n".join(lines) + "\n").encode())
    print("wrote %-40s %4d hubs" % (p.relative_to(REPO), len(rows)))
    return p


def main():
    prev = prev_records()
    ran = set(prev)
    plan = {"target_seconds": TARGET, "lists": {}}
    # ---------------------------------------------------------------- tier 0
    t01 = load_jsonl(HUB / "hubs_tier01_run.jsonl")
    t0 = [h for h in t01 if h["tier"] == 0]
    deep = {hid for hid, d in prev.items() if "deep" in d}
    classes = defaultdict(list)
    for h in t0:
        if h["hub_id"] in deep:
            continue
        d = prev[h["hub_id"]]["tier01"]
        r, N0, B0 = d["rank"], d["n_points"], d["coverage_radius"]
        t0s, tmw = d["timing"]["total_seconds"], d["timing"]["mw_seconds"]
        a = max(1e-9, t0s - tmw - N0 * N0 / SIEVE) / (N0 * B0)
        h = dict(h)
        h["q_hub"] = any(s.endswith(":Q") for s in h["sources"])
        h["prev"] = {"run": "tier01", "N": N0, "radius": B0, "seconds": round(t0s, 1)}
        if r <= 3:
            H = 7000.0
            N = N0 * (H / B0) ** (r / 2)
            h["plan"] = {"height_cap": H, "N_est": int(N), "seconds_est": round(tmw + a * N * H + N * N / SIEVE, 1)}
            classes["t0_r3"].append(h)
            continue
        best = None
        for N in GRID:
            B = B0 * (N / N0) ** (2 / r)
            t = tmw + a * N * B + N * N / SIEVE
            if best is None or t <= TARGET:
                best = (N, B, t)
        h["plan"] = {"N": best[0], "B_est": round(best[1], 1), "seconds_est": round(best[2], 1)}
        classes["t0_n%dk" % (best[0] // 1000)].append(h)
    for name, rows in classes.items():
        rows.sort(key=lambda h: (not h["q_hub"], h.get("B_ref") or 1e18))
        write(name, rows, "tier-0 hubs (sub-triples of the 5 known almost-septuples), class %s" % name)
        plan["lists"][name] = {"hubs": len(rows),
                               "seconds_est": round(sum(h["plan"]["seconds_est"] for h in rows), 1)}
    # ---------------------------------------------------------------- corpus hub list (first campaign)
    L = load_jsonl(HUB / "hubs_corpus.jsonl.gz")
    byk = {h["key"]: h for h in L}
    # miner sextuple sub-triples
    mr = {3: [], 4: []}
    for T in combinations([Fraction(x) for x in MINER], 3):
        h = byk.get(C.key_of(T))
        if h is None or h["hub_id"] in ran or not h.get("rank_certified") or h.get("rank") not in mr:
            continue
        mr[h["rank"]].append(dict(h, r_order3=r_order3(h["hub"])))
    for r, rows in mr.items():
        rows.sort(key=lambda h: h.get("B_ref") or 1e18)
        write("miner_r%d" % r, rows, "sub-triples of the miner-found sextuple %s, rank %d, not run before" % (MINER, r))
        plan["lists"]["miner_r%d" % r] = {"hubs": len(rows)}
    # the list actually run for rank 3: without hubs whose R has order 3 (7baaf161b2fe92fc, the u = -64
    # hub of the order3 generator: every coset point lies on a DKMS 3-cycle K3)
    rows = [h for h in mr[3] if not h["r_order3"]]
    write("miner_r3x", rows, "sub-triples of the miner-found sextuple %s, rank 3, not run before; the order-3 "
                             "hub 7baaf161b2fe92fc (R of order 3, a DKMS 3-cycle hub of the order3 generator) "
                             "is left out" % (MINER,))
    plan["lists"]["miner_r3x"] = {"hubs": len(rows)}
    # P4 rank-3 hubs
    recs = [r for _, r in C.read_jsonl(REPO / "results" / "P02" / C.CORPUS_DIR / C.STORE_FILES["sextuple"])
            if C.verified_ok(r)]
    seen, p4 = set(), []
    for rec in recs:
        sf = (rec.get("provenance", {}).get("seed_file") or "")
        if not sf.endswith("seeds_typeab.jsonl"):
            continue
        for T in combinations(C.fracs(rec["elements"]), 3):
            h = byk.get(C.key_of(T))
            if h is None or h["hub_id"] in ran or h["hub_id"] in seen:
                continue
            if h.get("rank") == 3 and h.get("rank_certified"):
                seen.add(h["hub_id"])
                p4.append(dict(h, r_order3=r_order3(h["hub"])))
    p4.sort(key=lambda h: h.get("B_ref") or 1e18)
    write("p4r3", p4, "certified rank-3 sub-triples of the 24 P4-census corpus sextuples, never hub-searched")
    plan["lists"]["p4r3"] = {"hubs": len(p4)}
    # corpus continuation (B_ref order), R not of order 3
    cont = []
    taken = {h["hub_id"] for rows in list(mr.values()) + [p4] for h in rows}
    for h in L:
        if not h.get("rank_window") or h["hub_id"] in ran or h["hub_id"] in taken:
            continue
        if r_order3(h["hub"]):
            continue
        cont.append(h)
        if len(cont) >= 200:
            break
    write("corpus2", cont, "next corpus-sextuple hubs in B_ref order (certified rank 4-7), R not of order 3")
    plan["lists"]["corpus2"] = {"hubs": len(cont)}
    # order-4 triples with generators
    o4 = load_jsonl(REPO / "results" / "P02" / "order4" / "hubs_order4k.jsonl")
    write("o4k", o4, "order-4 triples (R of order 4, Z/2 x Z/8), certified rank 2, generators found "
                     "(copied from results/P02/order4/hubs_order4k.jsonl)")
    plan["lists"]["o4k"] = {"hubs": len(o4)}
    # the rank-1 order-4 triples whose generator was found (stage-2 TripleMW of the order-4 search:
    # rank certified, one generator), in the same format
    o4dir = REPO / "results" / "P02" / "order4"
    seen1, o41 = set(), []
    for tr in load_jsonl(o4dir / "triples.jsonl"):
        if tr.get("type") not in (None, "triple") or tr["id"] in seen1:
            continue
        seen1.add(tr["id"])
        sp = o4dir / "search" / ("%s.json" % tr["id"])
        if not sp.exists():
            continue
        mwd = (json.load(open(sp)).get("mw") or {})
        if mwd.get("rank_certified") and mwd.get("rank_upper") == 1 and len(mwd.get("generators") or []) == 1:
            o41.append({"hub": tr["triple"], "key": tr["key"], "hub_id": tr["id"], "tier": 3,
                        "sources": ["order4k: n=%s, m=%s, W=%s" % (tr.get("n"), tr.get("m"), tr.get("W"))],
                        "rank": 1, "rank_certified": True, "regulator": mwd.get("regulator"),
                        "torsion": [8, 2], "torsion_translates": 4, "extra_x_order4": tr.get("extra_x")})
    o41.sort(key=lambda h: h["regulator"])
    write("o4k1", o41, "order-4 triples (R of order 4, Z/2 x Z/8), certified rank 1 with the generator found by "
                       "the order-4 search (results/P02/order4/search/<id>.json)")
    plan["lists"]["o4k1"] = {"hubs": len(o41)}
    C.atomic_write(OUT / "plan.json", (json.dumps(plan, indent=1) + "\n").encode())
    print(json.dumps(plan, indent=1))


if __name__ == "__main__":
    main()

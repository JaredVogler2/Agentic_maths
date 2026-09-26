#!/usr/bin/env python3
"""Breadth hubs: does each hub find exactly the corpus sextuples that contain it (its "parents")?

    python3 results/P02/hub/s2/parents_check.py        # -> results/P02/hub/s2/parents_check.json

For every record of the corpus-type runs (campaign 1 `corpus`, campaign 2 `s2_miner_r3`, `s2_miner_r4`, `s2_p4r3`,
`s2_corpus2`), compares the K3 of the record with the verified corpus sextuples that contain the hub (up to the
sign of all elements, through canonical keys):
  * found_not_parent: K3 that are not corpus sextuples containing the hub (would be new, or corpus sextuples through
    the hub that the list of parents missed);
  * parent_not_found: parents that the hub did not list (allowed only if an element of the parent has canonical height
    above the hub's radius on E_T, which this script cannot see: it reports them for inspection).
Reads the corpus sextuple store read-only.
"""
import glob
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from src.p02 import corpus as C  # noqa: E402

HUB = REPO / "results" / "P02" / "hub"
RUNS = ["corpus", "s2_miner_r3", "s2_miner_r4", "s2_p4r3", "s2_corpus2"]


def main():
    store = REPO / "results" / "P02" / C.CORPUS_DIR / C.STORE_FILES["sextuple"]
    parents = defaultdict(set)
    n_sext = 0
    for _, rec in C.read_jsonl(store):
        if not C.verified_ok(rec):
            continue
        n_sext += 1
        el = C.fracs(rec["elements"])
        k6 = C.key_of(el)
        for T in combinations(el, 3):
            parents[C.key_of(T)].add(k6)
    out = {"corpus_sextuples": n_sext, "runs": {}}
    for run in RUNS:
        t = Counter()
        odd = []
        for f in sorted(glob.glob(str(HUB / "runs" / run / "hubs" / "*.json"))):
            r = json.loads(Path(f).read_text())
            t["records"] += 1
            par = parents.get(C.key_of(C.fracs(r["hub"])), set())
            found = {o["key"] for o in r["objects"]["sextuples"]}
            t["K3"] += len(found)
            t["parents"] += len(par)
            fnp = found - par
            pnf = par - found
            t["found_not_parent"] += len(fnp)
            t["parent_not_found"] += len(pnf)
            t["hubs_exactly_parents"] += (not fnp and not pnf)
            if fnp or pnf:
                odd.append({"hub_id": r["hub_id"], "hub": r["hub"], "radius": r.get("coverage_radius"),
                            "found_not_parent": sorted(fnp), "parent_not_found": sorted(pnf),
                            "found_known_as": {o["key"]: o.get("known_as") for o in r["objects"]["sextuples"]
                                               if o["key"] in fnp},
                            "found_in_corpus": {o["key"]: o.get("in_corpus") for o in r["objects"]["sextuples"]
                                                if o["key"] in fnp}})
        out["runs"][run] = {"totals": dict(t), "exceptions": odd}
        print("%-12s records %4d  K3 %4d  parents %4d  hubs with K3 = parents exactly %4d  found-not-parent %d  "
              "parent-not-found %d" % (run, t["records"], t["K3"], t["parents"], t["hubs_exactly_parents"],
                                       t["found_not_parent"], t["parent_not_found"]))
    C.atomic_write(HUB / "s2" / "parents_check.json", (json.dumps(out, indent=1, default=str) + "\n").encode())
    return 0


if __name__ == "__main__":
    sys.exit(main())

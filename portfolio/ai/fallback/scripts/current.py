"""Rebuild the 2026 banking aggregate D and W tensors after a manual or online fetch."""
import argparse
from itertools import combinations, product
import json

from release import ROOT, Path, collect

FILE = ROOT / "evidence/banking.json"


def aggregate(panels):
    assert set(panels) == set("CGKQ")
    tables = {name: {(r["task"], r["trial"]): int(r["reward"]) for r in vals}
              for name, vals in panels.items()}
    assert all(t.keys() == tables["C"].keys() for t in tables.values())
    tasks = sorted({p[0] for p in tables["C"]})
    results = {}
    for trio in combinations("CGKQ", 3):
        records = {"fail_all": [], **{k: [] for k in trio}}
        for labels in product(range(4), repeat=3):
            scores = [tuple(tables[a][task, i] for a, i in zip(trio, labels)) for task in tasks]
            records["fail_all"].append(scores.count((0, 0, 0)))
            for a in trio:
                only = tuple(int(a == b) for b in trio)
                records[a].append(scores.count(only))
        results["".join(trio)] = records
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="directory with files named by current_sources.json")
    parser.add_argument("--include-excluded", action="store_true", help="also audit the missing-arm counts")
    args = parser.parse_args()
    observed = aggregate(collect(args.archive_dir, args.include_excluded))
    assert observed == json.loads(FILE.read_text(encoding="ascii"))
    print("PASS. All 1,024 aggregate counts agree with the 2026 archive.")

#!/usr/bin/env python3
"""Re-run a prefix of every stored seed run with the CURRENT src/p02/generators.py and compare.

For each run <name> in this directory, the first N units are re-run (same generator, same
parameters from <name>.state.json) into a scratch directory, and the resulting seed file must be
byte-identical to the stored records of units 0..N-1 (the prefix of <name>.jsonl), and the
unit lines must agree apart from their timings and the invocation fields run_id,
commit_seconds and commit_cpu_seconds.  This checks that the stored seeds are
reproducible by the code as it is now (the runs recorded the SHA-256 of the code they ran in
<name>.runs.jsonl).  Run from the repository root:

    nice -n 5 python3 -u results/P02/seeds/reproduce_prefix.py [name:N ...] >> results/P02/seeds/reproduce_prefix.log

Default prefixes: dkms:120 dkms_fast:300 order3:1500 gibbs:150 gibbs_coset:12.
"""
import json
import re
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from src.p02 import generators as G  # noqa: E402

DEFAULT = {"dkms": 120, "dkms_fast": 300, "order3": 1500, "gibbs": 150, "gibbs_coset": 12}
TIMING = re.compile(r'"(seconds|cpu_seconds|mw_seconds)":[0-9.eE+-]+')
# invocation metadata of a unit line, not results (added to unit lines by the review fixes of
# 2026-09-25; the stored ledgers predate them): dropped before the comparison
INVOCATION_FIELDS = ("run_id", "commit_seconds", "commit_cpu_seconds")


def untimed(line: bytes) -> str:
    obj = json.loads(line)
    for k in INVOCATION_FIELDS:
        obj.pop(k, None)
    return TIMING.sub('"t":0', json.dumps(obj, separators=(",", ":"), allow_nan=False))


def check(name: str, n: int) -> dict:
    st = json.loads((HERE / (name + ".state.json")).read_text())
    units = [ln for ln in (HERE / (name + ".units.jsonl")).read_bytes().splitlines() if ln.strip()]
    n = min(n, len(units))
    keys = set()
    for ln in units[:n]:
        keys.update(json.loads(ln)["new_keys"])
    stored = [ln for ln in (HERE / (name + ".jsonl")).read_bytes().splitlines() if ln.strip()]
    want = [ln for ln in stored if json.loads(ln)["key"] in keys]
    if want != stored[:len(want)]:
        return {"name": name, "ok": False, "why": "stored records of the prefix are not a file prefix"}
    d = tempfile.mkdtemp(prefix="p02_seed_repro_")
    t0 = time.time()
    G.run(st["generator"], out_dir=d, name=name, params=st["params"], max_units=n,
          budget_seconds=1e9, unit_timeout=300, verbose=False)
    got = [ln for ln in (Path(d) / (name + ".jsonl")).read_bytes().splitlines() if ln.strip()]
    got_units = [ln for ln in (Path(d) / (name + ".units.jsonl")).read_bytes().splitlines() if ln.strip()]
    same_units = [untimed(a) for a in got_units] == [untimed(b) for b in units[:n]]
    return {"name": name, "units": n, "records": len(want), "ok": got == want and same_units,
            "seeds_identical": got == want, "unit_lines_identical_apart_from_timings": same_units,
            "seconds": round(time.time() - t0, 1), "generators_sha256": G._sha256_file(REPO / "src/p02/generators.py")}


def main(argv):
    todo = dict(DEFAULT)
    if argv:
        todo = {a.split(":")[0]: int(a.split(":")[1]) for a in argv}
    ok = True
    for name, n in todo.items():
        if not (HERE / (name + ".state.json")).exists():
            continue
        r = check(name, n)
        ok = ok and r["ok"]
        print(G.utc_now(), json.dumps(r), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

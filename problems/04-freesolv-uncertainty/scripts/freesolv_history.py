"""python scripts/freesolv_history.py v031.txt database.txt (Python 3.12).
Paired GAFF release sensitivity on the identical-SMILES intersection.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import sys


def load(path, expected_digest, width):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == expected_digest
    rows = [[v.strip() for v in line.split(";")] for line in raw.decode().splitlines()
            if line and not line.startswith("#")]
    assert all(len(r) == width for r in rows)
    assert len(rows) == len({r[0] for r in rows})
    return {r[0]: r for r in rows}


old = load(sys.argv[1], "cdd7d3a71c8672eed1474e4362bbd0d264c59436def6feb37bee273c1354a197", 11)
new = load(sys.argv[2], "2d13f095713bc39b85f85dd7b4e5483fbb12fc694bf253bb1d92a4c4d484f260", 10)
assert len(old) == 643 and len(new) == 642 and new.keys() < old.keys()
assert all(old[k][2:5] == v[2:5] and old[k][7] == v[7] and old[k][-1] == v[-1]
           for k, v in new.items())
print("Shared IDs with matching names, experimental values, uncertainties, references and notes:", len(new))
print("Legacy only:", *sorted(old.keys() - new.keys()))
print("Changed SMILES excluded:", *sorted(k for k, v in new.items() if old[k][1] != v[1]))
note = "Experimental uncertainty not presently available, so assigned a default value."
flagged = {k for k, r in new.items() if r[-1] == note and float(r[4]) != 0.6}
print("Exact-note nonmodal values by experimental reference field:", len(flagged))
for key, count in sorted(Counter(new[k][7] for k in flagged).items()):
    print(key, count)
overrides = {"mobley_6195751": (-8.68, .76), "mobley_6688723": (-6.44, .38)}
for k, pair in overrides.items():
    assert k in flagged and tuple(map(float, new[k][3:5])) == pair
    print("Changelog corroborated", k, *pair)

paired = {k: v for k, v in new.items() if old[k][1] == v[1]}
sources = sorted({v[7] for v in paired.values()})
print("Paired compounds, source strings and largest group:", len(paired), len(sources),
      max(Counter(v[7] for v in paired.values()).values()))
rng = Random(173)
# The same reference-field draws are used for every scenario.
draws = [rng.choices(sources, k=len(sources)) for _ in range(5000)]
print("MAE kcal/mol weighted by experimental precision only, same weights for both releases")
print("scenario v0.31 v0.52 new-old omit_one_min omit_one_max bootstrap_p025 bootstrap_p975")
for scenario in ("file", "exact_except_two", "exact", "contains_default", "equal"):
    grouped = defaultdict(list)
    for k, r in paired.items():
        sigma = float(r[4])
        if ((scenario == "exact" and r[-1] == note)
                or (scenario == "exact_except_two" and r[-1] == note and k not in overrides)
                or (scenario == "contains_default" and "default" in r[-1])):
            sigma = .6
        w = 1 if scenario == "equal" else 1 / sigma**2
        a, b = [abs(float(row[5]) - float(r[3])) for row in (old[k], r)]
        grouped[r[7]].append((w, w * a, w * b))
    stats = {s: tuple(map(fsum, zip(*v))) for s, v in grouped.items()}

    def evaluate(keys):
        w, a, b = map(fsum, zip(*(stats[s] for s in keys)))
        return a / w, b / w, (b - a) / w

    leave = [evaluate(s for s in sources if s != omit)[2] for omit in sources]
    boot = sorted(evaluate(d)[2] for d in draws)
    print(scenario, *("%.6f" % x for x in (*evaluate(sources), min(leave), max(leave),
                                           boot[124], boot[4874])))

# Track one continuous path from equal weights to the recorded precisions.
# Bisection brackets one root, without assuming it is the unique crossing.
def weighted_gap(power):
    return fsum((abs(float(r[5]) - float(r[3])) - abs(float(old[k][5]) - float(r[3])))
                * float(r[4]) ** (-2 * power) for k, r in paired.items())


lo, hi = 0., 1.
assert weighted_gap(lo) < 0 < weighted_gap(hi)
for _ in range(24):
    mid = (lo + hi) / 2
    if weighted_gap(mid) > 0:
        hi = mid
    else:
        lo = mid
print("One approximate sign change, weights = (1/sigma^2)^power: %.8f to %.8f" % (lo, hi))

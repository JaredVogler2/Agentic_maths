"""Scale-free staffing audit. Python 3.12, standard library, assertions required.

Input CA-RCPSP by Uddin et al., CC BY 4.0, doi:10.5281/zenodo.20553817.
Read the pinned upstream tree listed in REPRODUCE.md. See OCCUPANCY.md.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from graphlib import TopologicalSorter
from itertools import combinations
import json
from pathlib import Path
import sys


def analyze(d):
    skills = {r["resource_id"]: set(r["skills"]) for r in d["resources"]}
    tasks = {t["task_id"]: t for t in d["tasks"]}
    assert len(skills) == len(d["resources"]) and len(tasks) == len(d["tasks"])
    req = {i: set(t["required_skills"]) for i, t in tasks.items()}
    dur = {i: F(t["duration"]) for i, t in tasks.items()}
    assert min(dur.values()) > 0
    assert all(1 <= len(req[i]) == len(tasks[i]["required_skills"]) <= 2 for i in req)
    all_skills = sorted(set.union(*req.values()))
    assert set(all_skills) <= set.union(*skills.values())
    uncovered = [i for i in req if not any(req[i] <= s for s in skills.values())]
    # With at most two skills, a pair suffices exactly when a single fails.
    work_min = sum(dur.values()) + sum(dur[i] for i in uncovered)
    work_max = sum(dur[i]*len(req[i]) for i in req)

    pred = {i: [] for i in req}
    for i, j in d["dependencies"]:
        pred[j].append(i)
    chains = {}
    for i in TopologicalSorter(pred).static_order():
        total, path = max((chains[j] for j in pred[i]), default=(F(0), []))
        chains[i] = (total + dur[i], path + [i])
    longest, path = max(chains.values())
    # The selected cut has coefficients 1/capacity on its tasks, zero elsewhere.
    cut = (longest, "path:" + "+".join(path), 1, set(path))
    for size in range(1, len(all_skills)+1):
        for subset in combinations(all_skills, size):
            eligible = sum(not s.isdisjoint(subset) for s in skills.values())
            required = {i for i in req if not req[i].isdisjoint(subset)}
            load = sum(dur[i] for i in required) / eligible
            if load > cut[0]:
                cut = (load, "+".join(subset), eligible, required)
    return skills, req, dur, uncovered, work_min, work_max, cut


def check_witness(d, scores, witness, work_max):
    """Read the two feasible schedules and verify exact occupancy after scaling."""
    s = d["scenario_id"]
    tasks = {t["task_id"]: t for t in d["tasks"]}
    skills = {r["resource_id"]: set(r["skills"]) for r in d["resources"]}
    rows = [z for z in witness if z["scenario"] == s]
    assert len(rows) == len(tasks) and {z["task"] for z in rows} == tasks.keys()
    u, minutes = F(scores["resource_utilization"]), 60*F(scores["makespan_hours"])
    scale = u*minutes*len(skills)/work_max
    slots = {w: [] for w in skills}
    start, end = {}, {}
    for z in rows:
        i = z["task"]
        t = tasks[i]
        assert t["earliest_start"] is None and t["deadline"] is None
        span = scale * F(t["duration"])
        at = z["start_units"]
        start[i] = minutes - span if at == "END" else scale * F(at)
        end[i] = start[i] + span
        team = z["assigned_in_skill_order"].split("+")
        assert len(set(team)) == len(team) == len(t["required_skills"])
        for w, skill in zip(team, t["required_skills"], strict=True):
            assert skill in skills[w]
            # Every member has a skill no other teammate can supply.
            assert all(skill not in skills[v] for v in team if v != w)
            slots[w].append((start[i], end[i]))
    assert min(start.values()) == 0 and max(end.values()) == minutes
    assert all(end[i] <= start[j] for i, j in d["dependencies"])
    busy = F(0)
    for v in slots.values():
        v.sort()
        assert all(a[1] <= b[0] for a, b in zip(v, v[1:]))
        busy += sum(b - a for a, b in v)
    assert busy / (minutes*len(skills)) == u
    # Monday 6 January 2025. The evening witness ends before midnight.
    cal = d["calendar_requirements"]
    assert "2025-01-06" not in cal["holidays"]
    assert cal["lunch_break"] == {"start": "12:00", "end": "13:00"}
    a, b, available = ("08:00", "17:00", 240) if len(tasks) == 6 else ("17:00", "01:00", 420)
    assert any(0 in sh["days"] and sh["start"] == a and sh["end"] == b for sh in cal["shifts"])
    assert minutes <= available
    return scale


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main(root):
    scores = [z for z in read(root/"results/per_scenario_results.csv") if z["success"] == "True"]
    witness = read(Path("results/occupancy_witnesses.csv"))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("scenario solver tasks resources no_single first_no_single min_work max_work "
                 "bottleneck capacity lower_span occupancy_ceiling reported_occupancy excluded "
                 "stretch_needed excluded_at_1.25 low_scale high_scale witness_scale snapshot_fits".split())
    counts = Counter()
    feasible_scales = []
    for path in sorted(root.glob("scenarios/*/*.json")):
        d = json.loads(path.read_text(), parse_float=str)
        assert d["scenario_id"] == path.stem
        skills, req, dur, missing, wmin, wmax, cut = analyze(d)
        n = len(skills)
        counts.update(tasks=len(req), no_single=len(missing), cases=1)
        assert missing
        bound, desc, cap, use = cut
        ceiling = wmax/(n*bound)
        for z in scores:
            if z["scenario"] != path.stem:
                continue
            # Printed makespans and utilizations on .01 h and .001 grids.
            u, minutes = F(z["resource_utilization"]), 60*F(z["makespan_hours"])
            lo, hi = u-F(1, 2000), u+F(1, 2000)
            early, late = minutes-F(3, 10), minutes+F(3, 10)
            assert early > 0 and lo > 0
            blocked = ceiling < lo
            b = [dur[i]*(len(req[i]) - n*lo*(i in use)/cap) for i in req]
            pos, neg = sum(x for x in b if x > 0), -sum(x for x in b if x < 0)
            assert pos > 0
            needed = max(F(1), neg/pos)
            assert blocked == (needed > 1)
            snap = any(lo*n <= k <= hi*n for k in range(n+1))
            counts.update(rows=1, excluded=blocked, robust=(needed > F(5, 4)), snapshots=snap)
            low = early*n*lo/wmax
            high = min(late/bound, late*n*hi/wmin)
            scale = ""
            if not blocked:
                scale = check_witness(d, z, witness, wmax)
                assert low <= scale <= high
                feasible_scales.append((low, high))
            out.writerow([path.stem, z["solver"], len(req), n, len(missing), missing[0],
                          wmin, wmax, desc, cap, bound, ceiling, u, int(blocked), needed,
                          int(needed > F(5, 4)), low, high, scale, int(snap)])
    assert counts == dict(tasks=2819, no_single=531, cases=12, rows=30,
                          excluded=26, robust=24, snapshots=1)
    assert counts["rows"] == len(scores)
    assert len(feasible_scales) == 4
    assert all(a[1] < b[0] or b[1] < a[0] for a, b in combinations(feasible_scales, 2))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1]) / "data")

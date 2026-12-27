"""Construct and check a fixed-duration, skill-cover schedule on public CA-RCPSP data.

Uddin et al., https://doi.org/10.5281/zenodo.20553817, CC BY 4.0.
Input snapshot aftab-fr/carm-plus-dataset at 0f821688f5067e7fa55d26167d9b110803c048bc.
This is an explicit alternative model, independent of the upstream solver.
"""
import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal
from functools import cache
from itertools import combinations
from pathlib import Path

CASE = "medium_multi_shift_factory_150"


def load(root):
    p = root / f"data/scenarios/medium/{CASE}.json"
    data = json.loads(p.read_text(), parse_float=Decimal)
    if data["scenario_id"] != CASE:
        raise ValueError("Wrong instance")
    return data


def build(data):
    tasks = {t["task_id"]: t for t in data["tasks"]}
    skills = {r["resource_id"]: set(r["skills"]) for r in data["resources"]}
    before, after = defaultdict(set), defaultdict(set)
    for a, b in data["dependencies"]:
        before[b].add(a)
        after[a].add(b)

    @cache
    def tails(t):
        return tasks[t]["duration"] + max((tails(u) for u in after[t]), default=0)

    @cache
    def teams(required):
        available = [s for s in skills if skills[s].intersection(required)]
        return [group for k in range(1, len(required) + 1)
                for group in combinations(available, k)
                if set(required) <= set.union(*(skills[s] for s in group))
                and ("cnc_operation" in required or "W006" not in group)]

    queue = sorted(tasks, key=lambda t: (-tails(t), t))
    done, free = {}, defaultdict(int)
    now = Decimal(0)
    while queue:
        for t in queue.copy():
            if any(a not in done or done[a] > now for a in before[t]):
                continue
            choices = teams(tuple(tasks[t]["required_skills"]))
            group = next((g for g in choices if all(free[s] <= now for s in g)), ())
            if group:
                done[t] = now + tasks[t]["duration"]
                for s in group:
                    free[s] = done[t]
                queue.remove(t)
                yield t, now, done[t], "+".join(group)
        if queue:
            now = min(time for time in done.values() if time > now)


def verify(data, witness, root):
    """Read the CSV independently. Test each task, skill, precedence and overlap."""
    with witness.open() as source:
        rows = list(csv.DictReader(source))
    tasks = {t["task_id"]: t for t in data["tasks"]}
    resources = {r["resource_id"]: r for r in data["resources"]}
    need = [t for t in tasks.values() if "cnc_operation" in t["required_skills"]]
    eligible = [r for r in resources if "cnc_operation" in resources[r]["skills"]]
    bound = sum(t["duration"] for t in need)
    assert eligible == ["W006"]
    assert len(rows) == len(tasks) == len(data["tasks"]) == 150
    assert {r["task"] for r in rows} == set(tasks)
    start, finish, occupied = {}, {}, defaultdict(list)
    for row in rows:
        k = row["task"]
        t = tasks[k]
        assert t["earliest_start"] is None and t["deadline"] is None
        start[k], finish[k] = Decimal(row["start_min"]), Decimal(row["finish_min"])
        assert start[k] >= 0 and finish[k] - start[k] == t["duration"] > 0
        covered = set()
        for worker in row["team"].split("+"):
            covered.update(resources[worker]["skills"])
            occupied[worker].append((start[k], finish[k]))
        assert set(t["required_skills"]) <= covered
    for a, b in data["dependencies"]:
        assert finish[a] <= start[b]
    for jobs in occupied.values():
        jobs.sort()
        assert all(x[1] <= y[0] for x, y in zip(jobs, jobs[1:]))
    # Monday 6 January 2025, continuous work in the first four hours.
    cal = data["calendar_requirements"]
    assert "2025-01-06" not in cal["holidays"]
    assert any(0 in s["days"] and s["start"] == "08:00" and s["end"] >= "12:00"
               for s in cal["shifts"] if s["name"] == "day")
    assert cal["lunch_break"]["start"] == "12:00"
    assert min(start.values()) == 0 and max(finish.values()) <= 240
    assert max(finish.values()) == bound
    print(f"{CASE}, fixed durations in minutes, Monday 2025-01-06 at 08:00")
    print(f"{len(tasks)} tasks, {len(data['dependencies'])} dependencies, {len(resources)} resources")
    print(f"Only W006 covers cnc_operation. {len(need)} tasks use {bound} minutes.")
    print(f"Verified makespan {max(finish.values())} min = {max(finish.values()) / 60} h.")
    with (root / "data/results/per_scenario_results.csv").open() as source:
        for row in csv.DictReader(source):
            if row["scenario"] == CASE and row["success"] == "True":
                minutes = Decimal(row["makespan_hours"]) * 60
                print(f"{row['solver']} reports {minutes} min, "
                      f"difference from bound {minutes - bound:+.2f} min.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    instance = load(args.dataset)
    if not args.verify_only:
        with args.witness.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["task", "start_min", "finish_min", "team"])
            writer.writerows(build(instance))
    verify(instance, args.witness, args.dataset)

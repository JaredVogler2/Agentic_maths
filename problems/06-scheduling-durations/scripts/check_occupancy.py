"""Independent replay via the earlier resource weights and integer event times.

Reads the pinned CA-RCPSP data (Uddin et al., CC BY 4.0) plus team_bounds.csv
and occupancy_witnesses.csv. No imports from the new solver or its output.
"""
import csv
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys


def units(x, n):
    y = Decimal(x)*n
    assert y == int(y)
    return int(y)


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def demands(data, w):
    # Team choices as unordered sets. Use each requirement only once.
    skills = {r["resource_id"]: set(r["skills"]) for r in data["resources"]}
    choices = {}
    for size in (1, 2):
        for team in combinations(skills, size):
            covered = set.union(*(skills[r] for r in team))
            for k in range(1, min(len(covered), 2)+1):
                for req in combinations(sorted(covered), k):
                    price = sum(w.get(i, 0) for i in team)
                    count, cost = choices.get(req, (3, sum(w.values())+1))
                    choices[req] = min(size, count), min(price, cost)
    demand = []
    for t in data["tasks"]:
        req = tuple(sorted(t["required_skills"]))
        count, price = choices[req]
        demand.append((units(t["duration"], 100), len(req), count, price))
    return demand


def integrate(data, rows, u, work):
    # Raw durations in hundredths, scaled again so the target horizon is integral.
    resources = {r["resource_id"]: r["skills"] for r in data["resources"]}
    multiplier = len(resources)*u
    horizon = 1000*work
    d = {t["task_id"]: t for t in data["tasks"]}
    times, events = {}, []
    for row in rows:
        i = row["task"]
        delta = units(d[i]["duration"], 100)*multiplier
        raw = row["start_units"]
        start = horizon-delta if raw == "END" else units(raw, 100)*multiplier
        times[i] = start, start+delta
        team = row["assigned_in_skill_order"].split("+")
        union = set().union(*(resources[w] for w in team))
        assert set(d[i]["required_skills"]) <= union and len(team) <= len(d[i]["required_skills"])
        events.extend([(start, 1, team), (start+delta, -1, team)])
    assert d.keys() == times.keys() and len(rows) == len(d)
    assert all(times[i][1] <= times[j][0] for i, j in data["dependencies"])
    active = set()
    area = last = 0
    assert min(events)[0] == 0 and max(events)[0] == horizon
    for at, sign, team in sorted(events):
        area += (at-last)*len(active)
        last = at
        for w in team:
            if sign == -1:
                active.remove(w)
            else:
                assert w not in active
                active.add(w)
    assert not active and area*1000 == horizon*len(resources)*u


def radius(value):
    """Half a unit in the last digit physically present in the source CSV."""
    return F(1, 2*10**len(value.split(".")[1]))


def main(root):
    weights = {r["scenario"]: r["weights"] for r in table(Path("results/team_bounds.csv"))}
    witnesses = table(Path("results/occupancy_witnesses.csv"))
    scores = table(root/"results/per_scenario_results.csv")
    total = missing = fixed = variable = positive = 0
    broad_intervals = []
    broad_robust = 0
    for path in sorted(root.glob("scenarios/*/*.json")):
        s = path.stem
        data = json.loads(path.read_text(), parse_float=Decimal)
        n = len(data["resources"])
        w = {i: int(z) for i, z in (item.split("=") for item in weights[s].split())}
        assert w.keys() <= {r["resource_id"] for r in data["resources"]} and min(w.values()) > 0
        cost = demands(data, w)
        total += len(cost)
        missing += sum(count == 2 for _, _, count, _ in cost)
        cap = sum(w.values())
        weighted = sum(d*j for d, _, _, j in cost)
        longest = max(d for d, _, _, _ in cost)
        if longest*cap > weighted:
            idx = next(i for i, item in enumerate(cost) if item[0] == longest)
            cap = 1
            cost = [(d, k, c, int(i == idx)) for i, (d, k, c, _) in enumerate(cost)]
        for row in scores:
            if row["scenario"] != s or row["success"] != "True":
                continue
            u = units(row["resource_utilization"], 1000)
            coeff = [d*(cap*2000*k - n*(2*u-1)*j) for d, k, _, j in cost]
            blocked = sum(coeff) < 0
            fixed += blocked
            variable += sum(max(4*b, 5*b) for b in coeff) < 0
            # Sensitivity to reading shortened decimals literally. Durations
            # here are in hundredths of their source units.
            e = radius(row["resource_utilization"])
            f = radius(row["makespan_hours"])
            hour = F(row["makespan_hours"])
            lower, upper = F(u, 1000)-e, F(u, 1000)+e
            broad = [d*(cap*k-n*lower*j) for d, k, _, j in cost]
            assert (sum(broad) < 0) == blocked
            broad_robust += sum(max(4*b, 5*b) for b in broad) < 0
            if not blocked:
                wmax = sum(d*k for d, k, _, _ in cost)
                wmin = sum(d*c for d, _, c, _ in cost)
                price = sum(d*j for d, _, _, j in cost)
                c_lo = 6000*(hour-f)*n*lower/wmax
                c_hi = 6000*(hour+f)*min(n*upper/wmin, F(cap, price))
                assert c_lo <= c_hi
                broad_intervals.append((c_lo, c_hi))
                rows = [r for r in witnesses if r["scenario"] == s]
                integrate(data, rows, u, sum(d*k for d, k, _, _ in cost))
                positive += 1
    assert all(i[1] < j[0] or j[1] < i[0] for i, j in combinations(broad_intervals, 2))
    assert broad_robust == variable
    print("Printed-place sensitivity, disjoint witness intervals", len(broad_intervals))
    print("Printed-place sensitivity, excluded at 1.25 stretch", broad_robust)
    print("Tasks and tasks without single cover", total, missing)
    print("Excluded under fixed scale and 1.25 stretch", fixed, variable)
    print("Witnesses passing event integration", positive)
    assert (total, missing, fixed, variable, positive) == (2819, 531, 26, 24, 4)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1])/"data")

"""Compare successful reported makespans with a necessary single-task bound.

Source: Uddin et al., CA-RCPSP dataset, https://doi.org/10.5281/zenodo.20553817
CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Output derives maxima,
comparisons and counts from the archived JSON and CSV, without running solvers.

Reproduce with Python 3.9+ from this script's directory:
  git clone https://github.com/aftab-fr/carm-plus-dataset.git
  git -C carm-plus-dataset checkout --detach 0f821688f5067e7fa55d26167d9b110803c048bc
  python3 check_schedule.py carm-plus-dataset

Interpretation requires mandatory tasks, fixed durations in hours, and elapsed
project makespans covering every task. Confirm semantics and versions first.
"""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path


def audit(root):
    data = root / "data"
    longest = {}
    for path in sorted((data / "scenarios").glob("*/*.json")):
        instance = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
        name = instance["scenario_id"]
        if name in longest or name != path.stem:
            raise ValueError(f"Duplicate or mismatched scenario ID in {path}")
        longest[name] = max(instance["tasks"], key=lambda t: t["duration"])

    below = successful = excluded = 0
    seen = set()
    print("scenario,solver,longest_task,raw_duration,makespan_hours,below_raw_duration")
    with (data / "results/per_scenario_results.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        for row in csv.DictReader(source):
            name, solver = row["scenario"], row["solver"]
            if (name, solver) in seen or row["success"] not in {"True", "False"}:
                raise ValueError(f"Unexpected result: {row}")
            seen.add((name, solver))
            task = longest[name]
            if row["success"] == "False":
                excluded += 1
                continue
            elapsed = Decimal(row["makespan_hours"])
            short = elapsed < task["duration"]
            below += short
            successful += 1
            print(name, solver, task["task_id"], task["duration"], elapsed, short, sep=",")
    if {name for name, _ in seen} != set(longest) or not successful:
        raise ValueError("Incomplete inputs")
    print(f"Scenarios {len(longest)}, successful {successful}, excluded {excluded}, "
          f"below longest raw task duration {below}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_root", type=Path)
    audit(parser.parse_args().dataset_root)

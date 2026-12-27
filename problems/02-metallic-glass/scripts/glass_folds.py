"""Construct five element-set-disjoint outer folds on the archived alloys.

Keep glass.py alongside this script. Run python glass_folds.py > folds.csv
or python glass_folds.py /path/to/CrabNet > folds.csv. Validation and tuning
must also use disjoint groups within each outer training partition.
"""
import csv
import sys
from collections import Counter, defaultdict
from glass import elements, read


def main():
    formulas = {}
    groups = defaultdict(Counter)
    for i in range(5):
        for formula, (y, _) in read(f"data/matbench_cv/glass/test{i}.csv").items():
            key = tuple(sorted(elements(formula)))
            if len(key) == 1:
                continue
            assert len(key) in (2, 3) and formula not in formulas
            formulas[formula] = (key, y)
            groups[key][y] += 1

    # Per-fold quotas for negative and positive rows, stratified by arity.
    # Counts differ by at most one in each cell and each fold totals 1135.
    targets = {
        2: [(45, 57), (45, 57), (45, 58), (45, 58), (44, 58)],
        3: [(283, 750), (283, 750), (283, 749), (283, 749), (284, 749)],
    }
    assignment = {}
    for arity, target in targets.items():
        remaining = [list(pair) for pair in target]
        keys = (k for k in groups if len(k) == arity)
        for key in sorted(keys, key=lambda k: (-sum(groups[k].values()), k)):
            neg, pos = groups[key][0], groups[key][1]
            # A 3:1 weight for the rarer negatives was picked for feasibility
            # on these data. It has no optimality or predictive interpretation.
            fold = max(range(5), key=lambda i: 3 * neg * remaining[i][0] + pos * remaining[i][1])
            assignment[key] = fold
            remaining[fold][0] -= neg
            remaining[fold][1] -= pos
        assert remaining == [[0, 0]] * 5

    counts = Counter((assignment[k], len(k), y) for k, y in formulas.values())
    for i in range(5):
        for n in targets:
            assert (counts[i, n, 0], counts[i, n, 1]) == targets[n][i]
    assert len(formulas) == 5675 and len(assignment) == 393
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("system", "fold"))
    for key, fold in sorted(assignment.items()):
        writer.writerow(("-".join(key), fold))


if __name__ == "__main__":
    main()

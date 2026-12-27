"""python glass_baseline.py [CrabNet checkout] < folds.csv

NumPy 2.3.5 tested. An exploratory 1-nearest-neighbor baseline for the 5,675
alloys. Each fold trains on all other rows. No validation or tuning.
"""
from collections import Counter
import csv
import re
import sys
import numpy as np
from glass import elements, read


def fractions(formula):
    # Only the flat or once-parenthesized grammar found in these files.
    counts = Counter()
    groups = re.findall(r"\([A-Za-z0-9.]+\)[0-9.]*|[A-Z][a-z]?[0-9.]*", formula)
    assert "".join(groups) == formula
    for group in groups:
        text, _, multiplier = group.lstrip("(").partition(")")
        parts = re.findall(r"([A-Z][a-z]?)([0-9.]*)", text)
        assert "".join(a + b for a, b in parts) == text
        for symbol, value in parts:
            counts[symbol] += float(value or 1) * float(multiplier or 1)
    assert set(counts) == elements(formula) and min(counts.values()) > 0
    return {s: n / sum(counts.values()) for s, n in counts.items()}


def evaluate(x, y, folds):
    norm = (x * x).sum(axis=1)
    predictions = np.zeros_like(y)
    for fold in range(5):
        test = folds == fold
        train = ~test
        d2 = norm[test, None] + norm[None, train] - 2 * x[test] @ x[train].T
        tied = d2 <= d2.min(axis=1, keepdims=True) + 1e-12
        predictions[test] = 2 * (tied @ y[train]) >= tied.sum(axis=1)
    correct = [int(sum((predictions == c) & (y == c))) for c in (0, 1)]
    recall = [correct[c] / int(sum(y == c)) for c in (0, 1)]
    print("TN, TP", *correct, "balanced accuracy", round(sum(recall) / 2, 6))


def main():
    assignment = {r["system"]: int(r["fold"]) for r in csv.DictReader(sys.stdin)}
    assert set(assignment.values()) == set(range(5))
    rows = [(fractions(f), y, i, assignment["-".join(sorted(elements(f)))])
            for i in range(5)
            for f, (y, _) in read(f"data/matbench_cv/glass/test{i}.csv").items()
            if len(elements(f)) > 1]
    assert len(rows) == 5675
    symbols = sorted({s for x, *_ in rows for s in x})
    x = np.array([[v.get(s, 0) for s in symbols] for v, *_ in rows])
    y, archived, grouped = np.array([r[1:] for r in rows]).T
    for label, folds in [("Archived", archived), ("Disjoint", grouped)]:
        print(label, end=" ")
        evaluate(x, y, folds)


if __name__ == "__main__":
    main()

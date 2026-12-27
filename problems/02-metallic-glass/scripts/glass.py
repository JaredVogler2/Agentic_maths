"""Audit the Wang et al. archived alloy predictions. Python 3.9+.

Run python glass.py to read 35 CSVs from the pinned archive, or pass a local
checkout of that revision as the argument. Only Python's standard library is used.
"""
import csv
import io
import math
from collections import Counter
from pathlib import Path
import re
import sys
from urllib.request import urlopen

REVISION = "457b4d4835737ecbe4dd33e53174bd818bd82143"
BASE = f"https://raw.githubusercontent.com/anthony-wang/CrabNet/{REVISION}/"
MODELS = ("mat2vec", "onehot", "roost", "rf")


def read(path, label="target"):
    if len(sys.argv) > 1:
        data = (Path(sys.argv[1]) / path).read_bytes()
    else:
        with urlopen(BASE + path, timeout=45) as response:
            data = response.read()
    rows = {}
    for row in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        formula = row["formula"]
        assert formula not in rows and float(row[label]) in (0, 1)
        rows[formula] = int(float(row[label])), float(row.get("predicted", 0))
    return rows


def elements(formula):
    # This archive uses only element symbols, amounts and parentheses.
    assert re.fullmatch(r"(?:[A-Z][a-z]?|[0-9().])+", formula)
    return frozenset(re.findall("[A-Z][a-z]?", formula))


def main():
    totals, correct, omitted = Counter(), Counter(), set()
    universe, tested, groups = set(), set(), set()
    for fold in range(5):
        train, val, test = [
            read(f"data/matbench_cv/glass/{part}{fold}.csv")
            for part in ("train", "val", "test")
        ]
        full = {**train, **val, **test}
        assert len(full) == len(train) + len(val) + len(test) == 5680
        assert not universe or universe == set(full.items())
        universe = set(full.items())
        assert not tested.intersection(test)
        tested.update(test)
        seen = set(map(elements, train)) | set(map(elements, val))
        expected = {f: y for f, (y, _) in test.items() if len(elements(f)) > 1}
        missing = set(test) - expected.keys()
        assert all(test[f][0] == 0 for f in missing)
        omitted.update(missing)
        held = {f for f in expected if elements(f) not in seen}
        groups.update(map(elements, held))
        totals.update((len(elements(f)), expected[f]) for f in held)
        for model in MODELS:
            name = (f"test_results_glass{fold}_model_300_epochs.csv" if model == "roost"
                    else f"glass_test_output_cv{fold}.csv")
            path = f"publication_predictions/{model}_matbench__predictions/{name}"
            preds = read(path, "actual")
            assert {f: y for f, (y, _) in preds.items()} == expected
            # Raw scores can exceed [0, 1]. The 0.5 threshold is an audit choice.
            assert all(math.isfinite(p) for _, p in preds.values())
            correct[model] += sum((preds[f][1] >= 0.5) == expected[f] for f in held)
    assert len(tested) == 5680
    print("Formulas in all four prediction sets", len(tested) - len(omitted))
    print("Unscored single elements (all negative)", *sorted(omitted))
    print("Alloy rows with unseen element sets", sum(totals.values()), "systems", len(groups))
    for size in (2, 3):
        print(size, "elements, positives", totals[size, 1], "negatives", totals[size, 0])
    print("Correct on these rows at 0.5", dict(correct))
    print("Always positive, correct", sum(n for (_, y), n in totals.items() if y))


if __name__ == "__main__":
    main()

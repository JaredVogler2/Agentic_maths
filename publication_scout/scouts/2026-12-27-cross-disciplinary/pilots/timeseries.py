"""Pass tsml-eval results/classification/Univariate as the argument.
Do not select on a test split in deployment. This measures instability in archived rankings.
"""
import csv
from fractions import Fraction
from pathlib import Path
from statistics import mean
import sys

models = "InceptionTime H-InceptionTime LITETime ResNet Hydra MiniROCKET HC2".split()
data = {}
for model in models:
    with (Path(sys.argv[1]) / (model + "_accuracy.csv")).open(newline="") as f:
        reader = csv.reader(f)
        assert next(reader)[1:] == list(map(str, range(30)))
        data[model] = {}
        for task, *values in reader:
            assert task not in data[model] and len(values) == 30
            scores = list(map(Fraction, values))
            assert 0 <= min(scores) <= max(scores) <= 1
            data[model][task] = scores
tasks = sorted(set.intersection(*(set(d) for d in data.values())))
print("Common datasets", len(tasks))
for budget, start in [(1,1), (1,10), (3,10), (5,10), (10,10)]:
    gaps = []
    ties = 0
    for task in tasks:
        first = {m: mean(data[m][task][:budget]) for m in models}
        rest = {m: mean(data[m][task][start:]) for m in models}
        winners = [m for m in models if first[m] == max(first.values())]
        ties += len(winners) > 1
        regret = [max(rest.values()) - rest[m] for m in winners]
        gaps.append((min(regret), mean(regret), max(regret)))
    print("First", budget, "columns, evaluate from", start, "tied datasets", ties, "mean gap in pp (best/uniform/worst ties)",
          *(f"{float(100*mean(col)):.6f}" for col in zip(*gaps)))

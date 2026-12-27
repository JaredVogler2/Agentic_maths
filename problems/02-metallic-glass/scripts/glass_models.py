"""Run in the problem folder. See the 2026-12-27 entry for dependency versions.
python scripts/glass_models.py [CrabNet checkout] < folds.csv
"""
from collections import Counter, defaultdict
import csv
import sys

import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import balanced_accuracy_score
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits
from glass import elements, read
from glass_baseline import fractions


def grouped_split(labels, seed):
    # Perturb ordering by size. Accept the first exact assignment without
    # considering any model score. Copy the arity/class quotas from glass_folds.
    targets = {
        2: [(45, 57), (45, 57), (45, 58), (45, 58), (44, 58)],
        3: [(283, 750), (283, 750), (283, 749), (283, 749), (284, 749)],
    }
    rng = np.random.default_rng(seed)
    assignment = {}
    for n, quotas in targets.items():
        keys = sorted(k for k in labels if k.count("-") + 1 == n)
        for attempt in range(10000):
            remaining = [list(pair) for pair in quotas]
            ordered = sorted(keys, key=lambda k: -sum(labels[k].values()) * rng.uniform(.65, 1.35))
            for k in ordered:
                neg, pos = labels[k][0], labels[k][1]
                fold = max(range(5), key=lambda i: 3 * neg * remaining[i][0] + pos * remaining[i][1])
                assignment[k] = fold
                remaining[fold][0] -= neg
                remaining[fold][1] -= pos
            if remaining == [[0, 0]] * 5:
                break
        else:
            raise RuntimeError("No assignment satisfying quotas")
    return assignment


def fit_predict(x, y, folds, name, seed):
    out = np.full(len(y), -1)
    for i in range(5):
        train, test = folds != i, folds == i
        if name == "MLP":
            model = MLPClassifier(hidden_layer_sizes=(64, 32), random_state=seed)
            xx, yy = x[train], y[train]
            for _ in range(40):
                model.partial_fit(xx, yy, classes=[0, 1])
        else:
            model = ExtraTreesClassifier(n_estimators=100, random_state=seed, n_jobs=1)
            model.fit(x[train], y[train])
        out[test] = model.predict(x[test])
    assert (out >= 0).all()
    return out


def main():
    base = {r["system"]: int(r["fold"]) for r in csv.DictReader(sys.stdin)}
    rows = [(fractions(f), y, i, "-".join(sorted(elements(f))))
            for i in range(5)
            for f, (y, _) in read(f"data/matbench_cv/glass/test{i}.csv").items()
            if len(elements(f)) > 1]
    labels = defaultdict(Counter)
    for _, y, _, k in rows:
        labels[k][y] += 1
    assert len(rows) == 5675 and len(labels) == 393 and labels.keys() == base.keys()
    symbols = sorted({s for x, *_ in rows for s in x})
    x = np.array([[v.get(s, 0) for s in symbols] for v, *_ in rows])
    y, archived = np.array([(b, i) for _, b, i, _ in rows]).T
    keys = [r[3] for r in rows]
    systems, gid = np.unique(keys, return_inverse=True)
    partitions = {"archive": archived}
    for name, split in [("group0", base), ("group1", grouped_split(labels, 171)),
                        ("group2", grouped_split(labels, 372))]:
        folds = np.array([split[k] for k in keys])
        for i in range(5):
            assert list(np.bincount(y[folds == i])) == [328, 807]
            assert not set(gid[folds == i]).intersection(gid[folds != i])
        assert all(not np.array_equal(folds, p) for p in partitions.values())
        partitions[name] = folds

    # Each bootstrap sample draws 393 whole systems with replacement.
    # Reuse identical draws across models and splits. Keep fitted predictions fixed.
    draws = np.random.default_rng(731).integers(0, len(systems), size=(5000, len(systems)))
    boot = {}
    print("split model seed specificity sensitivity balanced_accuracy")
    for split, folds in partitions.items():
        for name in ("MLP", "ExtraTrees"):
            correctness = []
            for seed in (7, 23, 61):
                p = fit_predict(x, y, folds, name, seed)
                correct = p == y
                specificity, sensitivity = [correct[y == i].mean() for i in (0, 1)]
                score = (specificity + sensitivity) / 2
                assert abs(score - balanced_accuracy_score(y, p)) < 1e-12
                print(split, name, seed, "%.6f %.6f %.6f" % (specificity, sensitivity, score), flush=True)
                correctness.append(correct)
            # Compute pooled class recalls for every bootstrap replicate.
            avg = np.mean(correctness, axis=0)
            scores = np.zeros(len(draws) + 1)
            for i in range(2):
                totals = np.bincount(gid, weights=y == i)
                hits = np.bincount(gid, weights=(y == i) * avg)
                scores[0] += 0.5 * hits.sum() / totals.sum()
                scores[1:] += 0.5 * hits[draws].sum(axis=1) / totals[draws].sum(axis=1)
            boot[split, name] = scores

    print("seed-mean scores or paired differences and central 95% whole-system bootstrap ranges")
    def show(label, v):
        print(label, "%.6f %.6f %.6f" % (v[0], *np.quantile(v[1:], [.025, .975])))

    for name in ("MLP", "ExtraTrees"):
        boot["group_mean", name] = np.mean([boot[f"group{i}", name] for i in range(3)], axis=0)
        for split in ("archive", "group_mean"):
            show(f"{name} {split}", boot[split, name])
        show(f"{name} grouped-archive", boot["group_mean", name] - boot["archive", name])
    for split in [*partitions, "group_mean"]:
        show(f"{split} ExtraTrees-MLP", boot[split, "ExtraTrees"] - boot[split, "MLP"])


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()

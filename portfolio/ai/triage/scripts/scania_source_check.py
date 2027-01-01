"""Optional independent parsing and fit check using local Scania v3 CSVs only.

The primary source script pins the six files. This implementation shares
those checksums, the fixed analysis recipe and the ExtraTrees library.
It separately parses landmarks, estimates class multipliers and recovers
the held-out queues, tables and pointwise differences.
"""
import argparse
import csv
import json
import os
import random
from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from itertools import groupby
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from scania_source import FILES, verify_file

ROOT = Path(__file__).resolve().parents[1]
# Loss reduction from issuing grade 4 instead of 0, in order of true class.
SAVE = np.array([-10, 191, 292, 393, 500])
# Rows here are possible actions and columns are actual outcomes.
LOSS = np.array([[0, 200, 300, 400, 500],
                 [7, 0, 200, 300, 400],
                 [8, 7, 0, 200, 300],
                 [9, 8, 7, 0, 200],
                 [10, 9, 8, 7, 0]])


def read(folder, filename):
    verify_file(folder/filename, *FILES[filename])
    with (folder/filename).open(newline="", encoding="ascii") as handle:
        records = csv.reader(handle)
        next(records)
        yield from records


def extract(folder, split):
    windows = [6, 12, 24, 48]
    train = split == "train"
    subjects = {}
    if train:
        for key, end, event in read(folder, "train_tte.csv"):
            assert key not in subjects
            subjects[key] = (Decimal(end), int(event))
    rows = read(folder, split + "_operational_readouts.csv")
    keys = []
    covariates = []
    labels = []
    draw = random.Random(19)
    for key, entries in groupby(rows, key=lambda row: row[0]):
        frames = list(entries)
        times = [Decimal(r[1]) for r in frames]
        choices = []
        if train:
            end, observed = subjects[key]
            buckets = [[] for _ in range(5)]
            for i, t in enumerate(times):
                y = 4 - bisect_left(windows, end - t)
                if t < end and (observed or y == 0):
                    buckets[y].append(i)
            for y, group in enumerate(buckets):
                if group:
                    choices.append((group[draw.randrange(len(group))], y))
        else:
            choices.append((len(times) - 1, -1))
        for i, y in choices:
            x = np.array([float(v) if v else -1 for v in frames[i][2:]])
            x[x < 0] = -1
            change = np.full(105, -1.0)
            if i:
                back = np.array([float(v) if v else -1 for v in frames[i-1][2:]])
                mask = (back >= 0) & (x >= back)
                change[mask] = (x[mask] - back[mask]) / float(times[i] - times[i-1])
            covariates.append(np.r_[float(times[i]), x, change])
            labels.append(y)
            keys.append(key)
    return np.asarray(covariates, np.float32), np.array(labels), keys


def targets(folder, split, keys):
    rows = list(read(folder, split + "_labels.csv"))
    t = {i: int(v) for i, v in rows}
    assert len(t) == len(rows) == len(keys)
    return np.array([t[i] for i in keys])


def project(p, desired):
    """Alternating row and column normalization, as explicit mass arrays."""
    values = p + 1e-6
    for _ in range(1000):
        values /= values.sum(axis=1)[:, None]
        found = values[:desired.sum()].sum(axis=0)
        if abs(desired - found).max() < 1e-8:
            break
        values *= desired / found
    else:
        raise ValueError("No convergence")
    raw = values * 1_000_000_000
    out = raw.astype(np.int64)
    for rounded, remainders in zip(out, raw - out):
        needed = int(1_000_000_000 - rounded.sum())
        best = sorted(range(5), key=lambda i: -remainders[i])[:needed]
        for i in best:
            rounded[i] += 1
    return out


def compare(y, prob, profile, summary):
    size = len(y)
    expected = prob @ LOSS.T
    actions = np.argmin(expected, axis=1)
    assert set(actions) == {0, 4}
    alerts = np.flatnonzero(actions)
    assert len(alerts) == summary["eligible"]
    cm = np.zeros((5, 5), dtype=int)
    np.add.at(cm, (actions, y), 1)
    assert cm.tolist() == profile["grade_by_label"]
    tie = list(range(size))
    random.Random(20260619).shuffle(tie)
    order_key = np.array(tie)[alerts]
    earnings = prob[alerts] @ SAVE
    risk = prob[alerts, 4]
    assert min(earnings) > 0
    assert len(alerts) - len(set(earnings)) == summary["benefit_tie_excess"]
    assert len(alerts) - len(set(risk)) == summary["urgent_tie_excess"]
    joint = []
    metrics = []
    limit = (size + 4) // 5
    for name, score in (("G", earnings), ("U", risk)):
        order = alerts[np.lexsort((order_key, -score))]
        # First half-percent interval whose ceiling includes each position.
        bands = np.minimum((200*np.arange(len(order))) // size + 1, 41)
        counts = Counter(zip(bands, actions[order], y[order]))
        table = [[int(b), int(a), int(t), n] for (b, a, t), n in sorted(counts.items())]
        assert table == profile[name]["counts"]
        assert profile[name]["grades"] == "4"*len(order)
        index = np.zeros(size, dtype=int)
        index[order] = bands
        joint.append(index[alerts])
        labels = y[order[:limit]]
        metrics.append(np.array([SAVE[labels].cumsum(), (labels == 4).cumsum()]))
    pairs = Counter(zip(*joint))
    assert [[int(i), int(j), 4, z] for (i, j), z in sorted(pairs.items())] == profile["paired_bands"]
    gain, count = metrics[0] - metrics[1]
    alt = {}
    for name, diff in (("urgent", count), ("cost", gain)):
        for side, sign in (("G", 1), ("U", -1), ("tie", 0)):
            alt[name+"_"+side] = int((np.sign(diff) == sign).sum())
    alt.update({"max_G_benefit": max(0, int(gain.max())), "max_G_capture": max(0, int(count.max())),
                "max_U_benefit": max(0, -int(gain.min())), "max_U_capture": max(0, -int(count.min())),
                "opposite_order": int(((gain*count) < 0).sum()),
                "G_cost_and_U_urgent": int(((gain > 0) & (count < 0)).sum())})
    assert alt == summary["all_integer_caps"]


def run(folder):
    archived = json.loads((ROOT/"evidence"/"scania_profiles.json").read_text())
    x, y, tr_ids = extract(folder, "train")
    val, _, vl_ids = extract(folder, "validation")
    test, _, te_ids = extract(folder, "test")
    assert set(tr_ids).isdisjoint(vl_ids + te_ids) and set(vl_ids).isdisjoint(te_ids)
    assert x.shape == (31849, 211) and np.bincount(y).tolist() == archived["source"]["train"]["classes"]
    v = targets(folder, "validation", vl_ids)
    probs = {}
    for model, width in (("snapshot", 106), ("with_change", 211)):
        f = ExtraTreesClassifier(n_estimators=96, min_samples_leaf=12, n_jobs=1,
                                 max_features="sqrt", bootstrap=False, random_state=19)
        f.fit(x[:, :width].copy(), y)
        z = f.predict_proba(np.concatenate([val, test])[:, :width])
        probs[model] = project(z, np.bincount(v))
        del f
    t = targets(folder, "test", te_ids)
    for model, z in probs.items():
        for split, real, p in (("test", t, z[len(v):]), ("validation", v, z[:len(v)])):
            compare(real, p, archived["profiles"][model][split], archived["summary"][model][split])
    print("PASS independent CSV parsing, refits, calibration, grade tables and ranked comparisons")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--data", type=Path, required=True)
    run(args.parse_args().data)

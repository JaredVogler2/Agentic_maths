"""Audit the shorter game and the archived certificates. See REVIEW.md."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import argparse
import csv
import json
import re

from uncertain import REGIMES, bounds, corners, experiments, game, panel

if not __debug__:
    raise SystemExit("Enable assertions")

PATH = Path("results/panel.csv")


def source(json_path, text_path):
    # Hu et al., arXiv:2601.01829v2, Table 1, parsed from pdftotext -layout.
    names = ["Cylinder", "Controlled Cylinder", "FSI", "Foil", "Combustion"]
    text = Path(text_path).read_text().split("Table 1: Results of RMSE,", 1)[1]
    records = {}
    parts = re.split(r"\bDMD\s+-\s+-", text)
    assert len(parts) >= 6
    for s, part in zip(names, parts[:5]):
        for line in part.splitlines():
            fields = line.split()
            if "M" not in fields:
                continue
            i = fields.index("M")
            vals = fields[i+1:]
            assert len(vals) == 10 and (s, fields[i-2]) not in records
            records[s, fields[i-2]] = (F(vals[0]), F(vals[6]))
    assert len(records) == 50
    for j, regime in enumerate(REGIMES):
        systems, models, a = panel(json_path, regime)
        assert all(records[d, m][j] == a[t][k] for t, d in enumerate(systems)
                   for k, m in enumerate(models))
        assert (systems, models, a) == offline(regime)
    print("Matched 100 RMSEs across Table 1, the pinned JSON and the integer extract")


def offline(regime):
    with PATH.open(newline="") as f:
        rows = list(csv.DictReader(f))
    d = {(r["system"], r["model"]): F(int(r[regime]), 10000) for r in rows}
    systems = sorted({s for s, j in d})
    models = sorted({j for s, j in d})
    assert len(rows) == len(d) == 50 and len(systems) == 5 and len(models) == 10
    return systems, models, [[d[s, j] for j in models] for s in systems]


def reduced(L, U):
    """Construct feasible tables for the at most nm(3m-1)/2 row bound."""
    n, m = len(L), len(L[0])
    out = set()
    count = 0
    for t, j in product(range(n), range(m)):
        outside = [F(1)]
        for s, high in enumerate(U):
            if s == t:
                continue
            x = high[:]
            x[j] = L[s][j]
            outside.append(x[j]/min(x))
        a = max(outside)
        cap = min(U[t])
        for k in range(m):
            low = L[t][k]
            if low > cap:
                continue
            ends = {low}
            if k != j:
                ends.add(min(cap, max(low, L[t][j]/a)))
            count += len(ends)
            for b in ends:
                x = U[t][:]
                x[j] = max(L[t][j], min(x[j], a*b))
                x[k] = b
                assert all(l <= v <= u for l, v, u in zip(L[t], x, U[t])) and min(x) == b
                c = max(a, x[j]/b)
                out.add(tuple(c-v/b for v in x))
    assert len(out) <= count <= n*m*(3*m-1)//2
    return out


def payoff(rows, p):
    return min(sum(v*x for v, x in zip(row, p)) for row in rows)


def test_certificates():
    saved = json.loads(Path("results/uncertain.json").read_text())
    for regime in REGIMES:
        D, M, A = offline(regime)
        for key, r, rel, method in experiments(regime):
            cert = saved[regime][key]
            L, U = bounds(A, r, rel)
            old, info = method(L, U)
            p = [F(cert["policy"].get(name, 0)) for name in M]
            v = F(cert["gain"])
            assert min(p) >= 0 and sum(p) == 1 and payoff(old, p) == v
            rows = reduced(L, U) if method == game else set(old)
            assert payoff(rows, p) == v
            q = {}
            for i, (mass, col, target, anchor, b) in zip(cert["basis"][0], cert["dual"], strict=True):
                assert info[i] == (M.index(col), D.index(target), M.index(anchor), F(b))
                q[old[i]] = F(mass)
            assert min(q.values()) >= 0 and sum(q.values()) == 1
            assert max(sum(w*row[k] for row, w in q.items()) for k in range(len(M))) == v
            if key.endswith("lower"):
                assert v > 0
            if key.endswith("upper"):
                assert v < 0
            print(regime, key, "rows", len(old), "to", len(rows),
                  "gain_pp %.9f" % (100*v))


def gain(X, p):
    B = [[v/min(row) for v in row] for row in X]
    return min(max(col) for col in zip(*B)) - max(sum(x*y for x, y in zip(row, p))
                                                for row in B)


def examples():
    first = list(map(F, [1, 2, 3]))
    for d in (F(1, 2), F(1, 3), F(1, 1000000)):
        lo = [first, [F(6), F(4), 2-d]]
        hi = [first, [F(6), F(4), 2+d]]
        p = [4/(8-d), F(0), (4-d)/(8-d)]
        assert gain(lo, p) == gain(hi, p) == d/(8-d)
        assert payoff(reduced(lo, hi), [F(0), F(1), F(0)]) == 0
        assert gain([first, [F(6), F(4), F(2)]], p) == -d/(8-d)
    lo = [first, [F(6), F(4), F(3, 2)]]
    hi = [first, [4*v/3 for v in lo[1]]]
    for X in (lo, hi):
        assert gain(X, [F(2, 5), F(0), F(3, 5)]) == F(7, 15)
        assert min((3*a+2*b/min(X[1]))/5 for a, b in zip(*X)) == F(11, 5)
    rows = reduced(lo, hi)
    p = [F(i, 46) for i in (10, 21, 15)]
    assert payoff(rows, p) == -F(5, 46)
    active = [(1, 0, -1), (-2, 0, 1), (-F(7, 3), -F(5, 9), 2)]
    assert set(active) <= rows
    for a, b, c in zip(*active):
        assert 30*a+7*b+9*c == -5
    print("Checked endpoint examples and common scale vs box, values 7/15 and -5/46")


def synthetic():
    rng = Random(76107)
    counts = [0]*3
    for n, m in product(range(1, 6), range(1, 7)):
        for repeat in range(40):
            L = [[F(rng.randint(1, 12)) for j in range(m)] for i in range(n)]
            U = [[v+rng.randint(0, 7) for v in row] for row in L]
            w = [rng.randint(0, 5) for j in range(m)]
            w[repeat % m] += 1
            p = [F(v, sum(w)) for v in w]
            value = payoff(reduced(L, U), p)
            if m > 1:
                assert value == payoff(game(L, U)[0], p)
            else:
                assert value == 0
            counts[0] += 1
            if m == 2:
                tables = [[[a[0], b[1]] for a, b in zip(L, U)],
                          [[b[0], a[1]] for a, b in zip(L, U)]]
                assert min(gain(X, p) for X in tables) == value
                counts[1] += 1
            if n == 1:
                assert min(gain([row], p) for row in product(*zip(L[0], U[0]))) == value
                counts[2] += 1
    print("Synthetic checks, total / two models / one system", *counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", nargs=2, metavar=("JSON", "PDF_TEXT"))
    args = parser.parse_args()
    if args.sources:
        source(*args.sources)
    test_certificates()
    examples()
    synthetic()

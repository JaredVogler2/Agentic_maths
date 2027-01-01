"""Definitions shared by the exact checker and the optional optimization code."""
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "evidence/panel.csv"
CERT = ROOT / "evidence/certificates.json"
DOMAINS = ("airline", "retail", "telecom", "pooled")
AGENTS = "CGO"


def load():
    groups = {d: [] for d in DOMAINS}
    with SCORES.open(encoding="ascii", newline="") as stream:
        for rec in DictReader(stream):
            d = rec["domain"]
            masks = tuple(tuple(map(int, rec[k])) for k in AGENTS)
            assert all(len(m) == 4 and set(m) <= {0, 1} for m in masks)
            assert int(rec["row"]) == len(groups[d]) + 1
            groups[d].append(masks)
            groups["pooled"].append(masks)
    assert [len(groups[d]) for d in DOMAINS] == [50, 114, 114, 278]
    return groups


def digest():
    return sha256(SCORES.read_text(encoding="ascii").encode("ascii")).hexdigest()


def cells(m):
    return list(product(range(m), repeat=3))


def other(k):
    return tuple(i for i in range(3) if i != k)


def counts(rows, k):
    """D and W contain numbers of eligible and rescued tasks in each joint cell."""
    i, j = other(k)
    D, W = [], []
    for a in cells(len(rows[0][0])):
        eligible = [r for r in rows if r[i][a[i]] and r[j][a[j]]]
        D.append(len(eligible))
        W.append(sum(1 - r[k][a[k]] for r in eligible))
    return D, W


def law(m, k, regime):
    """Entries are x=m^2 times probabilities. Rows of A correspond to fixed margins."""
    blocks = {"U": [(0,), (1,), (2,)], "B": [other(k), (k,)],
              "P": list(combinations(range(3), 2))}
    A, b = [], []
    ordered = cells(m)
    for block in blocks[regime]:
        for values in product(range(m), repeat=len(block)):
            A.append([int(tuple(a[j] for j in block) == values) for a in ordered])
            b.append(m ** (2 - len(block)))
    return A, b


def dot(a, b):
    assert len(a) == len(b)
    return sum(x*y for x, y in zip(a, b) if x and y)


def cases(groups):
    for d in DOMAINS:
        for k in range(3):
            yield d + "_" + AGENTS[k], groups[d], k
    retail = groups["retail"]
    for h in range(4):
        small = [tuple(tuple(v for j, v in enumerate(m) if j != h) for m in r) for r in retail]
        yield "retail_without_" + str(h), small, 2
    # A negative control. The task masks are singletons, one per even-parity triple.
    parity = [tuple(tuple(int(a == b) for b in range(2)) for a in t)
              for t in cells(2) if sum(t) % 2 == 0]
    yield "parity", parity, 2


def banking_cases():
    import json
    data = json.loads((ROOT / "evidence/banking.json").read_text(encoding="ascii"))
    assert sorted(data) == ["CGK", "CGQ", "CKQ", "GKQ"]
    same_pair = {}
    for trio, table in data.items():
        assert set(table) == set(trio) | {"fail_all"}
        for k, code in enumerate(trio):
            F0, W = table["fail_all"], table[code]
            assert len(F0) == len(W) == 64
            D = [f+w for f, w in zip(F0, W)]
            for labels, d, w in zip(cells(4), D, W):
                pair = tuple((trio[j], labels[j]) for j in other(k))
                assert 0 <= w <= d <= 97 and same_pair.setdefault(pair, d) == d
            yield "bank_" + trio + "_" + code, D, W, k
    assert len(same_pair) == 6*16

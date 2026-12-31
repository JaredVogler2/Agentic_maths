"""Standard library only. Construct sparse constraint functionals from the data."""

import csv, json
from fractions import Fraction as F
from datetime import date


def verify(c, kind="days", omit=None):
    with open("data/field_check.csv") as f:
        rows = [r for r in list(csv.reader(f))[1:] if r[0] != omit]
    t = F(c["t"])
    x = list(map(F, c["x"]))
    dual = {int(i): F(v) for i, v in c["dual"].items()}
    assert len(x) == 3 * len(rows) + 1 and min(x) >= 0 and max(dual.values()) <= 0
    A = []
    last = None
    for i, (day, g, *parts) in enumerate(rows):
        now = date.fromisoformat(day)
        for s in [-1, 1]:
            A.append(
                ({3 * i + j: s * F(w) / F(g) for j, w in enumerate(parts)}, s, 1, day)
            )
            for j in range(3 * i, 3 * i + 3):
                A.append(({j: s}, F(1, 3) + s, 0, None))
                if i:
                    A.append(
                        (
                            {
                                j: s,
                                j - 3: -s,
                                -1: (last - now).days if kind == "days" else -1,
                            },
                            0,
                            0,
                            None,
                        )
                    )
        last = now
    A.append(({-1: -1}, 0, 0, None))
    gradient = [0] * len(x)
    base = slope = 0
    support = set()
    for i, (a, b, l, d) in enumerate(A):
        assert sum(x[k] * v for k, v in a.items()) <= b + t * l
        if i in dual:
            if d:
                support.add(d)
            for k, v in a.items():
                gradient[k] += dual[i] * v
            base += dual[i] * b
            slope += dual[i] * l
    assert gradient == [0] * (len(x) - 1) + [1] and base + slope * t == x[-1]
    return t, x[-1], base, slope, support


if __name__ == "__main__":
    for name in ("days", "events"):
        with open("evidence/" + name + ".json") as f:
            pts = [verify(c, name) for c in json.load(f)]
        assert pts[0][0] == 0 and pts[-1][0] == F(1, 4)
        for a, b in zip(pts, pts[1:]):
            assert a[0] < b[0] and (
                a[2] + a[3] * b[0] == b[1] or b[2] + b[3] * a[0] == a[1]
            )
        segments = set()
        for a, b in zip(pts, pts[1:]):
            segments.add((b[1] - a[1]) / (b[0] - a[0]))
        print(name, len(pts), "certificates", len(segments), "linear pieces")
        for t in map(F, ["0", "0.1", "0.15", "0.157", "0.18", "0.20", "0.21", ".22"]):
            print(float(t), float(max(b + t * s for _, _, b, s, _ in pts)))
    with open("evidence/deletions.json") as f:
        table = {k: verify(c, omit=k) for k, c in json.load(f).items()}
    assert set(table) - {"all"} == table["all"][-1]
    for k, (t, d, _, _, labels) in table.items():
        assert t == F(157, 1000)
        if k != "all":
            assert d < table["all"][1]
        print(k, float(d), sorted(labels))

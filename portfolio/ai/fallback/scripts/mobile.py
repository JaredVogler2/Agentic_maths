"""Study 17. Verify the prespecified mobile analysis and the labeled extensions."""
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import combinations, product
import json
from pathlib import Path
from typing import NamedTuple

from mobile_law import SEEDS3, extremes

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
IDS = "DMGU"
PRICES = (F(1, 4), F(1, 2))
PLAN = "15653e5c4ad0bdf8ba46f901be7919ffc77b900f6c7497444895b64fdc13085b"
SCORES = "b18bfc5da23d8f9b4259cc2bcb89a541a8d79f96ba37af98dcb338fe53f7ad01"


def exact_text(file, digest):
    text = file.read_text(encoding="utf8")
    if sha256(text.encode()).hexdigest() != digest:
        raise ValueError(f"Changed input {file.name}")
    return text


def data():
    exact_text(ROOT / "MOBILE_PLAN.md", PLAN)
    raw = json.loads(exact_text(EVIDENCE / "mobile_scores.json", SCORES))
    aw, mw = raw["AndroidWorld"], raw["MobileWorld"]
    for panel, m, size, solved, missed in (
        (aw, 3, 116, [228, 217, 213, 191], [0, 0, 0, 2]),
        (mw, 1, 80, [34, 31, 51, 38], [2, 0, 0, 0]),
    ):
        assert len(panel) == size and all(len(t) == m for r in panel for t in r[-4:])
        arms = ["".join(t) for t in zip(*(r[-4:] for r in panel))]
        assert all(set(s) <= {"0", "1", "?"} for s in arms)
        assert [s.count("1") for s in arms] == solved
        assert [s.count("?") for s in arms] == missed
    assert raw["AndroidWorld_seed_order"] == [186, 483, 567]
    assert raw["MobileWorld_seed_order"] == [186]
    return aw, mw


def cases(panel, mobileworld=False):
    """Impute in task, arm, seed order. Only one arm per benchmark lacks scores."""
    for combo in combinations(range(4), 3):
        for b in reversed(combo):
            pair = sorted(set(combo)-{b})
            order = pair+[b]
            roles = "".join(IDS[i] for i in order)
            if mobileworld and roles != "DMG":
                continue
            text = [tuple(r[-4:][i] for i in order) for r in panel]
            unknown = sum(s.count("?") for r in text for s in r)
            for bits in product("01", repeat=unknown):
                replacements = iter(bits)
                rows = [tuple(tuple(int(next(replacements) if v == "?" else v)
                                    for v in arm) for arm in row) for row in text]
                yield roles, "".join(bits) or "-", rows
            if mobileworld:
                complete = [tuple((int(v),) for v in row) for row in text if "?" not in row]
                yield roles, "complete", complete


class Result(NamedTuple):
    eligible: F
    rescued: F

    def rate(self):
        return self.rescued/self.eligible if self.eligible else None

    def value(self, price):
        return self.rescued-price*self.eligible


def scores(rows):
    n = len(rows)
    m = len(rows[0][0])
    d = r = e = w = 0
    cells = [0]*len(SEEDS3)
    for a, b, c in rows:
        for i in range(m):
            if a[i] == b[i] == 0:
                d += 1
                r += c[i]
        pair = (m-sum(a))*(m-sum(b))
        e += pair
        w += pair*sum(c)
        if m == 3:
            for pos, (i, j, k) in enumerate(SEEDS3):
                cells[pos] += int(a[i] == b[j] == c[k] == 0)
    matched = Result(F(d, m*n), F(r, m*n))
    if m == 1:
        return {"matched": matched}
    assert m == 3 and sum(cells) == m*e-w
    free = Result(F(e, n*m*m), F(w, n*m**3))
    (zmin, _), (zmax, _) = extremes(tuple(cells))
    lower = Result(free.eligible, free.eligible-zmax/n)
    upper = Result(free.eligible, free.eligible-zmin/n)
    assert 0 <= lower.rescued <= free.rescued <= upper.rescued <= free.eligible
    return {"matched": matched, "product": free, "P_min": lower, "P_max": upper}


def plan(aw, mw):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(("benchmark", "roles", "fill", "keys", "design", "eligible",
                     "rescued", "rate", "net_at_1_4", "net_at_1_2"))
    for title, panel, mobileworld in (("AndroidWorld", aw, False), ("MobileWorld", mw, True)):
        for roles, fill, rows in cases(panel, mobileworld):
            for design, x in scores(rows).items():
                n = len(rows)*len(rows[0][0])
                writer.writerow((title, roles, fill, n, design, *x, x.rate(),
                                 *(x.value(p) for p in PRICES)))
    return buf.getvalue()


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    aw, mw = data()
    planned = plan(aw, mw)
    assert planned == (EVIDENCE / "mobile_plan.csv").read_text(encoding="ascii")
    print("Mobile replay. 1,390 AndroidWorld and 318 MobileWorld scores.")
    print("Verified 156 AndroidWorld and 5 MobileWorld rows of the planned results.")
    print("Primary rates 2/13 matched and 70/387 product. Both stop at one quarter.")
    import mobile_exploratory
    notes = mobile_exploratory.analyze(aw)
    assert notes == (EVIDENCE / "mobile_exploratory.txt").read_text(encoding="ascii")
    print("Verified the sensitivity transcript, including all 39 role and completion cases.")
    import mobile_retest
    mobile_retest.check(aw, mw)
    print("PASS. Exact mobile comparisons, independent optima and mismatch checks agree.")


if __name__ == "__main__":
    run()

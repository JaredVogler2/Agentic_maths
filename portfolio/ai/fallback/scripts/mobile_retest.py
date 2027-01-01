"""Independent retest. Exact simplex, direct seed enumeration, deterministic schedules.

The simplex uses a different variable order and 19 independent equality rows.
Primal feasibility on *all* lines and a dual lower support certify each optimum.
"""
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path

from mobile_policy import capacities

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
CELLS = [(i, j, k) for k, j, i in product(range(3), repeat=3)]
PAIRS = list(combinations(range(3), 2))
MATRIX = [[int((q[i], q[j]) == (a, b)) for q in CELLS]
          for i, j in PAIRS for a, b in product(range(3), repeat=2)]
RANK = [r for r in range(9)] + [9+3*i+j for i in range(3) for j in range(2)] + [18, 19, 21, 22]
A = [MATRIX[i] for i in RANK]
N = len(CELLS)


def pivot(T, i, j):
    T[i] = [a/T[i][j] for a in T[i]]
    for k, row in enumerate(T):
        if k != i and row[j]:
            T[k] = [a-row[j]*b for a, b in zip(row, T[i])]


@lru_cache(None)
def initial():
    T = [[*map(F, row), *(F(i == j) for j in range(len(A))), F(1)] for i, row in enumerate(A)]
    preferred = [n for n, (i, j, k) in enumerate(CELLS) if (i+j) % 3 == k]
    basis = []
    for j in preferred + [k for k in range(N) if k not in preferred]:
        r = len(basis)
        i = next((k for k in range(r, len(A)) if T[k][j]), None)
        if i is None:
            continue
        T[r], T[i] = T[i], T[r]
        pivot(T, r, j)
        basis.append(j)
    assert len(basis) == 19 and [r[-1] for r in T] == [1]*9+[0]*10
    return T, basis


@lru_cache(None)
def minimum(c):
    T, B = initial()
    T, B = [r[:] for r in T], B[:]
    seen = set()
    while True:
        key = tuple(sorted(B))
        assert key not in seen
        seen.add(key)
        # Bland's rule.
        entering = next((j for j in range(N) if j not in B and
                         sum(c[b]*r[j] for b, r in zip(B, T) if r[j]) > c[j]), None)
        if entering is None:
            break
        _, _, i = min((row[-1]/row[entering], B[k], k) for k, row in enumerate(T)
                      if row[entering] > 0)
        pivot(T, i, entering)
        B[i] = entering
    x = [F(0)]*N
    for b, row in zip(B, T):
        x[b] = row[-1]
    dual = [sum(c[b]*r[N+j] for b, r in zip(B, T)) for j in range(len(A))]
    assert min(x) >= 0 and all(sum(v for v, a in zip(x, row) if a) == 1 for row in MATRIX)
    assert all(sum(d for d, a in zip(dual, col) if a) <= value for col, value in zip(zip(*A), c))
    assert sum(dual) == sum(q*v for q, v in zip(c, x))
    return sum(dual)


def independently_impute(panel, roles, fill):
    seq = iter(fill)
    indices = ["DMGU".index(c) for c in roles]
    table = []
    for row in panel:
        active = [row[-4:][i] for i in indices]
        if fill == "complete" and "?" in active:
            continue
        task = []
        for column in zip(*active):
            task.append(tuple((next(seq) if x == "?" else x) == "1" for x in column))
        table.append(tuple(task))
    return table


def direct(table, android):
    d, w = 0, 0
    n = sum(map(len, table))
    for t in table:
        for x, y, z in t:
            if not x and not y:
                d += 1
                w += z
    yield "matched", F(d, n), F(w, n)
    if android:
        count = []
        d, w = 0, 0
        for i, j, k in CELLS:
            backup = [t[k][2] for t in table if not t[i][0] and not t[j][1]]
            count.append(len(backup)-sum(backup))
            d += len(backup)
            w += sum(backup)
        u = F(d, 9*n)
        yield "product", u, F(w, 9*n)
        yield "P_min", u, u+minimum(tuple(-v for v in count))/(3*n)
        yield "P_max", u, u-minimum(tuple(count))/(3*n)


@lru_cache(None)
def check_schedules(task, sizes):
    label = tuple(next((j for j in range(3) if int(sizes[i]) > 1 and sizes[j] == sizes[i]), i)
                  for i in range(3))
    systems = tuple(tuple(int(z) for z in arm) for arm in zip(*task))
    r, n, a, b = capacities(label, systems)
    assert capacities(label, (systems[1], systems[0], systems[2])) == (r, n, a, b)
    witness = set()
    for s, t in product(permutations(range(3)), repeat=2):
        crossed = saved = failed = 0
        for i, (j, k) in enumerate(zip(s, t)):
            if task[i][0]:
                continue
            touched = [label[i], label[j]]
            if not task[j][1]:
                touched.append(label[k])
                saved += task[k][2]
                failed += not task[k][2]
            crossed += len(set(touched)) > 1
        assert saved <= r+min(crossed, a) and failed >= n-min(crossed, b)
        witness.add((crossed, saved, failed))
    for k in range(4):
        assert any((z, r+min(k, a), n-min(k, b)) in witness for z in range(k+1))


def discount(table, panel, fill):
    """Verify mixed-goal thresholds independently by primal-dual supports."""
    same, crossed, credited, mixed = [], [], [], []
    for a, b, c in CELLS:
        h = k = r = u = 0
        for row, data in zip(table, panel):
            if row[a][0] or row[b][1]:
                continue
            counts = data[2]
            clean = a == b == c or counts[a] == counts[b] == counts[c] != "1"
            if clean:
                h += 1
                r += row[c][2]
            else:
                k += 1
                u += row[c][2]
        same.append(h)
        crossed.append(k)
        credited.append(r)
        mixed.append(u)
    values = list(zip(same, crossed, credited, mixed))
    assert minimum(tuple(mixed)) > 0 and minimum(tuple(same)) > 0
    d = [a+b for a, b, _, _ in values]
    w = [x+y for _, _, x, y in values]
    lo, mid, hi = {"00": ("1/60", "6/187", "3/64"), "01": ("1/80", "21/740", "11/252"),
                   "10": ("3/236", "21/736", "11/252"), "11": ("1/118", "9/364", "5/124")}[fill]
    margin = tuple(4*r-e for r, e in zip(w, d))
    assert F(sum(margin), 4*sum(mixed)) == F(mid)
    for price, sign in ((F(lo), 1), (F(hi), -1)):
        # At a sharp ratio the appropriate signed objective has minimum zero.
        p, q = price.numerator, price.denominator
        assert minimum(tuple(sign*(q*v-4*p*x) for v, x in zip(margin, mixed))) == 0
    # Every shared P label law and every completion must pass all three checks.
    assert minimum(tuple(74*x-45*y for x, y in zip(mixed, w))) >= 0
    assert minimum(tuple(29*x-159*y for x, y in zip(same, credited))) >= 0
    assert minimum(tuple(181*x-59*y for x, y in zip(mixed, crossed))) >= 0



def check(aw, mw):
    with (EVIDENCE / "mobile_plan.csv").open(newline="", encoding="ascii") as fh:
        rows = list(csv.reader(fh))
    recorded = {tuple(r[:3]+[r[4]]): (int(r[3]), *map(F, r[5:])) for r in rows[1:]}
    assert len(recorded) == len(rows)-1 == 161
    total = 0
    for bench, panel in (("AndroidWorld", aw), ("MobileWorld", mw)):
        android = bench == "AndroidWorld"
        orders = ["".join(k for k in "DMGU" if k in arms and k != last)+last
                  for last in "DMGU" for arms in combinations("DMGU", 3) if last in arms]
        for roles in orders if android else ["DMG"]:
            variants = ["-"] if android and "U" not in roles else ["00", "01", "10", "11"]
            for fill in variants if android else variants+["complete"]:
                table = independently_impute(panel, roles, fill)
                for design, e, w in direct(table, android):
                    assert e > 0
                    z = recorded.pop((bench, roles, fill, design))
                    assert z == (sum(map(len, table)), e, w, w/e, w-e/4, w-e/2)
                    total += 1
                if android and roles == "MUG":
                    discount(table, aw, fill)
                if android:
                    for task, row in zip(table, aw, strict=True):
                        check_schedules(task, row[2])
    assert not recorded and total == 161
    print("Independent exact simplex checks all 78 P endpoints by primal and dual equality.")
    print("All four MUG discount intervals verified by separate signed objectives.")
    print("All 161 rows retested. Deterministic schedules attain both count limits together.")


if __name__ == "__main__":
    import json
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    raw = json.loads((EVIDENCE / "mobile_scores.json").read_text(encoding="ascii"))
    check(raw["AndroidWorld"], raw["MobileWorld"])

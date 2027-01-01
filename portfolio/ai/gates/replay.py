"""Exact replay of the resource-gate comparison, standard library only."""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O.")
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from independent import cardinality, closure
from inputs import BANKING, ROOT, TELECOM, data, observations
from spectrum import costs, gap, links, rectangle, spectrum, threshold, value
import quickcheck
import inverse


def small_control():
    """Enumerate every incidence graph and all two-class assignments up to swapping classes."""
    maps = [z for z in product(range(-1, 3), repeat=3)
            if len([v for v in z if v >= 0]) == len({v for v in z if v >= 0})]
    assert len(maps) == 34
    total = 0
    for mask in range(512):
        candidates = [z for z in maps if all(j < 0 or mask >> (3*i+j) & 1 for i, j in enumerate(z))]
        assignments = [[(i, j) for i, j in enumerate(z) if j >= 0] for z in candidates]
        for rest in product(range(2), repeat=5):
            labels = (0,) + rest
            edges = [[(j, int(labels[i] != labels[3+j])) for j in range(3)
                      if mask >> (3*i+j) & 1] for i in range(3)]
            brute = [10]*4
            for assignment in assignments:
                k = len(assignment)
                brute[k] = min(brute[k], sum(labels[i] != labels[3+j] for i, j in assignment))
            brute = [x for x in brute if x < 10]
            c = costs(edges, 3)
            assert brute == c
            assert gap(3, c)[0] <= F(3, 4)
            total += 1
    assert total == 16384
    print("Three-by-three incidence and label controls", total)


def partitions(n, lo=1):
    if n == 0:
        yield ()
        return
    for a in range(lo, n+1):
        for rest in partitions(n-a, a):
            yield (a,) + rest


def realize(spec, m):
    left, right = [], []
    blocks = [(d, False) for d in spec] + [(1, True)]*(m-sum(spec))
    for b, (size, same) in enumerate(blocks):
        for i in range(size):
            vector = ((m+1)*b+i, len(blocks)-b)
            left.append(((b, i), vector))
            right.append(((b, i if same else i+1), vector))
    return left, right


def inverse_control():
    total = 0
    for m in range(1, 10):
        for s in range(m+1):
            for spec in partitions(s):
                a, b = realize(spec, m)
                c = costs(links(a, b, (0, 1)), m)
                assert tuple(spectrum(c)) == spec and len(c) == m+1
                if s:
                    k = len(spec)
                    q, r = divmod(s, k)
                    flat = (q,)*(k-r) + (q+1,)*r
                    long = (1,)*(k-1) + (s-k+1,)
                    for t in [F(0)] + [F(1, j) for j in range(1, s+1)]:
                        def phi(items):
                            return sum(min(t*v, 1) for v in items)
                        assert phi(long) <= value(m, c, t) <= phi(flat)
                    assert gap(m, c)[0] <= k*(1-F(k, s)) <= F(m, 4)
                total += 1
    assert total == 283
    print("Separate 2D block constructions through matching size nine", total)


def matching_checks(a, b, c):
    n = len(a)
    knots = sorted({F(0), F(1)} | {F(1, v) for v in spectrum(c)})
    witnesses = {}
    for t in knots:
        x, y = closure(a, b, t)
        assert x-y == value(n, c, t)
        witnesses[str(t)] = [str(x), str(y)]
    for t1, t2 in zip(knots, knots[1:]):
        # One fixed cardinality attains the affine upper bound throughout this interval.
        assert any(n-k+t1*u == value(n, c, t1) and n-k+t2*u == value(n, c, t2)
                   for k, u in enumerate(c))
    return witnesses


def unweighted(a, b, coordinates, same_only=False):
    g = [[j for j, (u, s) in enumerate(b)
          if (u == t or not same_only) and all(s[i] <= r[i] for i in coordinates)] for t, r in a]
    return len(a)-cardinality(g, len(b))


def audit_caps(name, a, b, n):
    """Select a cap without each task, then score it on the excluded task."""
    # For every cap keep the contributions of each task separately.
    max_cap = max(max(r) for _, r in a+b)
    score = {}
    for j in range(4):
        for k in range(-1, max_cap+1):
            aa, bb = [Counter(t for t, r in side if r[j] <= k) for side in (a, b)]
            score[j, k] = (sum(aa.values())-sum(bb.values()), aa, bb)
    chosen, out = Counter(), [0, 0]
    for task in range(n):
        def training_lead(key):
            d, aa, bb = score[key]
            return d-aa[task]+bb[task]

        # Dict order gives lowest coordinate, then lowest cap for a tied score.
        j, k = max(score, key=training_lead)
        # Independent check from training records only, at observed reference-arm values.
        u, v = [[(t,r) for t,r in side if t != task] for side in (a,b)]
        targets = [threshold(u, v, h) for h in range(4)]
        chosen_j = max(range(4), key=lambda h:targets[h][0])
        assert (j, k) == (chosen_j, targets[chosen_j][1])
        chosen[j,k] += 1
        _, aa, bb = score[j,k]
        out[0] += aa[task]
        out[1] += bb[task]
    assert out == {"GPT-4.1": [0,1], "o4-mini": [34,18], "Opus": [97,44]}[name]
    print("  cap selection without the scored task", sorted(chosen.items()), "totals", *out)
    if name != "Opus":
        return
    assert chosen == {(2,22):93, (2,23):4}
    positive = [k for k in range(max_cap+1) if score[2,k][0] > 0]
    assert positive == list(range(2,42))
    _, ac, bc = score[2,23]
    per_task = Counter((ac[t]>bc[t])-(ac[t]<bc[t]) for t in range(n))
    assert per_task == {1:29,0:60,-1:8}
    print("  23-call cap. Tasks favoring A, tied, favoring B",*(per_task[h] for h in (1,0,-1)))
    for k, target in [(23,18), (max_cap,10)]:
        d, aa, bb = score[2,k]
        margins = sorted(((aa[t]-bb[t])*(1 if d>0 else -1) for t in range(n)), reverse=True)
        assert sum(margins) == abs(d)
        drops = next(i for i in range(n+1) if sum(margins[:i]) >= abs(d))
        assert drops == target
        print("  task removals to erase", "23-call lead" if k == 23 else "uncapped lead", drops)
    print("  every integer assistant cap from 2 through 41 reverses the total lead")


def test_panel(name, groups):
    n = sum(g[0] for g in groups)
    assert n == (97 if name == "Opus" else 114)
    if name != "Opus":
        assert all(len(g[1]) == len(g[2]) == 4 for g in groups)
    a, b = observations(groups)
    edge = links(a, b)
    c = costs(edge, len(b))
    hist = Counter(spectrum(c))
    d0, d1 = [int(value(len(a), c, F(t))) for t in (0, 1)]
    target = {"GPT-4.1": (156, 236, 0, 82, {1: 71, 2: 10, 3: 1}),
              "o4-mini": (192, 271, 19, 89, {1: 65, 2: 5}),
              "Opus": (156, 189, 61, 135, {1: 72, 2: 2})}
    assert (len(a), len(b), d0, d1, dict(hist)) == target[name]
    checks = matching_checks(a, b, c)
    print(name, "successes", len(a), len(b), "endpoints", d0, d1, "increments", dict(hist))
    print("  cardinality, same-task maximum, full cross count", len(c)-1, len(a)-d1, c[-1])
    labels = [F(0), F(1, 10), F(1, 4), F(1, 2), F(1)]
    y = [str(value(len(a), c, t)) for t in labels]
    print("  sharp advantage at eta 0, .10, .25, .50, 1", *y)
    print("  maximal interpolation gap, eta", *map(str, gap(len(a), c)))
    # Complete leave-one-task-out pooled deficits. Keep cross-task comparisons.
    deletes = []
    for t in range(n):
        g = [[j for j, _ in row if b[j][0] != t] for i, row in enumerate(edge) if a[i][0] != t]
        deletes.append(len(g)-cardinality(g, len(b)))
    hist_delete = dict(sorted(Counter(deletes).items()))
    print("  pooled deficit after dropping a task (count: frequency)", hist_delete)
    projected = {}
    for size in range(5):
        for coords in combinations(range(4), size):
            projected["".join(map(str, coords))] = unweighted(a, b, coords)
    assert projected["0123"] == d0
    assert unweighted(a, b, range(4), True) == d1
    no_resources = unweighted(a, b, (), True)
    singles = [threshold(a, b, j) for j in range(4)]
    assert all(singles[j][0] == projected[str(j)] for j in range(4))
    rect = rectangle(a, b)
    assert max(q[0] for q in singles) <= rect[0] <= d0
    if rect[1] is not None:
        assert tuple(sum(all(x <= y for x, y in zip(r, rect[1])) for _, r in arm)
                     for arm in [a, b]) == rect[2:]
    print("  task-specific gap ignoring resources", no_resources)
    print("  one-coordinate maxima", [v[0] for v in singles], "best rectangle", rect[0])
    audit_caps(name, a, b, n)
    by_label = []
    if name != "Opus":
        for omitted in range(4):
            x, z = observations(groups, omit_label=omitted)
            c1 = costs(links(x, z), len(z))
            lo, hi = (int(value(len(x), c1, F(t))) for t in (0, 1))
            assert lo == unweighted(x, z, range(4)) and hi == unweighted(x, z, range(4), True)
            by_label.append((lo, hi))
        print("  endpoints after dropping labels 0 through 3", by_label)
    else:
        for cap, expected in [(20, (78, 35)), (22, (97, 40)), (23, (101, 44)), (30, (120, 89))]:
            pair = tuple(sum(r[2] <= cap for _, r in arm) for arm in [a, b])
            assert pair == expected
            print("  assistant tool cap", cap, "successes", *pair)
    return {"tasks": n, "successes": [len(a), len(b)], "costs": c,
            "increments": hist, "matched_gate_counts": checks, "leave_task": hist_delete,
            "leave_label": by_label, "feature_subsets": projected, "no_resource_task_specific": no_resources,
            "best_rectangle": rect, "best_single": singles, "curve": y}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path, help="write a NEW report file instead of checking evidence")
    args = p.parse_args()
    for path, expected in [(BANKING, "eb736f05e6a2f77efc7d2992d65c53e8dbe1e1cd2c97f3a08bc528a77ad17d34"),
                           (TELECOM, "a35e6d383f4f2e9657a35e5b2d97c4cbb886a471d90d8698a27ca897dec96fd3")]:
        assert sha256(path.read_text(encoding="ascii").encode("ascii")).hexdigest() == expected
    quickcheck.main()
    small_control()
    inverse_control()
    inverse.tests()
    reports = {n: test_panel(n, groups) for n, groups in data().items()}
    serialized = json.dumps(reports, indent=1) + "\n"
    if args.save:
        with args.save.open("x", encoding="ascii") as stream:
            stream.write(serialized)
    else:
        assert json.loads(serialized) == json.loads((ROOT / "evidence/report.json").read_text(encoding="ascii"))
    import voice
    assert voice.run() == (voice.DATA / "voice_results.txt").read_text(encoding="ascii")
    print("PASS. Voice comparison, 16 curves and 6,561 small marginal panels.")
    print("PASS. December task pairs, 732 shared successes, 216 gate checks and 17,496 three-row controls.")
    print("  Shared-success leads allowing unresolved ratings. Interaction [24, 322], Generation [-219, 196], both [-15, 222].")
    import subprocess
    sys.stdout.flush()
    for script in ("links", "links_cells", "quotas", "lists", "links_figure"):
        subprocess.run([sys.executable, "-B", str(ROOT/"scripts"/(script+".py"))], check=True)
    print("PASS. Independent integer closure at every breakpoint and interpolation checks agree.")
    sys.stdout.flush()
    subprocess.run([sys.executable, "-B", str(ROOT/"motion"/"review.py")], check=True)


if __name__ == "__main__":
    main()

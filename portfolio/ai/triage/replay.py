"""Check sharp triage certificates, adversarial pairs and measured service performance."""
import argparse
from bisect import bisect_right
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement, permutations, product
import json
from math import sqrt
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
import quickcheck
import display
import exact_scores
from service_area import verify as verify_coverage
from bounds import actual_comparison, canonical, expand, limits, partition, synthetic
from metrics import SCORES, SCALE, TICKS, ceil_div, evaluate, expm1_interval

SOURCE_HASH = "6b63fc5a4ede43a5d86b2271140b983db7632c3aa7d016369c0996e86a2d3338"


def small():
    # Compare with every assignment, including ties. A gap at the cut is preserved.
    z = 0
    for ys in combinations_with_replacement(range(4), 5):
        y = list(ys)
        r = bisect_right(y, 1)
        for x in product(range(4), repeat=5):
            idx = sorted(range(5), key=x.__getitem__)
            p = sorted(x)
            orig = [x[i]-y[i] for i in range(5)]
            for k in (1, 2, 3, 4):
                m = sum(i < r for i in idx[k:])
                s, t = canonical(y, r, k, m)
                delta = p[k]-p[k-1]
                perm = [a-b for a, b in zip(p, s+t)]
                free = [min(0, p[k-1]-v) for v in s]+[max(0, p[k-1]+delta-v) for v in t]
                assert sum(perm) == sum(orig)
                for criterion in (lambda d: sum(e*e for e in d),
                                  lambda d: sum(abs(e) for e in d),
                                  lambda d: sum(3*e*e if e > 0 else e*e for e in d)):
                    assert criterion(free) <= criterion(perm) <= criterion(orig)
                # Nonconvex step loss only for the variable-forecast theorem.
                assert sum(abs(e) > 1 for e in free) <= sum(abs(e) > 1 for e in orig)
                z += 1
    assert z == 229376
    print("Exhaustive five-unit assignment/cap checks", z)


def powered_check():
    # Independent high-precision exponential evaluation over a grid and both scales.
    n = 0
    with localcontext() as ctx:
        ctx.prec = 70
        for scale in [10, 13]:
            for e in range(0, 2_000_001, 997):
                denominator = scale*TICKS
                a, b = expm1_interval(e, denominator)
                exact = ((Decimal(e)/Decimal(denominator)).exp()-1)*SCALE
                assert a <= exact <= b
                n += 1
    print("Independent decimal checks of exponential enclosures", n)


def dp_min(y, p, h, k, m):
    """Merge sorted urgent and nonurgent lists, minimizing two separate objectives."""
    r = bisect_right(y, h)
    urgent, later = y[:r], y[r:]
    n = len(y)
    assert 0 <= r-m <= k
    dp = {0: (0, 0)}
    for pos in range(n):
        next_row = {}
        for i, (ss, aa) in dp.items():
            j = pos-i
            for flag in [0, 1]:
                if (flag and i >= r) or (not flag and j >= n-r):
                    continue
                q = i + flag
                if pos+1 == k and q != r-m:
                    continue
                v = urgent[i] if flag else later[j]
                e = p[pos]-TICKS*v
                entry = ss+e*e, aa+max(2*e, -e)
                if q not in next_row:
                    next_row[q] = entry
                else:
                    next_row[q] = tuple(min(x,y0) for x,y0 in zip(entry, next_row[q]))
        dp = next_row
    return dp[r]


def numeric(v, digits=6):
    return f"{float(v):.{digits}f}"


def synthesis(name, y):
    n, r = len(y), bisect_right(y, 15)
    k = ceil_div(n, 5)
    assert k >= r and n-k >= r
    left, right = canonical(y, r, k, r)
    capped = evaluate([(v-u)*TICKS for v, u in zip(y, left+right)])
    assert capped["bias_sum"] == 0
    table = {}
    for delta in [F(0), F(1,4), F(1)]:
        c, v, scores = synthetic(y, 15, k, r, delta)
        for d in [F(-1, 100), F(1, 100)]:
            p = [min(z, c+d) for z in left]+[max(z, c+d+delta) for z in right]
            assert v*n <= sum((x-z)**2 for x,z in zip(p, left+right))
        if delta == F(1,4):
            assert v < 100 and scores["common"][1] < F(5,4) and scores["printed"][1] < F(3,2)
            print(name, "quarter-cycle margin, cut", c, "RMSE", numeric(sqrt(v)),
                  "mean scores", *(numeric(scores[key][1]) for key in SCORES))
        if delta == 1:
            assert (v >= 100) == (name == "FD002")
        table[str(delta)] = {"cut": str(c), "mse": str(v),
                             "mean_scores": {key: [str(z) for z in rng] for key, rng in scores.items()}}
    # Minimum MSE to force each number of misses, for the plot and a monotonicity check.
    boundary = []
    for j in range(max(0, r-k), r+1):
        c, val, _ = synthetic(y, 15, k, j, F(1, 4))
        boundary.append(str(val))
    assert list(map(F, boundary)) == sorted(map(F, boundary))
    return {"perfect_histogram_bad": capped, "synthetic": table, "mse_by_misses": boundary}


def comparison(panels):
    results, totals = {}, {}
    checks = 0
    for subset, d in panels.items():
        y = expand(d["truth_counts"])
        n = len(y)
        results[subset] = {"constructions": synthesis(subset, y), "runs": {}}
        for model, profile in d["runs"].items():
            p = profile["forecast_ticks"]
            assert len(p) == n and sorted(p) == p and len(profile["quartile_truth_counts"]) == 4
            assert sum(p)-sum(y)*TICKS == profile["score_budget"]["bias_sum"]
            assert len(profile["service_counts"]) == 4
            for j, counts in enumerate(profile["service_counts"]):
                a, b = ([0] + [ceil_div(n*i,10) for i in range(1,4)] + [n])[j:j+2]
                assert 0 <= counts[0] <= counts[1] <= counts[2] <= b-a
            observed = profile["score_budget"]
            report = {"rmse": numeric(sqrt(F(observed["squared"], n))/TICKS),
                      "mean_score": numeric(F(observed["common"][1], n*SCALE))}
            for h, cap in product([15, 30, 60], [1, 2, 3]):
                answer = actual_comparison(y, profile, h, cap)
                report[f"h{h}_k{cap}"] = answer
                full, restricted = answer["unrestricted"], answer["quartiles"]
                panel = "tuned" if model == "tuned_transformer" else "base"
                count = totals.setdefault(f"{panel}_h{h}_k{cap}", Counter())
                count.update({"actual": answer["observed"], "full": full["common"],
                              "printed": full["printed"], "both": full["both"],
                              "quartiles": restricted["common"], "quartile_only": restricted["hi"],
                              "avoidable_floor": full["lo"], "n": 1})
                if h == 15 and cap == 2:
                    k = ceil_div(n, 5)
                    assert full["common"] > answer["observed"]
                    count["all_missed"] += int(full["common"] == bisect_right(y, h))
                    assert restricted["common"] == restricted["hi"]
                    # Retest the extremal and adjacent counts with a second optimization.
                    lo, hi, generate = partition(y, profile, h, k, False)
                    for m in {lo, full["common"], min(hi,full["common"]+1)}:
                        errs = [x-TICKS*z for x,z in zip(p, generate(m))]
                        assert dp_min(y, p, h, k, m) == (sum(e*e for e in errs), sum(max(2*e,-e) for e in errs))
                        checks += 1
            results[subset]["runs"][model] = report
    print("Independent two-class dynamic programs", checks)
    for key in sorted(totals):
        v = totals[key]
        print(key, "observed, fixed common, fixed printed, both, bins", v["actual"], v["full"],
              v["printed"], v["both"], v["quartiles"])
    v = totals["base_h15_k2"]
    assert (v["actual"], v["full"], v["printed"], v["both"], v["quartiles"],
            v["all_missed"], v["n"]) == (52, 488, 489, 488, 192, 14, 20)
    v = totals["tuned_h15_k2"]
    assert (v["actual"], v["full"], v["quartiles"]) == (4, 93, 35)
    return results, totals


def reversals(panels, results):
    paired = 0
    out = []
    for subset, d in panels.items():
        names = [x for x in d["runs"] if x != "tuned_transformer"]
        assert len(names) == 5
        for h, cap in product((15,30,60), (1,2,3)):
            for a,b in permutations(names, 2):
                aa, bb = [d["runs"][j]["score_budget"] for j in [a,b]]
                if aa["squared"] >= bb["squared"] or aa["common"][1] >= bb["common"][0]:
                    continue
                paired += 1
                x, t = [results[subset]["runs"][j][f"h{h}_k{cap}"]["observed"] for j in [a,b]]
                if x > t:
                    out.append([subset, h, cap, a, b, x, t])
    assert ["FD004", 30, 2, "lgbm", "lstm", 11, 9] in out
    assert not any(h == 15 and cap == 2 for _,h,cap,*_ in out)
    print("Grid comparisons ordered by both metrics", paired, "reversals", len(out))
    return out


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--trades", type=Path, default=ROOT / "evidence/trades.json")
    args.add_argument("--witnesses", type=Path, default=ROOT / "evidence/display_witnesses.json")
    args.add_argument("--save", type=Path, help="write a new report instead of checking evidence")
    options = args.parse_args()
    src = (ROOT / "evidence/distributions.json").read_text(encoding="ascii")
    assert sha256(src.encode("ascii")).hexdigest() == SOURCE_HASH
    quickcheck.main(options.trades)
    small()
    powered_check()
    data = json.loads(src)
    verify_coverage(data, options.trades)
    results, totals = comparison(data)
    display.controls()
    exact_scores.controls()
    precise = display.validate(ROOT / "evidence", options.witnesses)
    for name, info in precise.items():
        cohort, model = name.split("-",1)
        limits = results[cohort]["runs"][model]["h15_k2"]
        assert info["plain"] == limits["unrestricted"]["common"]-int(name==display.EXCEPTION)
        assert info["quartiles"] == limits["quartiles"]["common"]
    report = {"panels": results, "grid": totals, "reversals": reversals(data, results),
              "three_decimal": precise}
    import linked, link_order
    folder = ROOT / 'evidence'
    joint = linked.run(folder)
    assert joint == json.loads((folder/'linked_check.json').read_text())
    order = link_order.run()
    assert order == json.loads((folder/'link_order.json').read_text())
    print("Linked sharp sets", joint['all_counts'], "linked witnesses",
          sum(r["synthetic_lists"] for r in joint["by_cohort"].values()))
    print("Order checks", order['subset_reduction']['instances'], "subset cases,",
          order["rank_parameter"]["full_permutations"], "permutations")
    import linked_groups, displacement
    groups = linked_groups.run(folder)
    assert groups == json.loads((folder/'linked_groups.json').read_text())
    moves = displacement.run()
    assert moves == json.loads((folder/'displacement.json').read_text())
    print("Independent 0.01 check",groups["totals"],"adjacent swaps",moves["adjacent"]["instances"],
          "binary searches",moves["binary"]["outside_service_sets"])
    import scania, scania_stress
    profiles=json.loads((folder/'scania_profiles.json').read_text())
    assert scania.study(profiles)==json.loads((folder/'scania_results.json').read_text())
    assert scania_stress.run(profiles)==json.loads((folder/'scania_stress.json').read_text())
    print("PASS Scania grades, queue losses, report spacing and joint reassignment checks")
    if options.save:
        with options.save.open("x", encoding="ascii") as out:
            json.dump(report, out, indent=1)
            out.write("\n")
    else:
        assert report == json.loads((ROOT / "evidence/report.json").read_text(encoding="ascii"))
    print("PASS. Equal-error pairs, 40 three-decimal reassignments and 216 cohort-policy cases.")
    print("Original-precision and exact-score checks on the fitted predictions use the two source ZIPs.")


if __name__ == "__main__":
    main()

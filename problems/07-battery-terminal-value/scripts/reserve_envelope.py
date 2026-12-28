"""Exact transfer of the five-product continuation bounds to the 3+3 panels.

Run offline without arguments. Supply a benchmark checkout to regenerate the
numeric CSV extract instead. Source information is in SOURCES.md.
"""
import csv
from decimal import Decimal
from fractions import Fraction as F
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Enable assertions")

ETA, DT, HOURS, POWER, CAPACITY = F(22,25), F(1,12), 4, 100, 400
STEP = POWER * ETA * DT
PERIODS = 55
assert (PERIODS-1)*STEP < CAPACITY <= PERIODS*STEP
NAMES = ["scarcity_primary", "calm", "scarcity_confirm"]
FILES = {"W7": ("w7_fern.json", "phase2_panels"), "W5R": ("w5r_run.json", "panels")}


def extract(bench):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["run", "panel", "policy", "energy_usd", "as_usd", "liquidation_usd"])
    for run, (filename, field) in FILES.items():
        p = bench/"data/audit"/filename
        panels = json.loads(p.read_text(), parse_float=Decimal)[field]
        for key in NAMES:
            for label in ("baseline", "corrected"):
                x = panels[key][label]
                amounts = [x[k] for k in ("revenue_energy", "revenue_as", "liquidation")]
                assert abs(sum(amounts)-x["revenue_total"]) < Decimal("1e-6")
                writer.writerow([run, key, label, *amounts])


def premium(s0, s1):
    """Non-Spin factor at a given pair of initial MWh inventories."""
    assert 0 <= s0 < s1 <= CAPACITY
    return DT/HOURS * sum(max(0, min(s1-s0, CAPACITY-s0-t*STEP))
                          for t in range(PERIODS))/(s1-s0)


def analyze(run, rows):
    base = positive = negative = min_term = max_term = F(0)
    for key in NAMES:
        e0, a0, l0 = rows[run, key, "baseline"]
        e1, a1, l1 = rows[run, key, "corrected"]
        assert min(l0, l1) > 0
        base += e1 + a1 - e0 - a0
        if l1 > l0:
            positive += l1-l0
            # At the minimum feasible closing price the larger store is full.
            lo = premium(CAPACITY*l0/l1, F(CAPACITY))
            hi = premium(F(4)*l0/l1, F(4))
            assert hi == PERIODS*DT/HOURS
            min_term += (l1-l0)*lo
            max_term += (l1-l0)*hi
            print(run, key, "Non-Spin coefficient", fmt(lo), fmt(hi))
        else:
            negative += l1-l0
    assert positive > 0 > negative
    print("net, positive and negative liquidation differences (USD)",
          *(fmt(x) for x in (base, positive, negative)))
    intercept = base + 2*positive/ETA
    slopes = [positive/ETA-negative+term for term in (min_term, max_term)]
    print("maximum USD change at zero reserve prices", fmt(intercept))
    if intercept < 0:
        print("reserve cap at first possible tie", *(fmt(x) for x in sorted(
              -intercept/slope for slope in slopes)))
    else:
        print("reserve cap at first possible tie", "already positive")
    for r in (F(1,5), F(23,100), F(6,25), F(1,4)):
        a, b = [intercept+r*m for m in slopes]
        print("cap", r, "max USD change range", fmt(a), fmt(b))
        if run == "W7":
            if r <= F(23,100):
                assert b < 0
            if r >= F(1,4):
                assert a > 0
    if run == "W7":
        # At 24%, which isolated closing price would switch the sign?
        low = rows[run, "scarcity_primary", "baseline"][2]
        high = rows[run, "scarcity_primary", "corrected"][2]
        assert high-low == positive
        fixed = intercept + F(6,25)*(positive/ETA-negative)

        def gain(price):
            return fixed+F(6,25)*positive*premium(low/price, high/price)

        breaks = sorted({x/(CAPACITY-STEP*t) for t in range(PERIODS)
                         for x in (low,high) if x/(CAPACITY-STEP*t) >= high/CAPACITY})
        values = [gain(x) for x in breaks]
        assert values == sorted(values) and 0 not in values
        i = next(i for i,y in enumerate(values) if y > 0)
        assert i >= 1
        p0,p1 = breaks[i-1:i+1]
        y0,y1 = values[i-1:i+1]
        root = p0-y0*(p1-p0)/(y1-y0)
        assert gain(root) == 0
        print("cap 6/25, tie at primary closing USD/MWh", fmt(root))
        print("cap 6/25, USD extrema at closing 30 and 40", fmt(gain(30)), fmt(gain(40)))

    # Negative floor, no ancillary prices. Universal upper bound from
    # VARIABLE_PRICES and a flat-price witness from RESERVES.
    floor = F(-1,4)
    witness = intercept + floor*negative
    print("no reserves, floor -1/4, flat-path guaranteed USD gain", fmt(witness))
    print("no reserves, floor -1/4, universal upper bound", fmt(intercept+floor*negative/ETA))
    assert witness > 0


def fmt(value):
    return f"{float(value):.9f}"


if __name__ == "__main__":
    if len(sys.argv) == 2:
        extract(Path(sys.argv[1]))
    else:
        with open("results/reserve_inputs.csv", newline="") as f:
            reader = csv.reader(f)
            next(reader)
            data = {tuple(r[:3]): list(map(F, r[3:])) for r in reader}
        assert len(data) == 12
        for run in FILES:
            analyze(run, data)

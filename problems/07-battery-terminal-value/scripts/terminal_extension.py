"""Bound paired equal-charge continuations using archived ERCOT panel data.

Source Karthik Mattu, ercot-rtcb-bench 8eb6c343340184bdd5d0491e9d47d3cf1310a32c.
All pre-extension dispatch is fixed. Charge efficiency is 0.88 and discharge
efficiency 1, as in the benchmark. A flat nonnegative price applies for five
additional hours and ancillary services are disabled during that extension.
"""
import argparse
import json
from decimal import Decimal as D
from itertools import product
from pathlib import Path

RTE = D("0.88")
SET = ("scarcity_primary", "calm", "scarcity_confirm")


def fmt(x):
    return f"{x:+.2f}"


def analyze(path, panel_field):
    records = json.loads(path.read_text(), parse_float=D)[panel_field]
    flows, liquidations = [], []
    print(path.name, "USD, adjusted minus baseline")
    for name in SET:
        p = records[name]
        a, b = p["corrected"], p["baseline"]
        # The terminal prices are common within a panel. Positive liquidation
        # values and nonnegative charge imply positive final prices.
        assert min(a["liquidation"], b["liquidation"]) > 0
        flow = (a["revenue_energy"] - b["revenue_energy"]
                + a["revenue_as"] - b["revenue_as"])
        liq = a["liquidation"] - b["liquidation"]
        assert abs(flow + liq - p["delta_total"]) < D("1e-6")
        flows.append(flow)
        liquidations.append(liq)
        # For a shared terminal target from empty to full, the marginal
        # continuation value per MWh is between k*LMP and k*LMP/RTE.
        empty = flow + liq
        full = flow + liq / RTE
        any_target = (flow, flow + 2 * liq / RTE)
        print(f"{name:18} k=1 empty {fmt(empty)} full {fmt(full)}"
              f" | 0<=k<=2 [{fmt(min(any_target))}, {fmt(max(any_target))}]")
        if flow * liq < 0:
            print(f"  k at tie for full target {-flow * RTE / liq:.6f}"
                  f", empty target {-flow / liq:.6f}")

    # Exact extrema follow by linearity, independently choosing the price
    # multiplier and common charge target in each pair of runs.
    base = sum(flows)
    print("sum at k=1, empty", fmt(base + sum(liquidations)),
          "full", fmt(base + sum(liquidations) / RTE))
    for lo, hi in [(1, 1), (0, 2)]:
        corners = [base + sum(u * v for u, v in zip(choices, liquidations))
                   for choices in product([D(lo), D(hi) / RTE], repeat=len(SET))]
        print(f"sum, independent k in [{lo},{hi}] and target per panel"
              f" [{fmt(min(corners))}, {fmt(max(corners))}]")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark", type=Path)
    args = parser.parse_args()
    root = args.benchmark / "data/audit"
    assert 5 * 100 * RTE >= 400  # Even empty to full fits in the extension
    analyze(root / "w7_fern.json", "phase2_panels")
    analyze(root / "w5r_run.json", "panels")

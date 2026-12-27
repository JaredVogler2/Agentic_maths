"""Reconcile three non-evaluation panels in each of two archived ERCOT audits.

Source: Karthik Mattu, ercot-rtcb-bench, W5-R and W7. From this directory run:
  git clone https://github.com/karthikmattu06-hue/ercot-rtcb-bench.git
  git -C ercot-rtcb-bench checkout --detach 8eb6c343340184bdd5d0491e9d47d3cf1310a32c
  python3 check_battery.py ercot-rtcb-bench

The first archive predates the June restatement in ADR 0018. The later one
also refits the correction. These are accounting checks, not new backtests.
"""
import argparse
import json
from decimal import Decimal
from pathlib import Path


def reconcile(path, key):
    records = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    totals = [0, 0, 0]
    print(path.name, "(corrected minus baseline, USD)")
    for name in ("scarcity_primary", "calm", "scarcity_confirm"):
        record = records[key][name]
        base, new = record["baseline"], record["corrected"]
        diff = new["revenue_total"] - base["revenue_total"]
        liq = new["liquidation"] - base["liquidation"]
        flow = record["delta_energy"] + record["delta_as"]
        if max(abs(diff - record["delta_total"]), abs(liq - record["delta_liq"]),
               abs(diff - flow - liq)) > Decimal("0.00001"):
            raise ValueError(f"Accounting mismatch in {name}")
        print(f"{name:20s} total {diff:10.2f}  energy + AS {flow:10.2f}  liquidation {liq:10.2f}")
        totals = [a + b for a, b in zip(totals, (diff, flow, liq))]
    print("Three-panel sum      total {:10.2f}  energy + AS {:10.2f}  liquidation {:10.2f}".format(*totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark_root", type=Path)
    root = parser.parse_args().benchmark_root / "data" / "audit"
    reconcile(root / "w5r_run.json", "panels")
    reconcile(root / "w7_fern.json", "phase2_panels")

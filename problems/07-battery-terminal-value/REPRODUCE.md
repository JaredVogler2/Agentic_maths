# Reproduce the pilot for battery terminal value

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
git clone https://github.com/karthikmattu06-hue/ercot-rtcb-bench.git "$d/ercot-rtcb-bench"
git -C "$d/ercot-rtcb-bench" checkout --detach 8eb6c343340184bdd5d0491e9d47d3cf1310a32c
python3 scripts/check_battery.py "$d/ercot-rtcb-bench" > "$d/output.txt"
diff -u results/battery_results.txt "$d/output.txt"
```

The battery script uses Karthik Mattu's two archived runs, each including three replication panels and excluding the restated evaluation panel. It verifies the decomposition before rounding. Do not pool the two runs. This script reads saved records and does not run a solver.

## Five reserve products and the negative-price witness

The exact calculation uses Python 3.12 with assertions enabled and the twelve rows in [reserve_inputs.csv](results/reserve_inputs.csv). The separate optimizer tests use SciPy 1.17.0 and NumPy 2.3.5. Both commands work offline.

```bash
set -euo pipefail
python3 -B scripts/reserve_envelope.py | diff -u results/reserve_envelope.txt -
OPENBLAS_NUM_THREADS=1 python3 -B scripts/check_reserves.py | diff -u results/reserve_checks.txt -
```

To re-extract the dollar amounts from the pinned checkout above, use the same directory variable.

```bash
set -euo pipefail
python3 -B scripts/reserve_envelope.py "$d/ercot-rtcb-bench" | diff -u results/reserve_inputs.csv -
```

The [proof](RESERVES.md) specifies the five prices, operating constraints and the sensitivity calculation. The solver tests reconstruct hypothetical continuations only.

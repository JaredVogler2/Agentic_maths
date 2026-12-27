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

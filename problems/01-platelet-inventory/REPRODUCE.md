# Reproduce the pilot for platelet inventory decisions

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled and NumPy 2.3.5. Run these commands from this problem folder. The output is compared with the saved results.

[Source and parameters](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L154). The zero-continuation objective needs only total stock, units about to expire and day. The evaluator still tracks all ages. The comparison reuses demand and supply draws across the two ordering rules. The first script also asserts agreement with the 36 published means. Keep the scripts together.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com
curl -fsSL "$base/INFORMSJoC/2023.0245/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/data/Figure%20EC.1/ADPerf_m8_RelGap.csv" -o "$d/ref.csv"
python3 scripts/inventory_m8.py "$d/ref.csv" > "$d/m8.csv"
diff -u results/inventory_m8.csv "$d/m8.csv"
python3 scripts/inventory_repeat.py > "$d/repeat.csv"
diff -u results/inventory_repeat.csv "$d/repeat.csv"
```

The repeat uses ten demand/supply seed pairs, (100,101) through (118,119), 100 paths of 100 periods per pair. Change = per-replication rule minus repeated-draw rule in discounted simulated cost. Standard errors are across paired paths conditional on these policies. The 36 settings share streams. Never treat them as independent replications. No training variation is captured.

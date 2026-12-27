# Reproduce the pilot for scheduling benchmark durations

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
git clone https://github.com/aftab-fr/carm-plus-dataset.git "$d/carm-plus-dataset"
git -C "$d/carm-plus-dataset" checkout --detach 0f821688f5067e7fa55d26167d9b110803c048bc
python3 scripts/check_schedule.py "$d/carm-plus-dataset" > "$d/output.txt"
diff -u results/schedule_results.txt "$d/output.txt"
```

Scheduling compares raw numeric fields under a conditional assumption about their units. Credit to Uddin et al., [dataset](https://doi.org/10.5281/zenodo.20553817), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived output adds maxima, comparisons and counts.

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

## Utilization and unit conversion · 28 December 2026

After obtaining the pinned data above, run from this study folder with Python 3.12 and no optimization flags. Both scripts use only the standard library. They read the two [witness templates](results/occupancy_witnesses.csv). The independent checker also reads the earlier [resource prices](results/team_bounds.csv).

```bash
set -euo pipefail
python3 -B scripts/occupancy.py "$d/carm-plus-dataset" | diff -u results/occupancy.csv -
python3 -B scripts/check_occupancy.py "$d/carm-plus-dataset" | diff -u results/check_occupancy.txt -
```

See [the proof](OCCUPANCY.md) for assumptions, units, rounding and the two meanings of utilization. The four scaled schedules are verified directly from fixed starts and teams. The original search heuristic is unnecessary for checking them. The files add derived bounds and new mathematical witnesses to data by Uddin et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

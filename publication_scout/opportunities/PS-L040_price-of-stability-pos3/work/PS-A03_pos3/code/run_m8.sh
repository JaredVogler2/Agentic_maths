#!/bin/bash
# after the m <= 7 exhaustive run (pid 26765): exhaustive all-N pattern B&B on the 8-edge 6-vertex instances,
# cheapest first, capped at 900 s wall clock.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while kill -0 26765 2>/dev/null; do sleep 5; done
echo "$(date -u +%FT%TZ) start exhaustive_all n=6 m=8 (m<=8 file, m<=7 rows already done are re-run only if absent) cap 900 s"
python3 - << 'PY'
import csv
rows = list(csv.DictReader(open('../results/instances_n6.csv')))
w = csv.DictWriter(open('../results/instances_n66.csv', 'w', newline=''), fieldnames=list(rows[0].keys()))
w.writeheader(); w.writerows([r for r in rows if int(r['m']) == 8])
PY
PS_CSV=../results/instances_n66.csv timeout 900 nice -n 5 python3 exhaustive_all.py 6 8 1.5737 ../results/exhaustive_all_n6_m8.jsonl 300 2
echo "$(date -u +%FT%TZ) end m=8 (exit $?)"

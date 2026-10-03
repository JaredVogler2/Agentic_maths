#!/bin/bash
# Red-team replication of PS-L078 F02/F03 (one core, about 30 s). S7's graph_spec.json must be at /tmp/l078rt/
# (download: https://raw.githubusercontent.com/ssiddhantsood/kuramoto-11-16-witness/main/records/<top record>/graph_spec.json;
#  sha256 ea8caac36df5296ac45bd95ac14172e607cd61e15b1694fb8474d57d8c3dd8cc); it is not committed (no licence stated).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
python3 rt_run_spinnings.py
python3 rt_rings.py
python3 rt_run_templates.py "${1:-/tmp/l078rt/s7_top_graph_spec.json}"
python3 rt_f03_recheck.py

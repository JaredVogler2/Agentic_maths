#!/bin/bash
# queue 3 (core 2): after queue 2 (pid 24124): K5 P3+K2 and P4, all N, margin 1e-6 (the 1e-7 runs crashed: margin at the
# LP tolerance level; see logs/queue2.log), tau = 1.5737.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while kill -0 24124 2>/dev/null; do sleep 5; done
for spec in "P3+K2:0-1 2-3 4-1" "P4:0-1 0-2 3-1"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start K5 margin1e-6 $name"
  PS_MARGIN=1e-6 nice -n 5 python3 exhaustive_fast.py 5 "$pairs" 1.5737 ../results/exhaustive_K5_${name}_margin1e-6.jsonl 20000 60
  echo "$(date -u +%FT%TZ) done K5 margin1e-6 $name"
done

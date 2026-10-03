#!/bin/bash
# queue 2 (core 2): waits for the K6 doubleP3 run (pid ), then
#  (1) K6 embedding sanity check; (2) K5 P3+K2 / P4 / triangle at margin 1e-7;
#  (3) K5 star / double structures, all N, node limit 300 / 2 s per pattern, each capped at 8 minutes.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while kill -0  2>/dev/null; do sleep 5; done
echo "$(date -u +%FT%TZ) start K6 embed check"
nice -n 5 python3 k6_embed_check.py 20000 > ../results/k6_embed_check.json
echo "$(date -u +%FT%TZ) done K6 embed check"
for spec in "P3+K2:0-1 2-3 4-1" "P4:0-1 0-2 3-1" "triangle:0-1 1-2 0-2"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start K5 margin1e-7 $name"
  PS_MARGIN=1e-7 nice -n 5 python3 exhaustive_fast.py 5 "$pairs" 1.5737 ../results/exhaustive_K5_${name}_margin1e-7.jsonl 20000 60
  echo "$(date -u +%FT%TZ) done K5 margin1e-7 $name"
done
for spec in "star:0-1 0-2 0-3" "double+K2:0-1 0-1 2-3" "doubleP3:0-1 0-1 1-2"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start K5 all $name limit 300/2s cap 8 min"
  timeout 480 nice -n 5 python3 exhaustive_fast.py 5 "$pairs" 1.5737 ../results/exhaustive_K5_${name}_limit300.jsonl 300 2
  echo "$(date -u +%FT%TZ) end K5 all $name (exit $?)"
done

#!/bin/bash
# Exhaustive pattern B&B (fast root screening) on K5 for the terminal structures with <= 5 terminal vertices,
# tau = 1.5737.  The structure "triple" (all three pairs equal) is omitted: PoS = 1 there (all players on one
# shortest path is an NE: dev(Q) - c(P*)/3 = c(Q\P*) - c(P*\Q)/3 >= 0).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for spec in "P3+K2:0-1 2-3 4-1" "P4:0-1 0-2 3-1" "star:0-1 0-2 0-3" "triangle:0-1 1-2 0-2" "double+K2:0-1 0-1 2-3" "doubleP3:0-1 0-1 1-2"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start $name ($pairs)"
  nice -n 5 python3 exhaustive_fast.py 5 "$pairs" 1.5737 ../results/exhaustive_K5_${name}.jsonl 20000 60
  echo "$(date -u +%FT%TZ) done $name"
done

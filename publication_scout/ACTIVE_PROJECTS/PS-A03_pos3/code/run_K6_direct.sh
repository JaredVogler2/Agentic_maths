#!/bin/bash
# (1) K6 with N restricted to "every player on its own edge s_i t_i" (direct-edge ansatz), all optima O: exhaustive
#     pattern B&B at tau = 1.5737, node limit 2000 / 15 s per pattern.  K6 contains every graph on <= 6 vertices.
# (2) then K5 star / double structures (all N) with node limit 2000 / 10 s per pattern (their 20000-node runs were
#     stopped; see logs/exhaustive_K5.log).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for spec in "3K2:0-1 2-3 4-5" "P3+K2:0-1 2-3 4-1" "P4:0-1 0-2 3-1" "star:0-1 0-2 0-3" "triangle:0-1 1-2 0-2" "double+K2:0-1 0-1 2-3" "doubleP3:0-1 0-1 1-2"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start K6 direct $name ($pairs)"
  nice -n 5 python3 exhaustive_fast.py 6 "$pairs" 1.5737 ../results/K6_direct_${name}.jsonl 2000 15 K direct
  echo "$(date -u +%FT%TZ) done K6 direct $name"
done
for spec in "double+K2:0-1 0-1 2-3" "doubleP3:0-1 0-1 1-2" "star:0-1 0-2 0-3"; do
  name=${spec%%:*}; pairs=${spec#*:}
  echo "$(date -u +%FT%TZ) start K5 all $name ($pairs) limit 2000/10s"
  nice -n 5 python3 exhaustive_fast.py 5 "$pairs" 1.5737 ../results/exhaustive_K5_${name}.jsonl 2000 10
  echo "$(date -u +%FT%TZ) done K5 all $name"
done

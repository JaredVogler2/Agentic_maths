#!/bin/bash
# K=3 certified optimal (N_K <= 100) and minimax designs on the Simon/Chen grid p1-p0 = 0.2, class U and C
cd "$(dirname "$0")"; OUT=results_K3_grid.jsonl; : > $OUT
for ab in "0.1 0.1" "0.05 0.2" "0.05 0.1"; do
 for p0 in 0.05 0.1 0.2 0.3 0.4 0.5 0.6 0.7; do
  p1=$(python3 -c "print(round($p0+0.2,2))")
  for t in optimal minimax; do for cap in 0 1; do
   python3 certify.py 3 $p0 $p1 $ab 100 $t $cap $OUT > /dev/null
  done; done
 done
done
echo done

#!/bin/bash
# A1 production sweep, m = 4, single core, sequential. Each run wrapped in timeout 300 s.
cd "$(dirname "$0")"
for B in 7 8 9 10 11 12; do
 for n in 4 5 6 7; do
  for s in 1 2; do
   timeout 300 python3 hillclimb.py --m 4 --n $n --B $B --iters 25000 --seed $s --restart 1500 --seedfrac 0.2 \
     --out runs/m4_n${n}_B${B}_s${s}.jsonl >> runs/production_summaries.jsonl 2>> runs/production_stderr.txt
  done
 done
done
echo DONE >> runs/production_summaries.jsonl

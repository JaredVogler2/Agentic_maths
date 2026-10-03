#!/bin/bash
# cross-check B&B (certify.py) against unpruned exact brute force on small instances
cd "$(dirname "$0")"
OUT=bruteforce_xcheck.jsonl; : > $OUT
while read K p0 p1 a b Nb cap; do
  python3 brute_force.py $K $p0 $p1 $a $b $Nb $cap >> $OUT
done <<'LIST'
2 0.1 0.3 0.05 0.2 30 0
3 0.05 0.25 0.05 0.2 19 0
3 0.05 0.25 0.05 0.2 19 1
3 0.2 0.6 0.1 0.1 16 0
4 0.1 0.5 0.1 0.1 13 0
4 0.1 0.5 0.1 0.1 13 1
LIST
echo done

#!/bin/bash
# For each n: is there an ordinary (>=2-hit) cover with at most ONE class having exactly 2 hits?
# Exhaustive (no node limit), lazy reflection symmetry breaking (-S). (T=0 is P04 itself.)
cd "$(dirname "$0")/../../.."
for n in $(seq $1 $2); do
  ./src/p04/endsearch.t1bin -H 2 -t 1 -L 3 -S $n | head -2 | tr "\n" " "; echo
done

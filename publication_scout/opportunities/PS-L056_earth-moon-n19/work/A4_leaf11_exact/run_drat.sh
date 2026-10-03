#!/bin/bash
# resumable: run_drat.sh OUT CADICAL DRATTRIM ; processes cases 298, 297, ..., 0 (descending), skipping done ones
cd "$(dirname "$0")"
OUT=$1; touch $OUT
for ((c=298; c>=0; c--)); do
  grep -q "\"case\": $c," $OUT && continue
  python3 drat_case.py $c $2 $3 drat >> $OUT
done

#!/bin/bash
# resumable: run_drat.sh START END OUT CADICAL DRATTRIM ; one JSON line per case
cd "$(dirname "$0")"
S=$1; E=$2; OUT=$3; touch $OUT; DONE=$(wc -l < $OUT)
for ((c=S+DONE; c<E; c++)); do python3 drat_case.py $c $4 $5 drat >> $OUT; done

#!/bin/bash
# n = 6 heuristic screen (all 16,526 reduced instances), 0.1 s per instance (after the n = 5 table finishes).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BNB_FRAC=0.4
while kill -0 18871 2>/dev/null; do sleep 5; done   # wait for the n = 5 table run (pid 18871 in this session)
echo "$(date -u +%FT%TZ) start n6 screen"
nice -n 5 python3 run_search.py 6 0 1 0.1 ../results/search_n6.jsonl
echo "$(date -u +%FT%TZ) done n6 screen"

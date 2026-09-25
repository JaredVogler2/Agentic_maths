#!/bin/bash
# Phase 2 of campaign s2 (run from the repository root; restart-safe: lane.py resumes existing runs).
#   1. when lane B is done: write the deepening lists (make_deep2.py, only if absent), start lane C
#      (rank-1 order-4 triples, then the rank-4 deepening);
#   2. when lane A is done: start lane D (the rank-5/6 deepening).
# Keeps at most two heavy processes: C replaces B, D replaces A.
cd "$(dirname "$0")/../../../.."
S2=results/P02/hub/s2
until grep -q "\[lane B\] lane done" $S2/lanes.log; do sleep 15; done
if [ ! -f $S2/hubs_deep2_r4.jsonl ] || [ ! -f $S2/hubs_deep2_r5.jsonl ]; then
  python3 $S2/make_deep2.py --top 6 >> $S2/logs/make_deep2.out 2>&1
fi
setsid nohup nice -n 5 python3 -u $S2/lane.py C > $S2/logs/lane_C.out 2>&1 &
until grep -q "\[lane A\] lane done" $S2/lanes.log; do sleep 15; done
setsid nohup nice -n 5 python3 -u $S2/lane.py D > $S2/logs/lane_D.out 2>&1 &
echo "phase2 launcher done $(date -u +%FT%TZ)" >> $S2/lanes.log

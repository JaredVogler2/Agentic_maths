#!/bin/bash
# Phase 3b of campaign s2 (2026-09-26): breadth with the CPU budget left after phase 3.
#   lane G: after lane E's deep2_r5 step has exited -> p4r3 (planned in lane B, never started; budget 900 s)
#   lane H: after lane F's deep2_r4 step has exited -> corpus2 (next 200 corpus hubs; budget 900 s)
# Each lane replaces a finished phase-3 lane, so there are never more than two heavy processes.  Restart-safe
# like phase3.sh (rerun it; lane.py resumes existing runs).  Stops on a septuple candidate or a STOP file.
cd "$(dirname "$0")/../../../.." || exit 1
S2=results/P02/hub/s2
echo "$(date -u +%FT%T+00:00) phase3b launcher start (pid $$)" >> $S2/lanes.log
stopped() { [ -f $S2/STOP ] || ls $S2/SEPTUPLE_CANDIDATE_*.flag >/dev/null 2>&1; }

(
  until grep -q "\[lane E\] step deep2_r5: exit" $S2/lanes.log; do stopped && exit 0; sleep 15; done
  stopped && exit 0
  nice -n 5 python3 -u $S2/lane.py G --only p4r3
) >> $S2/logs/lane_G.out 2>&1 &

(
  until grep -q "\[lane F\] step deep2_r4: exit" $S2/lanes.log; do stopped && exit 0; sleep 15; done
  stopped && exit 0
  nice -n 5 python3 -u $S2/lane.py H --only corpus2
) >> $S2/logs/lane_H.out 2>&1 &

wait
echo "$(date -u +%FT%T+00:00) phase3b launcher done" >> $S2/lanes.log

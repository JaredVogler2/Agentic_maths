#!/bin/bash
# Phase 3 of campaign s2: the resumption after the container restart of 2026-09-25 (~19:21 UTC), which killed
# lanes A (in t0_n150k, 11 of 38 hubs done) and B (in miner_r3, 0 of 5 done) before phase2.sh started C and D.
# Restart-safe: rerun this script after a VM restart.  lane.py resumes each existing run (the driver skips done
# hubs and repeats only the hub that was in flight); make_deep2.py runs only if its lists are absent.
#
#   lane E: t0_n150k (resume) -> make_deep2.py --top 6 (after t0_n150k, so the selection sees every tier-0
#           record) -> deep2_r5
#   lane F: miner_r3 (resume) -> miner_r4 -> o4k1 -> (waits for the deep2 lists) -> deep2_r4
#
# At most two heavy processes (one hub process per lane), all under nice -n 5.  A septuple candidate (lane.py
# exit 2) stops the lane.  A file results/P02/hub/s2/STOP stops both lanes before their next step.
cd "$(dirname "$0")/../../../.." || exit 1
S2=results/P02/hub/s2
mkdir -p $S2/logs
echo "$(date -u +%FT%T+00:00) phase3 launcher start (pid $$)" >> $S2/lanes.log

(
  nice -n 5 python3 -u $S2/lane.py E --only t0_n150k
  rc=$?
  [ $rc -eq 2 ] && exit 2
  [ -f $S2/STOP ] && exit 0
  if [ ! -f $S2/hubs_deep2_r4.jsonl ] || [ ! -f $S2/hubs_deep2_r5.jsonl ]; then
    python3 $S2/make_deep2.py --top 6 >> $S2/logs/make_deep2.out 2>&1
  fi
  nice -n 5 python3 -u $S2/lane.py E --only deep2_r5
) >> $S2/logs/lane_E.out 2>&1 &

(
  nice -n 5 python3 -u $S2/lane.py F --only miner_r3 miner_r4 o4k1
  rc=$?
  [ $rc -eq 2 ] && exit 2
  [ -f $S2/STOP ] && exit 0
  until [ -f $S2/hubs_deep2_r4.jsonl ] && [ -f $S2/hubs_deep2_r5.jsonl ]; do
    [ -f $S2/STOP ] && exit 0
    sleep 15
  done
  nice -n 5 python3 -u $S2/lane.py F --only deep2_r4
) >> $S2/logs/lane_F.out 2>&1 &

wait
echo "$(date -u +%FT%T+00:00) phase3 launcher done" >> $S2/lanes.log

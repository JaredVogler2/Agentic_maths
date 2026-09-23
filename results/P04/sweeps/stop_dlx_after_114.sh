#!/bin/bash
# Stop the DLX fast-mode frontier sweep right after n=114 is recorded (diminishing returns;
# CPU is reassigned to the independent endsearch confirmation of n=99,101..).
LOG=/home/user/Agentic_maths/results/P04/sweeps/live/dlx_frontier_106_125.log
until grep -q "^n=114 " "$LOG"; do sleep 30; done
for p in $(pgrep -f "^python3 tests/p04/test_dlx.py --sweep 106 125"); do kill "$p"; done
sleep 2
for p in $(pgrep -f "^/tmp/p04_dlx_test_.*/dlx -n 115"); do kill "$p"; done
echo "stopped DLX frontier after n=114 at $(date -u +%H:%M:%S)"

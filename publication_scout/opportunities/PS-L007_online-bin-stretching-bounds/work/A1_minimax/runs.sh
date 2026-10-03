#!/bin/bash
# sequential pilot runs, 300 s cap each, ulimit 5 GB
ulimit -v 5000000
run(){ echo "== $*"; timeout 300 ./bs "$@" || echo "TIMEOUT_OR_ERROR rc=$?"; }
run 3 16 22 -1
run 3 19 26 -1
run 3 22 30 -1
run 3 25 34 -1 tree_m3_34_25.txt
run 3 30 41 -1
run 3 33 45 -1 tree_m3_45_33.txt

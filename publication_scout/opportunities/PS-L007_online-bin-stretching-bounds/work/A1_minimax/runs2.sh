#!/bin/bash
ulimit -v 5000000
run(){ echo "== $*"; timeout 300 ./bs "$@" || echo "TIMEOUT_OR_ERROR rc=$?"; }
run 4 14 19 -1 tree_m4_19_14.txt
run 5 14 19 -1 tree_m5_19_14.txt
run 4 22 30 -1
run 6 11 15 -1 tree_m6_15_11.txt
